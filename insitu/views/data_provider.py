# -*- coding: utf-8 -*-
from django.contrib import messages
from copernicus.settings import SITE_URL
from django.http import HttpResponseRedirect, Http404, JsonResponse
from django.urls import reverse, reverse_lazy
from django_fsm import has_transition_perm
from django.db.models import CharField, OuterRef, Prefetch, Subquery, Value
from django.db.models.functions import Coalesce, Lower
from django.utils.html import format_html
from insitu.models import (
    Component,
    DataProvider,
    DataProviderDetails,
)
from insitu import forms
from insitu.views.base import (
    CreatedByMixin,
    ChangesRequestedMailMixin,
)
from insitu.views.protected import ProtectedUpdateView
from insitu.views.protected import (
    ProtectedView,
    ProtectedTemplateView,
    ProtectedDetailView,
    LoggingProtectedUpdateView,
    LoggingProtectedCreateView,
    LoggingProtectedDeleteView,
    LoggingTransitionProtectedDetailView,
)
from insitu.views.protected import IsAuthenticated, IsNotReadOnlyUser, HasToken
from insitu.views.protected.permissions import (
    IsDataProviderAndDataEditorUser,
    IsPublicUser,
    IsDraftObject,
)
from insitu.utils import get_choices, WORKFLOW_STATES
from insitu.views.listing import ListJsonView

from picklists import models as pickmodels


class DataProviderList(ProtectedTemplateView):
    template_name = "data_provider/list.html"
    permission_classes = (IsPublicUser,)
    permission_denied_redirect = reverse_lazy("auth:login")
    target_type = "data providers"

    def get_context_data(self):
        context = super().get_context_data()
        provider_types = get_choices("name", model_cls=pickmodels.ProviderType)
        states = [{"title": "All", "name": "All"}] + [
            {"title": title, "name": name} for name, title in WORKFLOW_STATES
        ]
        components = get_choices("name", model_cls=Component)
        countries = get_choices("name", model_cls=pickmodels.Country)
        context.update(
            {
                "provider_types": provider_types,
                "states": states,
                "components": components,
                "countries": countries,
            }
        )
        return context


def first_details(field):
    """A field of the provider's first details, "-" without details (as the
    columns show)."""
    return Coalesce(
        Subquery(
            DataProviderDetails.objects.filter(data_provider=OuterRef("pk"))
            .order_by("pk")
            .values(field)[:1]
        ),
        Value("-"),
        output_field=CharField(),
    )


DETAILS_COLUMNS = {
    "acronym": "acronym",
    "address": "address",
    "phone": "phone",
    "email": "email",
    "provider_type": "provider_type__name",
}


class DataProviderListJson(ListJsonView):
    model = DataProvider
    filters = {
        "is_network": "is_network",
        "provider_type": "details__provider_type__name",
        "state": "state",
        "component": (
            "dataproviderrelation__data__datarequirement__requirement"
            "__product_requirements__product__component__name"
        ),
        "country": "countries__name",
    }
    search_fields = ["name", "native_name", "details__acronym"]
    sort_columns = {
        "name": Lower("name"),
        **{column: first_details(field) for column, field in DETAILS_COLUMNS.items()},
    }
    permission_classes = (IsPublicUser,)

    def get_columns(self):
        self.columns = [
            "id",
            "name",
            "acronym",
            "edmo",
            "address",
            "provider_type",
            "is_network",
            "state",
        ]
        if self.request.user.is_authenticated:
            self.columns = [
                "id",
                "name",
                "acronym",
                "edmo",
                "address",
                "phone",
                "email",
                "provider_type",
                "is_network",
                "state",
            ]
        return self.columns

    def get_initial_queryset(self):
        return DataProvider.objects.prefetch_related(
            Prefetch(
                "details",
                queryset=DataProviderDetails.objects.select_related(
                    "provider_type"
                ).order_by("pk"),
            )
        )

    def details(self, provider):
        details = provider.details.all()
        return details[0] if details else None

    def details_value(self, provider, field):
        details = self.details(provider)
        if details is None:
            return "-"
        if field == "provider_type":
            return details.provider_type.name
        return getattr(details, field)

    def render_name(self, provider):
        url = reverse("provider:detail", kwargs={"pk": provider.pk})
        text = format_html("<a href='{}'>{}</a>", url, provider.name)
        if provider.native_name:
            return format_html(
                """
            {}
            <span data-toggle="popover" title="Native name: {}"
                  class="glyphicon glyphicon-info-sign small">
            </span>
          """,
                text,
                provider.native_name,
            )
        return text

    def render_acronym(self, provider):
        return self.details_value(provider, "acronym")

    def render_address(self, provider):
        return self.details_value(provider, "address")

    def render_provider_type(self, provider):
        return self.details_value(provider, "provider_type")

    def render_phone(self, provider):
        phone = self.details_value(provider, "phone")
        return format_html('<a href="tel:{}">{}</a>', phone, phone)

    def render_email(self, provider):
        email = self.details_value(provider, "email")
        return format_html('<a href="mailto:{}">{}</a>', email, email)


