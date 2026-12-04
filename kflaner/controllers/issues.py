from django.http import FileResponse
from drf_spectacular.types import OpenApiTypes
from rest_framework import exceptions, serializers
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from kflaner import models
from kflaner.controllers.products import delivery_use_cases
from kflaner.use_cases.issues import IssueUseCases
from kflaner.utils.admin_access import is_content_manager
from kflaner.utils.pagination import PageRequest, page_from, paginated
from kflaner.utils.schema import document

issue_use_cases = IssueUseCases(issues=models.Issue)

# Issues are created and edited in the Django admin, so the API only reads.


class DownloadParams(serializers.Serializer):
    token = serializers.CharField(required=False, help_text="Token from the purchase email link.")


class IssueCollectionController(APIView):
    @document("issues", "«Читати»: обкладинки опублікованих випусків", parameters=[PageRequest], operation_id="issues_list")
    def get(self, request: Request) -> Response:
        issues, count = issue_use_cases.list_issues(page_from(request))
        return Response(paginated(issues, count))


class IssueLatestController(APIView):
    @document("issues", "Найновіший випуск (кнопка «Новий випуск»)")
    def get(self, request: Request) -> Response:
        return Response(issue_use_cases.get_latest_issue().serialize())


class IssueDetailController(APIView):
    @document("issues", "Сторінка випуску: опис, галерея, суми внеску")
    def get(self, request: Request, number: int) -> Response:
        return Response(issue_use_cases.get_issue(number).serialize())


class IssueDownloadController(APIView):
    """GET /api/issues/<number>/download/ — the PDF, for buyers only.

    Works either with "Authorization: Bearer <access_token>" (from the frontend)
    or with "?token=..." from the link in the purchase email (no login needed).
    """

    @document("issues", "Завантажити PDF (покупець; Bearer або ?token= з листа)", parameters=[DownloadParams], response=OpenApiTypes.BINARY)
    def get(self, request: Request, number: int) -> FileResponse:
        token = request.query_params.get("token")
        if token:
            pdf = delivery_use_cases.open_pdf_by_link(token, number)
        elif request.user.is_authenticated:
            pdf = delivery_use_cases.open_pdf(request.user.id, number, is_content_manager(request.user))
        else:
            raise exceptions.NotAuthenticated()
        return FileResponse(pdf, as_attachment=True, filename=f"kflaner-{number}.pdf", content_type="application/pdf")