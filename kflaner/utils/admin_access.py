from typing import Any

from django.http import HttpRequest

from kflaner.utils.permissions import is_content_manager


class EditorAccessAdmin:
    """Admin mixin: staff users with the editor or admin role get full access to the model."""

    def has_module_permission(self, request: HttpRequest) -> bool:
        return self._allowed(request)

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return self._allowed(request)

    def has_add_permission(self, request: HttpRequest, *args: Any) -> bool:
        return self._allowed(request)

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return self._allowed(request)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return self._allowed(request)

    @staticmethod
    def _allowed(request: HttpRequest) -> bool:
        return request.user.is_staff and (request.user.is_superuser or is_content_manager(request.user))