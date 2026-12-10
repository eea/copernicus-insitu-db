import hmac

from django.conf import settings
from django.shortcuts import get_object_or_404

from insitu.models import User
from copernicus.settings import (
    DATA_DATA_PROVIDER_EDITOR_GROUP,
    PRODUCT_EDITOR_GROUP,
    READ_ONLY_GROUP,
    API_TOKEN,
    API_PREFIX,
)


class BasePermission(object):
    def has_permission(self, request, view):
        return True

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view)


class AllowAny(BasePermission):
    """For the views that are public on purpose: a ProtectedView without any
    permission class denies everybody."""


class IsDraftObject(BasePermission):
    def has_object_permission(self, request, view, obj):
        return (
            super().has_object_permission(request, view, obj) and obj.state == "draft"
        )


class IsAuthenticated(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user and request.user.is_authenticated and request.user.is_active
        )


class HasToken(BasePermission):
    def has_permission(self, request, view):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header.startswith(API_PREFIX):
            return False
        token = auth_header[len(API_PREFIX) + 1 :]
        # no API_TOKEN configured: the API is closed
        if not API_TOKEN or not token:
            return False
        return hmac.compare_digest(token.encode(), API_TOKEN.encode())


class IsNotReadOnlyUser(IsAuthenticated):
    def has_permission(self, request, view):
        return not request.user.groups.filter(name=READ_ONLY_GROUP).exists()


class IsPublicUser(IsAuthenticated):
    def has_permission(self, request, view):
        return True


class IsSuperuser(IsAuthenticated):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.is_superuser


class CanViewReport(BasePermission):
    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated:
            return True
        return view.kwargs["query_id"] in settings.PUBLIC_REPORTS_IDS


class IsProductEditorUser(IsAuthenticated):
    def has_permission(self, request, view):
        return (
            super().has_permission(request, view)
            and request.user.groups.filter(name=PRODUCT_EDITOR_GROUP).exists()
        )


class IsProductEditorUserOrIsSuperUser(IsAuthenticated):
    def has_permission(self, request, view):
        return (
            super().has_permission(request, view)
            and request.user.groups.filter(name=PRODUCT_EDITOR_GROUP).exists()
            or request.user.is_superuser
        )


class IsOwnerUser(IsAuthenticated):
    def has_related_permission_over_object(self, request, view, obj):
        if hasattr(obj, "parent"):
            return self.has_object_permission(request, view, obj.parent)
        return False

    def has_object_permission(self, request, view, obj):
        return super().has_object_permission(request, view, obj) and (
            obj.created_by == request.user
            or request.user.is_superuser
            or obj.has_user_perm(request.user)
            or request.user in obj.created_by.team.teammates.all()
            or self.has_related_permission_over_object(request, view, obj)
        )


class IsDataProviderAndDataEditorUser(IsOwnerUser):
    def has_object_permission(self, request, view, obj):
        return (
            super().has_object_permission(request, view, obj)
            or request.user.groups.filter(
                name=DATA_DATA_PROVIDER_EDITOR_GROUP
            ).exists()
        )


class IsRequestedUser(IsAuthenticated):
    def has_permission(self, request, view):
        requesting_user = get_object_or_404(User, id=view.kwargs["sender_user"])
        return (
            super().has_permission(request, view)
            and requesting_user.team.requests.filter(id=request.user.id).first()
        )


class IsCurrentUser(IsAuthenticated):
    def has_permission(self, request, view):
        pk = view.kwargs.get("pk", None)
        if pk:
            requesting_user = get_object_or_404(User, id=pk)
        else:
            requesting_user = request.user
        return (
            super().has_permission(request, view)
            and requesting_user.id == request.user.id
        )


class IsPublicbyPublishment(BasePermission):
    def has_object_permission(self, request, view, obj):
        return super().has_object_permission(request, view, obj) and (
            obj.state == "published" or request.user.is_authenticated
        )
