import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db

MAIN_PATHS = ["/api/issues/", "/api/issues/latest/", "/api/issues/{number}/", "/api/pages/{slug}/", "/api/site/"]


@pytest.fixture
def schema(api_client) -> dict:
    response = api_client.get(reverse("api-schema"), HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert response.status_code == 200
    return response.json()


# ---------- positive ----------


@pytest.mark.parametrize("path", MAIN_PATHS)
def test_schema_describes_main_endpoint(schema, path):
    assert path in schema["paths"]


def test_swagger_ui_opens(api_client):
    assert api_client.get(reverse("api-docs")).status_code == 200


# ---------- negative ----------


def test_admin_panel_is_not_in_the_schema(schema):
    assert not any(path.startswith("/admin/") for path in schema["paths"])


def test_read_only_endpoints_document_no_write_methods(schema):
    assert set(schema["paths"]["/api/issues/"]) == {"get"}
    assert set(schema["paths"]["/api/pages/{slug}/"]) == {"get"}