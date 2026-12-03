from uuid import uuid4

import pytest
from rest_framework.test import APIClient

from kflaner.domain.users import Role
from kflaner.models import User

PASSWORD = "correct-horse-battery-staple"


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def make_user(db):

    def create(role: Role = Role.USER, **extra) -> User:
        extra.setdefault("is_staff", role in (Role.EDITOR, Role.ADMIN))
        return User.objects.create_user(
            email=f"{role.value}-{uuid4().hex[:8]}@example.com", password=PASSWORD, role=role, **extra
        )

    return create


@pytest.fixture
def user_client(make_user) -> APIClient:
    client = APIClient()
    client.force_authenticate(make_user(Role.USER))
    return client