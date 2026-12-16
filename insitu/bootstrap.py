"""django-bootstrap5 field renderer of the CIS2 forms."""

from django.forms import SelectMultiple
from django_bootstrap5.renderers import FieldRenderer


class CIS2FieldRenderer(FieldRenderer):
    """The help link ("?", addon_after) is also shown next to the multiple
    selects (select2 fields), as with django-bootstrap3."""

    def can_widget_have_addons(self, widget=None):
        widget = widget or self.widget
        if isinstance(widget, SelectMultiple):
            return True
        return super().can_widget_have_addons(widget)
