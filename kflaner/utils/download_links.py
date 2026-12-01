from urllib.parse import urlencode, urljoin
from uuid import UUID

from django.conf import settings
from django.core import signing
from django.urls import reverse

from kflaner.domain.errors import AuthenticationError

SALT = "kflaner.issue-download"


class SignedDownloadLinks:


    def create(self, user_id: UUID, number: int) -> str:
        token = signing.TimestampSigner(salt=SALT).sign(f"{user_id}:{number}")
        path = reverse("issue-download", args=[number])
        return urljoin(settings.SITE_URL, f"{path}?{urlencode({'token': token})}")

    def verify(self, token: str, number: int) -> UUID:
        try:
            value = signing.TimestampSigner(salt=SALT).unsign(token, max_age=settings.ISSUE_DOWNLOAD_LINK_MAX_AGE)
            user_id, signed_number = value.split(":")
            if int(signed_number) != number:
                raise ValueError("token is for another issue")
            return UUID(user_id)
        except (signing.BadSignature, ValueError) as error:
            raise AuthenticationError("The download link is invalid or has expired.") from error