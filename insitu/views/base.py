from django.views.generic.edit import ModelFormMixin
from django.template.loader import render_to_string

from copernicus.settings import SITE_URL
from insitu.mail import clean_feedback, header_value, send_notification


class CreatedByMixin:
    def form_valid(self, form):
        self.object = form.save(created_by=self.request.user)
        return super(ModelFormMixin, self).form_valid(form)


class ChangesRequestedMailMixin:
    transition_name = "request_changes"

    def send_changes_requested_mail(
        self, target_object, object_name, feedback="", notify_teammates=True
    ):
        sender = self.request.user
        receiver = target_object.created_by
        recipient_list = [receiver.email]
        if notify_teammates:
            for teammate in receiver.team.teammates.all():
                if teammate.email:
                    recipient_list.append(teammate.email)
        object_name = header_value(object_name)
        subject = 'Changes requested for "{}" {}'.format(
            object_name,
            self.target_type,
        )
        context = {
            "target": self.target_type,
            "feedback": clean_feedback(feedback),
            "sender": sender,
            "object": target_object,
            "object_name": object_name,
            "url": SITE_URL + self.get_success_url(),
        }
        html_message = render_to_string("mails/request_changes.html", context=context)
        message = render_to_string("mails/request_changes.txt", context=context)
        send_notification(subject, recipient_list, message, html_message)
