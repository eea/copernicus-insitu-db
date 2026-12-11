"""Forced password changes.

A user with a PasswordChangeRequired row must change their password before
using the application: every page redirects to the change password page.
Changing the password in any way (that page, a reset link, the admin) removes
the row.

Request it for everybody or for some users with
    python manage.py require_password_change --all | <username> ...
or for selected users with the "Require a password change" action of the
users admin.
"""

from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.shortcuts import redirect
from django.urls import reverse

from insitu.models import PasswordChangeRequired

User = get_user_model()

MESSAGE = "Please choose a new password before continuing."


def require_password_change(users):
    """Marks the users; returns how many were not marked already."""
    marked = 0
    for user in users:
        _, created = PasswordChangeRequired.objects.get_or_create(user=user)
        marked += created
    return marked


@receiver(post_save, sender=User)
def password_changed(sender, instance, **kwargs):
    # set_password() keeps the new raw password in _password until the end of
    # save(): it is set when, and only when, this save changes the password.
    if getattr(instance, "_password", None) is not None:
        PasswordChangeRequired.objects.filter(user=instance).delete()


class NewPasswordMixin:
    """The new password must differ from the current one, otherwise a forced
    change achieves nothing."""

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("new_password1")
        if password and not self.errors and self.user.check_password(password):
            self.add_error(
                "new_password2",
                forms.ValidationError(
                    "The new password must be different from the current one.",
                    code="password_unchanged",
                ),
            )
        return cleaned_data


class NewPasswordChangeForm(NewPasswordMixin, PasswordChangeForm):
    pass


class NewSetPasswordForm(NewPasswordMixin, SetPasswordForm):
    pass


class PasswordChangeRequiredMiddleware:
    """Sends users who must change their password to the change password
    page. Logging out, the password pages and static files stay reachable. A
    superuser impersonating someone (hijack) is not stopped."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if (
            user is not None
            and user.is_authenticated
            and not getattr(user, "is_hijacked", False)
            and not self.allowed(request.path_info)
            and PasswordChangeRequired.objects.filter(user_id=user.pk).exists()
        ):
            messages.warning(request, MESSAGE)
            return redirect(reverse("auth:change_password"))
        return self.get_response(request)

    @staticmethod
    def allowed(path):
        allowed = (
            reverse("auth:change_password"),
            reverse("auth:logout"),
            reverse("password_reset"),
            reverse("password_reset_done"),
            reverse("password_reset_complete"),
        )
        prefixes = tuple(p for p in (settings.STATIC_URL, settings.MEDIA_URL) if p) + (
            "/reset/",  # the password reset links
        )
        return path in allowed or path.startswith(prefixes)
