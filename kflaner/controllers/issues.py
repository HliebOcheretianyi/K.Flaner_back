from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from kflaner import models
from kflaner.use_cases.issues import IssueUseCases
from kflaner.utils.pagination import page_from, paginated

issue_use_cases = IssueUseCases(issues=models.Issue)


class IssueCollectionController(APIView):
    def get(self, request: Request) -> Response:
        issues, count = issue_use_cases.list_issues(page_from(request))
        return Response(paginated(issues, count))


class IssueLatestController(APIView):
    def get(self, request: Request) -> Response:
        return Response(issue_use_cases.get_latest_issue().serialize())


class IssueDetailController(APIView):
    def get(self, request: Request, number: int) -> Response:
        return Response(issue_use_cases.get_issue(number).serialize())