import nh3
from django import template
from django.utils.safestring import mark_safe

from markdownx.utils import markdownify

register = template.Library()


@register.simple_tag
def get_metric_value(form, field, attribute):
    if form.data:
        return form.data["__".join([field, attribute])]
    elif form.initial:
        return form.initial["__".join([field, attribute])]


@register.filter(name="get_field_nice_value")
def get_model_attribute(object, attribute):
    field = object._meta.get_field(attribute)
    if field.choices:
        for value, choice in field.flatchoices:
            if value == getattr(object, attribute):
                return choice
    return getattr(object, attribute)


@register.filter(name="has_group")
def has_group(user, group_name):
    return user.groups.filter(name=group_name).exists()


@register.filter(name="check_group")
def check_group(groups, group_name):
    return group_name in groups


@register.filter
def show_markdown(text):
    """Markdown rendered to HTML, with only harmless HTML kept (markdown lets
    raw HTML through)."""
    return mark_safe(nh3.clean(markdownify(text or "")))


@register.filter
def sanitize_html(value):
    """Rich text entered in the admin, with only harmless HTML kept: no
    scripts, event handlers, styles or javascript: links."""
    return mark_safe(nh3.clean(value or ""))


@register.simple_tag
def has_user_perm(obj, user):
    return obj.has_user_perm(user)
