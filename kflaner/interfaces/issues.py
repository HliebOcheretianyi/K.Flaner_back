from typing import Protocol

from kflaner.domain.issues import Issue, IssueSummary
from kflaner.utils.pagination import Page


class IssueRepository(Protocol):
    def list_published(self, page: Page) -> tuple[list[IssueSummary], int]: ...

    def find_published(self, number: int) -> Issue | None: ...

    def latest_published(self) -> Issue | None: ...