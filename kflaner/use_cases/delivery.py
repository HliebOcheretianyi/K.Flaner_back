from typing import BinaryIO
from uuid import UUID

from kflaner.domain.delivery import IssueLink
from kflaner.domain.errors import ForbiddenError, NotFoundError
from kflaner.interfaces.delivery import DeliverableIssueRepository, DownloadLinks, IssueDeliveryNotifier
from kflaner.interfaces.purchases import PurchaseRepository
from kflaner.interfaces.users import UserRepository


class DeliveryUseCases:
    def __init__(
        self,
        issues: DeliverableIssueRepository,
        purchases: PurchaseRepository,
        users: UserRepository,
        links: DownloadLinks,
        notifier: IssueDeliveryNotifier,
    ) -> None:
        self._issues = issues
        self._purchases = purchases
        self._users = users
        self._links = links
        self._notifier = notifier

    def deliver_purchased_issues(self, user_id: UUID, product_ids: list[UUID]) -> int:
        issues = self._issues.digital_issues_for(product_ids)
        user = self._users.find_active(user_id)
        if not issues or user is None:
            return 0
        links = [IssueLink(issue=issue, url=self._links.create(user.id, issue.number)) for issue in issues]
        self._notifier.send_issues(user, links)
        return len(links)

    def open_pdf(self, user_id: UUID, number: int, is_content_manager: bool = False) -> BinaryIO:
        issue = self._issues.find_deliverable(number)
        if issue is None:
            raise NotFoundError("This issue has no downloadable PDF.")
        if not is_content_manager and not self._purchases.owns(user_id, issue.digital_product_id):
            raise ForbiddenError("Buy the digital issue to download it.")
        return self._issues.open_pdf(number)

    def open_pdf_by_link(self, token: str, number: int) -> BinaryIO:
        user_id = self._links.verify(token, number)
        return self.open_pdf(user_id, number)