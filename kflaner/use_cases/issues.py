from kflaner.domain.errors import NotFoundError
from kflaner.domain.issues import Issue, IssueSummary
from kflaner.interfaces.issues import IssueRepository
from kflaner.utils.pagination import Page


class IssueUseCases:
    def __init__(self, issues: IssueRepository) -> None:
        self._issues = issues

    def list_issues(self, page: Page) -> tuple[list[IssueSummary], int]:
        return self._issues.list_published(page)

    def get_issue(self, number: int) -> Issue:
        issue = self._issues.find_published(number)
        if issue is None:
            raise NotFoundError("Issue not found.")
        return issue

    def get_latest_issue(self) -> Issue:
        issue = self._issues.latest_published()
        if issue is None:
            raise NotFoundError("No issues have been published yet.")
        return issue