from django.contrib import messages
from django.core.exceptions import ObjectDoesNotExist
from django.urls import reverse
from django.http import Http404
from django.http.response import HttpResponseRedirect
from django.urls import reverse_lazy

from django.db.models import CharField, Value
from django.db.models.functions import Concat, Lower
from django.utils.html import format_html
from django_fsm import has_transition_perm

from insitu import forms
from insitu import models
from insitu.utils import get_choices, WORKFLOW_STATES
from insitu.views.listing import ListJsonView, MultiValueSort
from insitu.views.base import (
    CreatedByMixin,
    ChangesRequestedMailMixin,
)
from insitu.views.protected import (
    ProtectedTemplateView,
    ProtectedDetailView,
    LoggingProtectedUpdateView,
    LoggingProtectedCreateView,
    LoggingProtectedDeleteView,
    LoggingTransitionProtectedDetailView,
)
from insitu.views.protected.permissions import (
    IsAuthenticated,
    IsDraftObject,
    IsOwnerUser,
    IsPublicUser,
    IsNotReadOnlyUser,
)
from picklists import models as pickmodels

REQUIREMENT_DETAIL = "requirement:detail"


class GetInitialMixin:
    def get_requirement(self):
        try:
            return self.get_object()
        except AttributeError:
            pk = self.request.GET.get("pk", None)
            try:
                return models.Requirement.objects.get(pk=pk)
            except ObjectDoesNotExist:
                return

    def get_initial(self):
        requirement = self.get_requirement()
        if not requirement:
            return super().get_initial()

        initial_data = super().get_initial()
        for field in [
            "name",
            "description",
            "dissemination",
            "owner",
            "quality_control_procedure",
            "group",
        ]:
            initial_data[field] = getattr(requirement, field)
        for field in [
            "uncertainty",
            "update_frequency",
            "timeliness",
            "scale",
            "horizontal_resolution",
            "vertical_resolution",
        ]:
            for attr in ["threshold", "breakthrough", "goal"]:
                initial_data["__".join([field, attr])] = getattr(
                    getattr(requirement, field), attr
                )
        return initial_data.copy()


class RequirementDetail(ProtectedDetailView):
    template_name = "requirement/detail.html"
    model = models.Requirement
    context_object_name = "requirement"
    permission_classes = (IsPublicUser,)
    target_type = "requirement"

    def permission_denied(self, request):
        self.permission_denied_redirect = reverse("auth:login")
        return super().permission_denied(request)

    def get_object(self):
        if hasattr(self, "object"):
            return self.object
        else:
            try:
                self.object = (
                    self.model.objects.select_related(
                        "dissemination",
                        "quality_control_procedure",
                        "group",
                        "uncertainty",
                        "update_frequency",
                        "timeliness",
                        "horizontal_resolution",
                        "scale",
                        "vertical_resolution",
                        "status",
                        "created_by",
                    )
                    .prefetch_related(
                        "product_requirements",
                        "product_requirements__product",
                        "product_requirements__level_of_definition",
                        "product_requirements__relevance",
                        "product_requirements__criticality",
                        "product_requirements__barriers",
                        "product_requirements__created_by",
                        "datarequirement_set",
                        "datarequirement_set__data",
                        "datarequirement_set__level_of_compliance",
                        "datarequirement_set__created_by",
                        "datarequirement_set__created_by__team__teammates",
                        "product_requirements__created_by__team__teammates",
                        "created_by__team__teammates",
                    )
                    .get(pk=self.kwargs["pk"])
                )
            except self.model.DoesNotExist:
                raise Http404()
            return self.object

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["user_groups"] = self.request.user.groups.values_list(
            "name", flat=True
        )
        return context