class DataProviderDetail(ProtectedDetailView):
    model = DataProvider
    context_object_name = "provider"
    permission_classes = (IsPublicUser,)
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider"

    def get_object(self):
        if hasattr(self, "object"):
            return self.object
        else:
            try:
                self.object = (
                    self.model.objects.select_related("created_by")
                    .prefetch_related(
                        "details",
                        "details__provider_type",
                        "created_by__team",
                        "dataproviderrelation_set",
                        "dataproviderrelation_set__data",
                    )
                    .get(pk=self.kwargs["pk"])
                )
            except self.model.DoesNotExist:
                raise Http404()
            return self.object

    def get_template_names(self):
        provider = self.object
        if provider.is_network:
            return ["data_provider/network/detail.html"]
        return ["data_provider/non_network/detail.html"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user_groups"] = self.request.user.groups.values_list(
            "name", flat=True
        )
        return context

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        return response


class DataProviderAddNetwork(CreatedByMixin, LoggingProtectedCreateView):
    template_name = "data_provider/network/add.html"
    form_class = forms.DataProviderNetworkForm
    permission_classes = (IsAuthenticated, IsNotReadOnlyUser)
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider network"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "details" not in context:
            context["details"] = forms.DataProviderDetailsForm()
        return context

    def form_valid(self, form):
        details_form = forms.DataProviderDetailsForm(data=form.data)
        if not details_form.is_valid():
            return self.form_invalid(form)
        super().form_valid(form)
        data = form.data.copy()
        data["data_provider"] = self.object.pk
        details_form = forms.DataProviderDetailsForm(data=data)
        details_form.save(created_by=self.object.created_by)
        messages.success(
            self.request, "The data provider network was created successfully!"
        )
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        details_form = forms.DataProviderDetailsForm(form.data)
        details_form.is_valid()
        return self.render_to_response(
            self.get_context_data(form=form, details=details_form)
        )

    def get_success_url(self):
        return reverse("provider:detail", kwargs={"pk": self.object.pk})


class DataProviderAddNonNetwork(CreatedByMixin, LoggingProtectedCreateView):
    template_name = "data_provider/non_network/add.html"
    form_class = forms.DataProviderNonNetworkForm
    permission_classes = (IsAuthenticated, IsNotReadOnlyUser)
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "details" not in context:
            context["details"] = forms.DataProviderDetailsForm()
        return context

    def form_valid(self, form):
        details_form = forms.DataProviderDetailsForm(data=form.data)
        if not details_form.is_valid():
            return self.form_invalid(form)
        super().form_valid(form)
        data = form.data.copy()
        data["data_provider"] = self.object.pk
        details_form = forms.DataProviderDetailsForm(data=data)
        details_form.save(created_by=self.object.created_by)
        messages.success(self.request, "The data provider was created successfully!")
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        details_form = forms.DataProviderDetailsForm(form.data)
        details_form.is_valid()
        return self.render_to_response(
            self.get_context_data(form=form, details=details_form)
        )

    def get_success_url(self):
        return reverse("provider:detail", kwargs={"pk": self.object.pk})


class DataProviderEditNetwork(LoggingProtectedUpdateView):
    template_name = "data_provider/network/edit.html"
    form_class = forms.DataProviderNetworkForm
    context_object_name = "provider"
    model = DataProvider
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider network"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "details" not in context:
            details = self.object.details.first()
            context["details"] = forms.DataProviderDetailsForm(instance=details)
        return context

    def _update_objects(self, form):
        self.object = form.save()
        details = self.object.details.first()
        data = form.data.copy()
        data["data_provider"] = self.object.pk
        details_form = forms.DataProviderDetailsForm(instance=details, data=data)
        details_form.save()

    def form_valid(self, form):
        details_form = forms.DataProviderDetailsForm(data=form.data)
        if not details_form.is_valid():
            return self.form_invalid(form)
        self._update_objects(form)
        messages.success(
            self.request, "The data provider network was updated successfully!"
        )
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        details_form = forms.DataProviderDetailsForm(form.data)
        details_form.is_valid()
        return self.render_to_response(
            self.get_context_data(form=form, details=details_form)
        )

    def get_success_url(self):
        return reverse("provider:detail", kwargs={"pk": self.object.pk})


