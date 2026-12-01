from typing import BinaryIO, Protocol
from uuid import UUID

from kflaner.domain.delivery import DeliverableIssue, IssueLink
from kflaner.domain.users import User


class DeliverableIssueRepository(Protocol):
    def digital_issues_for(self, product_ids: list[UUID]) -> list[DeliverableIssue]: ...

    def find_deliverable(self, number: int) -> DeliverableIssue | None: ...

    def open_pdf(self, number: int) -> BinaryIO: ...


class DownloadLinks(Protocol):
    def create(self, user_id: UUID, number: int) -> str: ...

    def verify(self, token: str, number: int) -> UUID: ...


class IssueDeliveryNotifier(Protocol):
    def send_issues(self, user: User, links: list[IssueLink]) -> None: ...