class RequirementList(ProtectedTemplateView):
    template_name = "requirement/list.html"
    permission_classes = (IsPublicUser,)
    target_type = "requirements"

    def permission_denied(self, request):
        self.permission_denied_redirect = reverse("auth:login")
        return super().permission_denied(request)

    def get_context_data(self):
        context = super(RequirementList, self).get_context_data()
        disseminations = get_choices("name", model_cls=pickmodels.Dissemination)
        products = get_choices("name", model_cls=models.Product)
        quality_control_procedures = get_choices(
            "name", model_cls=pickmodels.QualityControlProcedure
        )
        groups = get_choices("name", model_cls=pickmodels.RequirementGroup)
        states = [{"title": "All", "name": "All"}] + [
            {"title": title, "name": name} for name, title in WORKFLOW_STATES
        ]
        components = get_choices("name", model_cls=models.Component)
        status_list = get_choices("name", model_cls=pickmodels.Status)
        context.update(
            {
                "disseminations": disseminations,
                "products": products,
                "quality_control_procedures": quality_control_procedures,
                "groups": groups,
                "states": states,
                "status_list": status_list,
                "components": components,
            }
        )
        return context


def metric_sort(field):
    """Sorts a metric column on its text, as shown: "T: ... - B: ... - G: ..."."""
    return Concat(
        Value("T: "),
        field + "__threshold",
        Value(" - B: "),
        field + "__breakthrough",
        Value(" - G: "),
        field + "__goal",
        output_field=CharField(),
    )


class RequirementListJson(ListJsonView):
    model = models.Requirement
    columns = [
        "id",
        "name",
        "dissemination",
        "quality_control_procedure",
        "group",
        "uncertainty",
        "update_frequency",
        "timeliness",
        "scale",
        "horizontal_resolution",
        "vertical_resolution",
        "state",
        "status",
        "essential_variables",
    ]
    column_values = {
        "dissemination": "dissemination.name",
        "quality_control_procedure": "quality_control_procedure.name",
        "group": "group.name",
        "status": "status.name",
    }
    filters = {
        "dissemination": "dissemination__name",
        "quality_control_procedure": "quality_control_procedure__name",
        "group": "group__name",
        "product": "product_requirements__product__name",
        "status": "status__name",
        "state": "state",
        "component": "product_requirements__product__component__name",
    }
    sort_columns = {
        "name": Lower("name"),
        "dissemination": "dissemination__name",
        "quality_control_procedure": "quality_control_procedure__name",
        "group": "group__name",
        "uncertainty": metric_sort("uncertainty"),
        "update_frequency": metric_sort("update_frequency"),
        "timeliness": metric_sort("timeliness"),
        "scale": metric_sort("scale"),
        "horizontal_resolution": metric_sort("horizontal_resolution"),
        "vertical_resolution": metric_sort("vertical_resolution"),
        "status": "status__name",
        "essential_variables": MultiValueSort(
            Concat(
                "essential_variables__domain",
                Value(" - "),
                "essential_variables__component",
                Value(" - "),
                "essential_variables__parameter",
                output_field=CharField(),
            )
        ),
    }
    select_related = [
        "dissemination",
        "quality_control_procedure",
        "group",
        "status",
        "uncertainty",
        "update_frequency",
        "timeliness",
        "scale",
        "horizontal_resolution",
        "vertical_resolution",
    ]
    prefetch_related = ["essential_variables"]
    permission_classes = (IsPublicUser,)

    def render_name(self, requirement):
        url = reverse(REQUIREMENT_DETAIL, kwargs={"pk": requirement.pk})
        return format_html('<a href="{}">{}</a>', url, requirement.name)

    def render_essential_variables(self, requirement):
        return ", ".join(str(ev) for ev in requirement.essential_variables.all())