class DataProviderEditNonNetwork(LoggingProtectedUpdateView):
    template_name = "data_provider/non_network/edit.html"
    form_class = forms.DataProviderNonNetworkForm
    context_object_name = "provider"
    model = DataProvider
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if "details" not in context:
            details = self.object.details.first()
            context["details"] = forms.DataProviderDetailsForm(instance=details)
        return context

    def _update_objects(self, form):
        self.object = form.save()
        details = self.object.details.first()
        data = form.data.copy()
        data["data_provider"] = self.object.pk
        details_form = forms.DataProviderDetailsForm(instance=details, data=data)
        details_form.save()

    def form_valid(self, form):
        details_form = forms.DataProviderDetailsForm(data=form.data)
        if not details_form.is_valid():
            return self.form_invalid(form)
        self._update_objects(form)
        messages.success(self.request, "The data provider was updated successfully!")
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        details_form = forms.DataProviderDetailsForm(form.data)
        details_form.is_valid()
        return self.render_to_response(
            self.get_context_data(form=form, details=details_form)
        )

    def get_success_url(self):
        return reverse("provider:detail", kwargs={"pk": self.object.pk})


class DataProviderEditNetworkMembers(ProtectedUpdateView):
    template_name = "data_provider/network/edit_members.html"
    form_class = forms.DataProviderNetworkMembersForm
    context_object_name = "provider"
    model = DataProvider
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(
            self.request,
            "The members for this data provider network were updated successfully!",
        )
        return response

    def get_success_url(self):
        return reverse("provider:detail", kwargs={"pk": self.object.pk})


class DataProviderDeleteNetwork(LoggingProtectedDeleteView):
    template_name = "data_provider/network/delete.html"
    form_class = forms.DeleteConfirmationForm
    context_object_name = "provider"
    model = DataProvider
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider network"

    def get_success_url(self):
        messages.success(
            self.request, "The data provider network was deleted successfully!"
        )
        return reverse("provider:list")


class DataProviderDeleteNonNetwork(LoggingProtectedDeleteView):
    template_name = "data_provider/non_network/delete.html"
    form_class = forms.DeleteConfirmationForm
    context_object_name = "provider"
    model = DataProvider
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "data provider"

    def get_success_url(self):
        messages.success(self.request, "The data provider was deleted successfully!")
        return reverse("provider:list")


class DataProviderTransition(
    ChangesRequestedMailMixin, LoggingTransitionProtectedDetailView
):
    model = DataProvider
    template_name = "data_provider/transition.html"
    permission_classes = (IsAuthenticated, IsNotReadOnlyUser)
    context_object_name = "provider"
    target_type = "data provider"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        source = self.kwargs.get("source")
        target = self.kwargs.get("target")
        transition = self.kwargs.get("transition")
        transition = getattr(self.object, transition, None)
        try:
            if not has_transition_perm(transition, self.request.user):
                raise Http404()
        except AttributeError:
            raise Http404()
        context.update(
            {
                "target": target,
                "source": source,
            }
        )
        return context

    def get_success_url(self, **kwargs):
        data_provider = self.get_object(self.get_queryset())
        return reverse("provider:detail", kwargs={"pk": data_provider.pk})

    def post(self, request, *args, **kwargs):
        data_provider = self.get_object(self.get_queryset())
        source = self.kwargs.get("source")
        target = self.kwargs.get("target")
        transition_name = self.kwargs.get("transition")
        transition = getattr(data_provider, transition_name, None)
        try:
            if not has_transition_perm(transition, self.request.user):
                raise Http404()
        except AttributeError:
            raise Http404()
        if transition_name == "request_changes":
            if not request.POST.get("feedback", ""):
                messages.error(
                    request, "Feedback is required when requesting changes."
                )
                return HttpResponseRedirect(
                    reverse(
                        "provider:transition",
                        kwargs={
                            "pk": data_provider.pk,
                            "source": source,
                            "target": target,
                            "transition": transition_name,
                        },
                    )
                )
        self.post_action = "changed state from {source} to {target} for".format(
            source=source, target=target
        )
        id = self.get_object_id()
        self.log_action(request, self.post_action, id)
        data_provider.requesting_user = self.request.user
        transition()
        data_provider.save()
        feedback = ""
        if transition_name == "request_changes":
            data_provider.feedback = ""
            data_provider.feedback = request.POST.get("feedback", "")
            data_provider.save()
            feedback = request.POST.get("feedback", "")
            self.send_mail(data_provider, data_provider.name, feedback)
        return HttpResponseRedirect(
            reverse("provider:detail", kwargs={"pk": data_provider.pk})
        )
        raise Http404()


