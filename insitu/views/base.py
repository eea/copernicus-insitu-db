from django.core.mail import send_mail
from django.views.generic.edit import ModelFormMixin
from django.template.loader import render_to_string

from copernicus.settings import DEFAULT_FROM_EMAIL, SITE_URL


class CreatedByMixin:
    def form_valid(self, form):
        self.object = form.save(created_by=self.request.user)
        return super(ModelFormMixin, self).form_valid(form)


class ChangesRequestedMailMixin:
    transition_name = "request_changes"

    def send_mail(
        self, target_object, object_name, feedback="", notify_teammates=True
    ):
        sender = self.request.user
        receiver = target_object.created_by
        recipient_list = [receiver.email]
        if notify_teammates:
            for teammate in receiver.team.teammates.all():
                if teammate.email:
                    recipient_list.append(teammate.email)
        subject = 'Changes requested for "{}" {}'.format(
            object_name,
            self.target_type,
        )
        context = {
            "target": self.target_type,
            "feedback": feedback,
            "sender": sender,
            "object": target_object,
            "object_name": object_name,
            "url": SITE_URL + self.get_success_url(),
        }
        html_message = render_to_string("mails/request_changes.html", context=context)
        message = render_to_string("mails/request_changes.txt", context=context)
        send_mail(
            subject=subject,
            message=message,
            from_email=DEFAULT_FROM_EMAIL,
            recipient_list=recipient_list,
            html_message=html_message,
        )
