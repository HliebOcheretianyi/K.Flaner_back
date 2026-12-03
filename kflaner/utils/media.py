from urllib.parse import urljoin

from django.conf import settings
from django.db.models.fields.files import FieldFile


def media_url(file: FieldFile | None) -> str | None:
    if not file:
        return None
    return urljoin(settings.SITE_URL, file.url)