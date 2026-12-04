from typing import Any

from drf_spectacular.extensions import OpenApiAuthenticationExtension
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema


class BearerTokenScheme(OpenApiAuthenticationExtension):

    target_class = "kflaner.utils.authentication.BearerTokenAuthentication"
    name = "BearerAuth"

    def get_security_definition(self, auto_schema):
        return {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}


def document(
    tag: str,
    summary: str,
    *,
    request: Any = None,
    parameters: list[Any] | None = None,
    status_code: int = 200,
    response: Any = OpenApiTypes.OBJECT,
    operation_id: str | None = None,
):

    return extend_schema(
        tags=[tag],
        summary=summary,
        request=request,
        parameters=parameters,
        responses={status_code: None if status_code == 204 else response},
        operation_id=operation_id,
    )