from types import SimpleNamespace

import pytest
from rest_framework.exceptions import ValidationError
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from kflaner.domain.users import Role
from kflaner.utils.admin_access import EditorAccessAdmin
from kflaner.utils.media import media_url
from kflaner.utils.pagination import DEFAULT_PAGE_SIZE, page_from


def page(query: str):
    return page_from(Request(APIRequestFactory().get(f"/api/anything/{query}")))


def admin_allows(user) -> bool:
    request = APIRequestFactory().get("/admin/")
    request.user = user
    return EditorAccessAdmin().has_change_permission(request)


# ---------- positive ----------


def test_pagination_defaults_are_used_without_params():
    assert (page("").limit, page("").offset) == (DEFAULT_PAGE_SIZE, 0)


def test_editor_gets_access_to_content_in_admin(make_user):
    assert admin_allows(make_user(Role.EDITOR))


def test_media_url_is_absolute(settings):
    settings.SITE_URL = "https://kflaner.example"
    uploaded_file = SimpleNamespace(url="/media/issues/cover.jpg")

    assert media_url(uploaded_file) == "https://kflaner.example/media/issues/cover.jpg"


# ---------- negative ----------


def test_regular_user_gets_no_access_in_admin(make_user):
    assert not admin_allows(make_user(Role.USER, is_staff=True))


def test_editor_without_staff_flag_gets_no_access_in_admin(make_user):
    assert not admin_allows(make_user(Role.EDITOR, is_staff=False))


@pytest.mark.parametrize("query", ["?limit=abc", "?limit=1000", "?offset=-1"])
def test_bad_pagination_params_are_rejected(query):
    with pytest.raises(ValidationError):
        page(query)