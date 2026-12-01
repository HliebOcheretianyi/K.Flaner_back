import pytest
from django.contrib.auth.models import AnonymousUser
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from kflaner.domain.users import Role
from kflaner.utils.pagination import DEFAULT_PAGE_SIZE, page_from
from kflaner.utils.permissions import IsEditorOrReadOnly


def is_allowed(method: str, user) -> bool:
    request = getattr(APIRequestFactory(), method)("/api/anything/")
    request.user = user
    return IsEditorOrReadOnly().has_permission(request, view=None)


def page(query: str):
    return page_from(Request(APIRequestFactory().get(f"/api/anything/{query}")))


# ---------- positive ----------


def test_anonymous_can_read():
    assert is_allowed("get", AnonymousUser())


def test_editor_can_write(make_user):
    assert is_allowed("post", make_user(Role.EDITOR))


def test_admin_can_delete(make_user):
    assert is_allowed("delete", make_user(Role.ADMIN))


def test_pagination_defaults_are_used_without_params():
    assert (page("").limit, page("").offset) == (DEFAULT_PAGE_SIZE, 0)


# ---------- negative ----------


def test_anonymous_cannot_write():
    assert not is_allowed("post", AnonymousUser())


def test_regular_user_cannot_write(make_user):
    assert not is_allowed("patch", make_user(Role.USER))


@pytest.mark.parametrize("query", ["?limit=abc", "?limit=1000", "?offset=-1"])
def test_bad_pagination_params_are_rejected(query):
    with pytest.raises(ValidationError):
        page(query)