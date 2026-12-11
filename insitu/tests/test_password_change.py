"""Forced password changes (insitu/passwords.py)."""

from io import StringIO

from django.contrib.auth.tokens import default_token_generator
from django.core.management import CommandError, call_command
from django.test import RequestFactory
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from insitu.models import PasswordChangeRequired
from insitu.passwords import PasswordChangeRequiredMiddleware
from insitu.tests import base

OLD = "old-Password-123"
NEW = "new-Password-456"


class PasswordChangeRequiredTest(base.FormCheckTestCase):
    def setUp(self):
        super().setUp()
        self.user = base.UserFactory(username="forced")
        self.user.set_password(OLD)
        self.user.save()
        PasswordChangeRequired.objects.create(user=self.user)
        self.client.force_login(self.user)

    def change(self, old, new):
        return self.client.post(
            reverse("auth:change_password"),
            {"old_password": old, "new_password1": new, "new_password2": new},
        )

    def test_pages_redirect_to_the_change_page(self):
        for url in (reverse("about"), reverse("user_records"), "/admin/"):
            resp = self.client.get(url)
            self.assertRedirects(
                resp, reverse("auth:change_password"), fetch_redirect_response=False
            )

    def test_password_pages_and_logout_stay_reachable(self):
        self.assertEqual(
            self.client.get(reverse("auth:change_password")).status_code, 200
        )
        self.assertEqual(self.client.get(reverse("auth:logout")).status_code, 200)
        self.assertEqual(self.client.get(reverse("password_reset")).status_code, 200)

    def test_same_password_refused(self):
        resp = self.change(OLD, OLD)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "must be different from the current one")
        self.assertTrue(PasswordChangeRequired.objects.filter(user=self.user).exists())

    def test_change_clears_and_keeps_the_user_logged_in(self):
        resp = self.change(OLD, NEW)
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(
            PasswordChangeRequired.objects.filter(user=self.user).exists()
        )
        # still logged in, and free to use the application
        self.assertEqual(self.client.get(reverse("about")).status_code, 200)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_reset_link_clears_and_refuses_the_same_password(self):
        self.client.logout()
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        url = reverse("password_reset_confirm", args=[uid, token])
        form_url = self.client.get(url, follow=True).redirect_chain[-1][0]
        resp = self.client.post(form_url, {"new_password1": OLD, "new_password2": OLD})
        self.assertContains(resp, "must be different from the current one")
        resp = self.client.post(form_url, {"new_password1": NEW, "new_password2": NEW})
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(
            PasswordChangeRequired.objects.filter(user=self.user).exists()
        )

    def test_set_password_anywhere_clears(self):
        self.user.first_name = "No password change"
        self.user.save()
        self.assertTrue(PasswordChangeRequired.objects.filter(user=self.user).exists())
        self.user.set_password(NEW)
        self.user.save()
        self.assertFalse(
            PasswordChangeRequired.objects.filter(user=self.user).exists()
        )

    def test_hijacked_session_is_not_stopped(self):
        request = RequestFactory().get(reverse("about"))
        request.user = self.user
        request.user.is_hijacked = True
        middleware = PasswordChangeRequiredMiddleware(lambda r: "the page")
        self.assertEqual(middleware(request), "the page")


class RequirePasswordChangeCommandTest(base.FormCheckTestCase):
    def test_all_active_users(self):
        inactive = base.UserFactory(username="inactive", is_active=False)
        out = StringIO()
        call_command("require_password_change", "--all", stdout=out)
        marked = set(PasswordChangeRequired.objects.values_list("user_id", flat=True))
        self.assertIn(self.creator.pk, marked)
        self.assertNotIn(inactive.pk, marked)
        # running it again marks nobody twice
        call_command("require_password_change", "--all", stdout=out)
        self.assertEqual(PasswordChangeRequired.objects.count(), len(marked))

    def test_some_users(self):
        call_command(
            "require_password_change", self.creator.username, stdout=StringIO()
        )
        self.assertEqual(
            list(PasswordChangeRequired.objects.values_list("user_id", flat=True)),
            [self.creator.pk],
        )

    def test_arguments(self):
        with self.assertRaises(CommandError):
            call_command("require_password_change")
        with self.assertRaises(CommandError):
            call_command("require_password_change", "--all", "someone")
        with self.assertRaises(CommandError):
            call_command("require_password_change", "nobody-with-this-name")


class RequirePasswordChangeAdminActionTest(base.FormCheckTestCase):
    def test_action(self):
        admin = base.UserFactory(username="admin", is_superuser=True, is_staff=True)
        self.client.force_login(admin)
        resp = self.client.post(
            reverse("admin:auth_user_changelist"),
            {
                "action": "require_password_change_action",
                "_selected_action": [self.creator.pk],
            },
        )
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(
            PasswordChangeRequired.objects.filter(user=self.creator).exists()
        )
