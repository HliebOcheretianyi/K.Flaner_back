from typing import Any

from django.http import HttpRequest

from kflaner.domain.users import Role

CONTENT_MANAGER_ROLES = (Role.EDITOR, Role.ADMIN)


def is_content_manager(user: Any) -> bool:
    """Editors and admins manage the site content; regular users only read and buy."""
    return bool(user and user.is_authenticated and user.role in CONTENT_MANAGER_ROLES)


class EditorAccessAdmin:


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