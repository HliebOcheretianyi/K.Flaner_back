from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class DeliverableIssue:

    number: int
    title: str
    digital_product_id: UUID


@dataclass(frozen=True)
class IssueLink:
    issue: DeliverableIssue
    url: str