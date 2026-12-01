from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from kflaner import models
from kflaner.use_cases.site_content import SiteContentUseCases

site_content_use_cases = SiteContentUseCases(pages=models.Page, site=models.SiteSettings)

# Content is edited in the Django admin; the API only reads it.


class PageController(APIView):
    def get(self, request: Request, slug: str) -> Response:
        return Response(site_content_use_cases.get_page(slug).serialize())


class SiteInfoController(APIView):
    def get(self, request: Request) -> Response:
        return Response(site_content_use_cases.get_site_info().serialize())