from dataclasses import dataclass
from datetime import date
from uuid import UUID

from kflaner.domain.errors import ValidationError
from kflaner.utils.serialization import SerializableMixin

MAX_ISSUE_TITLE_LENGTH = 255
DEFAULT_DONATION_AMOUNTS = "70, 100, 150"
KOPECKS_PER_HRYVNIA = 100


def display_title(number: int, published_on: date) -> str:
    return f"К. Фланер №{number} {published_on.year}"


def parse_donation_amounts(text: str, min_amount: int) -> tuple[int, ...]:

    try:
        amounts = sorted({int(part) * KOPECKS_PER_HRYVNIA for part in text.split(",") if part.strip()})
    except ValueError as error:
        raise ValidationError("donation_amounts", "Use whole numbers separated by commas, e.g. 70, 100, 150.") from error
    if not amounts:
        raise ValidationError("donation_amounts", "Add at least one amount.")
    if amounts[0] < min_amount:
        raise ValidationError(
            "donation_amounts", f"Every amount must be at least the minimal donation ({min_amount // KOPECKS_PER_HRYVNIA} UAH)."
        )
    return tuple(amounts)


@dataclass(frozen=True)
class Donation(SerializableMixin):

    product_id: UUID
    min_amount: int
    suggested_amounts: tuple[int, ...]
    currency: str


@dataclass(frozen=True)
class IssueSummary(SerializableMixin):

    id: UUID
    number: int
    title: str
    cover_url: str | None
    published_on: date


@dataclass(frozen=True)
class Issue(IssueSummary):

    description: str
    images: tuple[str, ...]
    donation: Donation | None
    has_pdf: bool