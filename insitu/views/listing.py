"""The JSON behind the list pages (products, requirements, data, data
providers), read from the database.

A list is configured with paths from the listed model to a value, in the ORM
notation, e.g. ``datarequirement__requirement__product_requirements__product__
component__name`` for the components of a data record. On every path, each
soft-deleted row breaks the chain: a record matches a filter (or a search) only
through links that are shown on its own page.
"""

from django.db.models import (
    BooleanField,
    F,
    Max,
    Min,
    Model,
    Q,
)
from django.db.models.functions import Lower
from django.http import HttpResponseBadRequest
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.utils.html import conditional_escape

from insitu.utils import ALL_OPTIONS_LABEL
from insitu.views.protected.views import ProtectedView


def escape_cell(value):
    """Escapes the strings of a cell (also inside lists). Other values, like
    the booleans rendered as icons by the JS, are left as they are."""
    if isinstance(value, str):
        return conditional_escape(value)
    if isinstance(value, (list, tuple)):
        return [escape_cell(v) for v in value]
    return value


def is_soft_deletable(model):
    return any(f.name == "_deleted" for f in model._meta.concrete_fields)


class Path:
    """A chain of relations from `model` to a value (the last part)."""

    def __init__(self, model, path):
        self.model = model
        self.field_path = path
        self.live = {}  # every soft-deletable model on the way is not deleted
        self.multi = False  # crosses a to-many relation: can match many rows
        current = model
        parts = path.split("__")
        for i, part in enumerate(parts[:-1]):
            field = current._meta.get_field(part)
            self.multi = self.multi or field.one_to_many or field.many_to_many
            current = field.related_model
            if is_soft_deletable(current):
                self.live["__".join(parts[: i + 1] + ["_deleted"])] = False
        self.field = current._meta.get_field(parts[-1])

    def q(self, lookup, value):
        """The records with a value matching `lookup`, as a Q."""
        condition = {**self.live, "{}__{}".format(self.field_path, lookup): value}
        if not self.multi:
            return Q(**condition)
        # A subquery, not a join: a record linked twice is still one row.
        return Q(pk__in=self.model.objects.filter(**condition).values("pk"))

    def values(self, qs):
        """The distinct values of the records of `qs`."""
        if self.multi:
            qs = self.model.objects.filter(pk__in=qs.order_by().values("pk"))
        return (
            qs.filter(**self.live)
            .order_by()
            .values_list(self.field_path, flat=True)
            .distinct()
        )


class MultiValueSort:
    """Sorts on a value a record can have several of: by the smallest one
    going up, by the largest one going down."""

    def __init__(self, expression):
        self.expression = expression


class ListJsonView(BaseDatatableView, ProtectedView):
    model = None
    # column -> dotted attribute path of the value shown, when not the column
    column_values = {}
    # querystring parameter -> path of the value it selects
    filters = {}
    # paths of the text matched by the search box ("contains"; the id is
    # matched exactly)
    search_fields = ["name"]
    # column -> what it is sorted on: a path, an expression or a
    # MultiValueSort; a column missing here is sorted on itself
    sort_columns = {"name": Lower("name")}
    select_related = []
    prefetch_related = []
    # DataTables inserts the cells as HTML: every value is escaped, the links
    # built by the render_<column> methods (format_html) are kept.
    escape_values = True

    # the numbers sent by DataTables: anything else is a bad request (the
    # package would fail on int()); a length of -1 means all the rows
    int_params = {"draw": 0, "start": 0, "length": -1}

    def get(self, request, *args, **kwargs):
        params = request.GET if request.method == "GET" else request.POST
        for name, minimum in self.int_params.items():
            value = params.get(name)
            if value is None:
                continue
            try:
                valid = int(value) >= minimum
            except ValueError:
                valid = False
            if not valid:
                return HttpResponseBadRequest("Invalid {}".format(name))
        return super().get(request, *args, **kwargs)

    def get_initial_queryset(self):
        return self.model.objects.select_related(*self.select_related)

    def path(self, path):
        return Path(self.model, path)

    # filters and search

    def filter_value(self, path, value):
        if isinstance(path.field, BooleanField):
            value = value.lower()
            if value not in ("true", "false"):
                return None
            return value == "true"
        return value

    def filter_queryset(self, qs):
        for name, path in self.filters.items():
            value = self.request.GET.get(name)
            if not value or value == ALL_OPTIONS_LABEL:
                continue
            path = self.path(path)
            value = self.filter_value(path, value)
            if value is None:
                return qs.none()
            qs = qs.filter(path.q("exact", value))

        text = self.request.GET.get("search[value]", "").strip()
        if text:
            match = Q()
            for path in self.search_fields:
                match |= self.path(path).q("icontains", text)
            if text.isdigit():
                match |= Q(pk=int(text))
            qs = qs.filter(match)

        self._filter_options = {
            name: {
                "options": sorted(
                    {
                        value
                        for value in self.path(path).values(qs)
                        if value not in ("", None)
                    }
                ),
                "selected": self.request.GET.get(name),
            }
            for name, path in self.filters.items()
        }
        return qs

    # sorting

    def ordering(self, qs):
        order_columns = self.get_order_columns()
        order = []
        i = 0
        while "order[{}][column]".format(i) in self._querydict:
            try:
                column = order_columns[
                    int(self._querydict.get("order[{}][column]".format(i)))
                ]
            except (ValueError, IndexError):
                column = None
            descending = self._querydict.get("order[{}][dir]".format(i)) == "desc"
            if column:
                qs, sort = self.sort_expression(qs, column, descending, i)
                order.append(sort)
            i += 1
        # the id breaks ties, so that the pages do not overlap
        return qs.order_by(*order, "pk")

    def sort_expression(self, qs, column, descending, i):
        """The ordering of one column, and `qs` with what it needs."""
        sort = self.sort_columns.get(column, column)
        if isinstance(sort, MultiValueSort):
            alias = "_sort_{}".format(i)
            aggregate = Max if descending else Min
            qs = qs.annotate(**{alias: aggregate(sort.expression)})
            sort = alias
        if isinstance(sort, str):
            sort = F(sort)
        # records without a value come last, both ways
        if descending:
            return qs, sort.desc(nulls_last=True)
        return qs, sort.asc(nulls_last=True)

    def get_order_columns(self):
        return self.get_columns()

    # rendering

    def prepare_results(self, qs):
        rows = list(qs.prefetch_related(*self.prefetch_related))
        return [[self.render_column(row, c) for c in self._columns] for row in rows]

    def render_column(self, row, column):
        render = getattr(self, "render_{}".format(column), None)
        if render:
            value = render(row)
        else:
            value = row
            for part in self.column_values.get(column, column).split("."):
                value = getattr(value, part, None)
                if value is None:
                    break
        if value is None:
            value = self.none_string
        elif isinstance(value, Model):
            value = str(value)
        if self.escape_values:
            value = escape_cell(value)
        return value

    def get_context_data(self, *args, **kwargs):
        ret = super().get_context_data(*args, **kwargs)
        if hasattr(self, "_filter_options"):
            ret.update({"filters": self._filter_options})
        return ret
