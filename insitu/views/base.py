from django.conf import settings
from django.core.mail import send_mail
from django.views.generic.edit import ModelFormMixin
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.template.loader import render_to_string
from django.utils.html import conditional_escape
from elasticsearch.dsl.utils import AttrList

from copernicus.settings import DEFAULT_FROM_EMAIL, SITE_URL
from insitu.utils import ALL_OPTIONS_LABEL
from insitu.views.protected.views import ProtectedView


def escape_phrase(text):
    """The search text goes inside a quoted Lucene phrase: only \\ and " are
    special there. Escaped, the text cannot close the phrase and add query
    syntax (regular expressions, wildcards, other fields)."""
    return text.replace("\\", "\\\\").replace('"', '\\"')


def escape_cell(value):
    """Escapes the strings of a cell (also inside lists). Other values, like
    the booleans rendered as icons by the JS, are left as they are."""
    if isinstance(value, str):
        return conditional_escape(value)
    if isinstance(value, (list, tuple, AttrList)):
        return [escape_cell(v) for v in value]
    return value


class ESDatatableView(BaseDatatableView, ProtectedView):
    filter_translation = {}
    extra_filters = {}
    # DataTables inserts the cells as HTML: every value is escaped here, the
    # links built by the documents' get_*_display() (format_html) are kept.
    escape_values = True
    search_fields = ["id", "name", "acronym"]

    def get_initial_queryset(self):
        return self.document.search()

    def _render_column(self, row, column):
        """
        Renders a column on a row. column can be given in a
        module notation eg. document.invoice.type
        """
        # try to find rightmost object
        if column not in self._columns:
            return None
        obj = row
        parts = column.split(".")
        for part in parts[:-1]:
            if obj is None:
                break
            obj = getattr(obj, part)

        # try using get_OBJECT_display for choice fields
        if hasattr(obj, "get_%s_display" % parts[-1]):
            value = getattr(obj, "get_%s_display" % parts[-1])()
        else:
            value = self._column_value(obj, parts[-1])

        if value is None:
            value = self.none_string

        if self.escape_values:
            value = escape_cell(value)

        return value

    def ordering(self, qs):
        sorting_cols = 0
        if self.pre_camel_case_notation:
            try:
                sorting_cols = int(self._querydict.get("iSortingCols", 0))
            except ValueError:
                sorting_cols = 0
        else:
            sort_key = "order[{0}][column]".format(sorting_cols)
            while sort_key in self._querydict:
                sorting_cols += 1
                sort_key = "order[{0}][column]".format(sorting_cols)

        order = []
        order_columns = self.get_order_columns()
        for i in range(sorting_cols):
            # sorting column
            sort_dir = "asc"
            try:
                if self.pre_camel_case_notation:
                    sort_col = int(self._querydict.get("iSortCol_{0}".format(i)))
                    # sorting order
                    sort_dir = self._querydict.get("sSortDir_{0}".format(i))
                else:
                    sort_col = int(self._querydict.get("order[{0}][column]".format(i)))
                    # sorting order
                    sort_dir = self._querydict.get("order[{0}][dir]".format(i))
            except ValueError:
                sort_col = 0

            sdir = "-" if sort_dir == "desc" else ""
            sortcol = order_columns[sort_col]

            order.append("{0}{1}".format(sdir, sortcol))

        if order:
            for i in range(0, len(order)):
                if order[i] == "name":
                    order[i] = "name.raw"
                if order[i] == "-name":
                    order[i] = "-name.raw"
            return qs.order_by(*order)
        return qs

    def filter_queryset(self, search):
        """
        Where `search` is a django_elasticsearch_dsl.search.Search object.

        TODO: Investigate the possibility of only using ElasticSearch for text
        searches.
        """
        for filter_ in self.filters:
            value = self.request.GET.get(filter_)
            if not value or value == ALL_OPTIONS_LABEL:
                continue
            if filter_ in self.filter_translation.keys():
                filter_ = self.filter_translation[filter_]
            search = search.query("term", **{filter_: value})
        search_text = self.request.GET.get("search[value]", "")
        if search_text:
            search = search.query(
                "query_string",
                fields=self.search_fields,
                query='"' + escape_phrase(search_text) + '"',
                lenient=True,
            )

        if search.count() > settings.MAX_RESULT_WINDOW or not hasattr(
            self, "filter_fields"
        ):
            # If there are more than MAX_RESULT_WINDOW matching objects in the
            # database, don't bother syncing the filter options. It would be too
            # complicated and costly.
            return search

        search = search[0 : settings.MAX_RESULT_WINDOW]

        qs = search.to_queryset()  # If there are ever more than 10,000
        # items in the database, this will have to be reimplemented entirely.
        qs = qs.filter(**self.extra_filters)

        objects = qs.values_list(*self.filter_fields)

        self._filter_options = dict(
            [
                (
                    filter_,
                    {"options": options, "selected": self.request.GET.get(filter_)},
                )
                for filter_, options in zip(
                    self.filters,
                    [
                        sorted([opt for opt in set(options) if opt not in ["", None]])
                        for options in zip(*objects)
                    ],
                )
            ]
        )
        return search

    def get_context_data(self, *args, **kwargs):
        ret = super().get_context_data(*args, **kwargs)
        if hasattr(self, "_filter_options"):
            ret.update({"filters": self._filter_options})
        return ret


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
