from dataclasses import dataclass
from typing import Any

from rest_framework import serializers
from rest_framework.request import Request

DEFAULT_PAGE_SIZE = 12
MAX_PAGE_SIZE = 50


@dataclass(frozen=True)
class Page:
    limit: int
    offset: int


class PageRequest(serializers.Serializer):
    limit = serializers.IntegerField(min_value=1, max_value=MAX_PAGE_SIZE, default=DEFAULT_PAGE_SIZE)
    offset = serializers.IntegerField(min_value=0, default=0)


def page_from(request: Request) -> Page:
    params = PageRequest(data=request.query_params)
    params.is_valid(raise_exception=True)
    return Page(**params.validated_data)


def paginated(items: list[Any], count: int) -> dict[str, Any]:
    return {"items": [item.serialize() for item in items], "count": count}