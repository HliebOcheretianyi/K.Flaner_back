from uuid import uuid4

import pytest
from rest_framework.test import APIClient

from kflaner.domain.users import Role
from kflaner.models import User

PASSWORD = "correct-horse-battery-staple"


@pytest.fixture
def api_client() -> APIClient:
    """Anonymous client: no token, like a guest on the site."""
    return APIClient()


@pytest.fixture
def make_user(db):
    """Factory fixture: make_user(Role.EDITOR) creates a user with that role and a unique email."""

    def create(role: Role = Role.USER, **extra) -> User:
        return User.objects.create_user(
            email=f"{role.value}-{uuid4().hex[:8]}@example.com",
            password=PASSWORD,
            role=role,
            is_staff=role in (Role.EDITOR, Role.ADMIN),
            **extra,
        )

    return create


def client_for(user: User) -> APIClient:
    # force_authenticate skips the JWT check: auth is tested separately, here we test the features.
    client = APIClient()
    client.force_authenticate(user)
    return client


@pytest.fixture
def user_client(make_user) -> APIClient:
    return client_for(make_user(Role.USER))


@pytest.fixture
def editor_client(make_user) -> APIClient:
    return client_for(make_user(Role.EDITOR))