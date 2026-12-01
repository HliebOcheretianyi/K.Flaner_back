import os

from django.conf import settings
from django.core.files.storage import FileSystemStorage


class PrivateFileStorage(FileSystemStorage):
    """Storage outside MEDIA_ROOT: files here have no public URL and are only served by our own views.

    The folder is read from settings.PRIVATE_MEDIA_ROOT on every access (not once at startup),
    so tests can point it to a temporary folder with the `settings` fixture.
    """

    def __init__(self) -> None:
        super().__init__(base_url=None)

    @property
    def base_location(self) -> str:
        return str(settings.PRIVATE_MEDIA_ROOT)

    @property
    def location(self) -> str:
        return os.path.abspath(self.base_location)


def private_storage() -> PrivateFileStorage:
    # A function (not an instance), so that migrations store a reference to it instead of a path.
    return PrivateFileStorage()