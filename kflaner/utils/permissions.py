from typing import Any

from rest_framework.permissions import SAFE_METHODS, BasePermission
from rest_framework.request import Request

from kflaner.domain.users import Role

CONTENT_MANAGER_ROLES = (Role.EDITOR, Role.ADMIN)


def is_content_manager(user: Any) -> bool:
    return bool(user and user.is_authenticated and user.role in CONTENT_MANAGER_ROLES)


class IsEditorOrReadOnly(BasePermission):
    """Anyone can read; only editors and admins can create, change or delete."""

    def has_permission(self, request: Request, view: Any) -> bool:
        return request.method in SAFE_METHODS or is_content_manager(request.user)