class DataProviderClearFeedback(LoggingProtectedCreateView):
    model = DataProvider
    context_object_name = "provider"
    permission_classes = (
        IsDataProviderAndDataEditorUser,
        IsDraftObject,
        IsNotReadOnlyUser,
    )
    permission_denied_redirect = reverse_lazy("provider:list")
    target_type = "provider"

    def post(self, request, *args, **kwargs):
        provider = self.get_object(self.get_queryset())
        provider.feedback = ""
        provider.save()
        return HttpResponseRedirect(
            reverse("provider:detail", kwargs={"pk": provider.pk})
        )


class DataProviderListApiView(ProtectedView):
    permission_classes = (HasToken,)

    def get_components(self, request):
        return (
            Component.objects.all()
            .prefetch_related(
                "products",
                "products__product_requirements",
                "products__product_requirements__requirement",
                "products__product_requirements__requirement__datarequirement_set",
                "products__product_requirements__requirement__datarequirement_set__data",
                "products__product_requirements__requirement__datarequirement_set__data__dataproviderrelation_set",
            )
            .select_related("service")
        )

    def get_providers_grouped_by_components(self, request):
        components = self.get_components(request)
        providers_grouped_by_components = []
        for component in components:
            entry = {
                "id": component.id,
                "name": component.name,
                "service_id": component.service.id,
                "service_name": component.service.name,
                "data_providers": [],
            }
            for product in component.products.all():
                for requirement in product.product_requirements.all():
                    for (
                        data_requirement
                    ) in requirement.requirement.datarequirement_set.all():
                        for (
                            dp_relation
                        ) in data_requirement.data.dataproviderrelation_set.all():
                            if dp_relation.provider_id not in entry["data_providers"]:
                                if (
                                    dp_relation.provider_id
                                    not in entry["data_providers"]
                                ):
                                    entry["data_providers"].append(
                                        dp_relation.provider_id
                                    )
            providers_grouped_by_components.append(entry)
        return providers_grouped_by_components

    def get_data_providers(self, request):
        return (
            DataProvider.objects.all()
            .prefetch_related(
                "countries",
                "members",
                "networks",
            )
            .annotate(
                acronym=Subquery(
                    DataProviderDetails.objects.filter(
                        data_provider=OuterRef("pk"), _deleted=False
                    ).values_list("acronym", flat=True)[:1]
                ),
                website=Subquery(
                    DataProviderDetails.objects.filter(
                        data_provider=OuterRef("pk"), _deleted=False
                    ).values_list("website", flat=True)[:1]
                ),
                provider_type=Subquery(
                    DataProviderDetails.objects.filter(
                        data_provider=OuterRef("pk")
                    ).values_list("provider_type__name", flat=True)[:1]
                ),
            )
        )

    def get(self, request, *args, **kwargs):
        data = []

        providers_grouped_by_components = self.get_providers_grouped_by_components(
            request
        )

        data_providers = self.get_data_providers(request)

        providers_components = {}
        for provider in data_providers:

            components = []
            for component in providers_grouped_by_components:
                if provider.id in component["data_providers"]:
                    if component["id"] not in [x["id"] for x in components]:
                        components.append(
                            {
                                "id": component["id"],
                                "name": component["name"],
                                "service_id": component["service_id"],
                                "service_name": component["service_name"],
                            }
                        )
            providers_components[provider.id] = components
        for provider in data_providers:
            components = providers_components[provider.id]
            providers_components_dict = {}
            for component in components:
                providers_components_dict[component["id"]] = component
            for network in provider.networks.all():
                for entry in providers_components[network.id]:
                    if not providers_components_dict.get(entry["id"]):
                        providers_components_dict[entry["id"]] = entry
            components = list(providers_components_dict.values())
            entry = {
                "id": provider.id,
                "acronym": provider.acronym,
                "name": provider.name,
                "native_name": provider.native_name,
                "provider_type": provider.provider_type,
                "countries": [
                    {"code": country.code, "name": country.name}
                    for country in provider.countries.all()
                ],
                "link": SITE_URL
                + reverse("provider:detail", kwargs={"pk": provider.id}),
                "members": [member.id for member in provider.members.all()],
                "website": provider.website,
                "components": components,
                "is_network": provider.is_network,
            }
            data.append(entry)
        return JsonResponse(data, safe=False)
