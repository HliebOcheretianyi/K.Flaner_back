from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from kflaner.utils.serialization import SerializableMixin

MAX_TITLE_LENGTH = 255
MAX_NAME_LENGTH = 150


class PageSlug(StrEnum):
    """Text pages from the design. Their content is edited in the Django admin."""

    ABOUT = "about"  # «Про нас»
    LETTER = "letter"  # the letter from K. Flaner that opens on a click on the logo
    MERCH = "merch"  # «Мерч»: text, photos, how to order
    JOIN = "join"  # «Як долучитися»
    ISSUE_PURCHASE = "issue-purchase"  # «Як завантажити випуск?» block, the same on every issue page


@dataclass(frozen=True)
class PageSection(SerializableMixin):
    """One block of a page: an optional heading, text (Markdown) and an optional picture."""

    heading: str
    body: str
    image_url: str | None


@dataclass(frozen=True)
class GalleryImage(SerializableMixin):
    image_url: str
    caption: str


@dataclass(frozen=True)
class Page(SerializableMixin):
    slug: PageSlug
    title: str
    sections: tuple[PageSection, ...]
    gallery: tuple[GalleryImage, ...]
    updated_at: datetime


@dataclass(frozen=True)
class SocialLink(SerializableMixin):
    name: str
    url: str


@dataclass(frozen=True)
class SiteInfo(SerializableMixin):

    tagline: str
    email: str
    phone: str
    chief_editor_name: str
    chief_editor_role: str
    socials: tuple[SocialLink, ...]