class RequirementAdd(GetInitialMixin, CreatedByMixin, LoggingProtectedCreateView):
    template_name = "requirement/add.html"
    model = models.Requirement
    permission_classes = (IsAuthenticated, IsNotReadOnlyUser)
    target_type = "requirement"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "The requirement was created successfully!")
        return response

    def get_form_class(self):
        requirement = self.get_requirement()
        if requirement:
            self.post_action = "cloned requirement {pk} to".format(pk=requirement.pk)
            self.post_action_failed = "tried to clone object {pk} of".format(
                pk=requirement.pk
            )
            return forms.RequirementCloneForm
        return forms.RequirementForm

    def permission_denied(self, request):
        self.permission_denied_redirect = reverse("requirement:list")
        return super().permission_denied(request)

    def get_success_url(self):
        instance = self.object
        return reverse(REQUIREMENT_DETAIL, kwargs={"pk": instance.pk})


class RequirementEdit(GetInitialMixin, LoggingProtectedUpdateView):
    template_name = "requirement/edit.html"
    form_class = forms.RequirementForm
    model = models.Requirement
    context_object_name = "requirement"
    permission_classes = (IsOwnerUser, IsDraftObject, IsNotReadOnlyUser)
    target_type = "requirement"

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "The requirement was updated successfully!")
        return response

    def permission_denied(self, request):
        self.permission_denied_redirect = reverse("requirement:list")
        return super().permission_denied(request)

    def get_success_url(self):
        instance = self.get_object()
        return reverse(REQUIREMENT_DETAIL, kwargs={"pk": instance.pk})


class RequirementDelete(LoggingProtectedDeleteView):
    template_name = "requirement/delete.html"
    form_class = forms.DeleteConfirmationForm
    model = models.Requirement
    context_object_name = "requirement"
    permission_classes = (IsOwnerUser, IsDraftObject, IsNotReadOnlyUser)
    target_type = "requirement"

    def permission_denied(self, request):
        self.permission_denied_redirect = reverse("requirement:list")
        return super().permission_denied(request)

    def get_success_url(self):
        messages.success(self.request, "The requirement was deleted successfully!")
        return reverse("requirement:list")


class RequirementTransition(
    ChangesRequestedMailMixin, LoggingTransitionProtectedDetailView
):
    model = models.Requirement
    template_name = "requirement/transition.html"
    permission_classes = (IsAuthenticated, IsNotReadOnlyUser)
    context_object_name = "requirement"
    target_type = "requirement"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        source = self.kwargs.get("source")
        target = self.kwargs.get("target")
        transition_name = self.kwargs.get("transition")

        transition = getattr(self.object, transition_name, None)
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
        requirement = self.get_object(self.get_queryset())
        return reverse(REQUIREMENT_DETAIL, kwargs={"pk": requirement.pk})

    def post(self, request, *args, **kwargs):
        requirement = self.get_object(self.get_queryset())
        source = self.kwargs.get("source")
        target = self.kwargs.get("target")
        transition_name = self.kwargs.get("transition")
        transition = getattr(requirement, transition_name, None)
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
                        "requirement:transition",
                        kwargs={
                            "pk": requirement.pk,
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
        requirement.requesting_user = self.request.user
        transition()
        requirement.save()
        feedback = ""
        if transition_name == "request_changes":
            requirement.feedback = ""
            requirement.feedback = request.POST.get("feedback", "")
            requirement.save()
            feedback = request.POST.get("feedback", "")
            self.send_mail(requirement, requirement.name, feedback)
        return HttpResponseRedirect(
            reverse(REQUIREMENT_DETAIL, kwargs={"pk": requirement.pk})
        )


class RequirementClearFeedback(LoggingProtectedCreateView):
    model = models.Requirement
    context_object_name = "requirement"
    permission_classes = (IsOwnerUser, IsDraftObject, IsNotReadOnlyUser)
    permission_denied_redirect = reverse_lazy("requirement:list")
    target_type = "requirement"

    def post(self, request, *args, **kwargs):
        requirement = self.get_object(self.get_queryset())
        requirement.feedback = ""
        requirement.save()
        return HttpResponseRedirect(
            reverse(REQUIREMENT_DETAIL, kwargs={"pk": requirement.pk})
        )
