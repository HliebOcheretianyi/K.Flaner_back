from django.http import FileResponse
from rest_framework import exceptions
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from kflaner import models
from kflaner.controllers.products import delivery_use_cases
from kflaner.use_cases.issues import IssueUseCases
from kflaner.utils.admin_access import is_content_manager
from kflaner.utils.pagination import page_from, paginated

issue_use_cases = IssueUseCases(issues=models.Issue)

# Issues are created and edited in the Django admin, so the API only reads.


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


class IssueDownloadController(APIView):


    def get(self, request: Request, number: int) -> FileResponse:
        token = request.query_params.get("token")
        if token:
            pdf = delivery_use_cases.open_pdf_by_link(token, number)
        elif request.user.is_authenticated:
            pdf = delivery_use_cases.open_pdf(request.user.id, number, is_content_manager(request.user))
        else:
            raise exceptions.NotAuthenticated()
        return FileResponse(pdf, as_attachment=True, filename=f"kflaner-{number}.pdf", content_type="application/pdf")