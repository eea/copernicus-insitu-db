"""Notification emails.

Every email the application sends goes through send_notification(): the
subject is built from user-entered names, and the feedback text comes from a
POST, so nothing user-controlled may reach a header (no CR/LF, which would
inject headers or make Django raise BadHeaderError) and the recipients must
be valid addresses taken from the database.
"""

import logging
import re

from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email

from copernicus.settings import DEFAULT_FROM_EMAIL

logger = logging.getLogger(__name__)

FEEDBACK_MAX_LENGTH = 10000
SUBJECT_MAX_LENGTH = 200

_LINE_BREAKS = re.compile(r"[\r\n\x00  \x85]+")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def header_value(value, max_length=SUBJECT_MAX_LENGTH):
    """A single-line value, safe to put in an email header."""
    value = _LINE_BREAKS.sub(" ", str(value or ""))
    value = _CONTROL_CHARS.sub("", value).strip()
    return value[:max_length]


def clean_feedback(value):
    """Feedback typed in the "request changes" form: plain text for the body
    of the email (the templates escape it), without control characters."""
    value = str(value or "").replace("\r\n", "\n").replace("\r", "\n")
    return _CONTROL_CHARS.sub("", value).strip()[:FEEDBACK_MAX_LENGTH]


def clean_recipients(addresses):
    recipients = []
    for address in addresses:
        address = (address or "").strip()
        if not address or _LINE_BREAKS.search(address):
            continue
        try:
            validate_email(address)
        except ValidationError:
            logger.warning("Skipping invalid email recipient %r", address)
            continue
        if address not in recipients:
            recipients.append(address)
    return recipients


def send_notification(subject, recipients, message, html_message=None):
    recipients = clean_recipients(recipients)
    if not recipients:
        return 0
    return send_mail(
        subject=header_value(subject),
        message=message,
        from_email=DEFAULT_FROM_EMAIL,
        recipient_list=recipients,
        html_message=html_message,
    )
