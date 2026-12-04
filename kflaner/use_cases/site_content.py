from kflaner.domain.errors import NotFoundError
from kflaner.domain.site_content import Page, PageSlug, SiteInfo
from kflaner.interfaces.site_content import PageRepository, SiteInfoRepository


class SiteContentUseCases:
    def __init__(self, pages: PageRepository, site: SiteInfoRepository) -> None:
        self._pages = pages
        self._site = site

    def get_page(self, slug: str) -> Page:
        # An unknown slug is answered with 404 right away, without a database query.
        page = self._pages.find(PageSlug(slug)) if slug in PageSlug else None
        if page is None:
            raise NotFoundError("Page not found.")
        return page

    def get_site_info(self) -> SiteInfo:
        return self._site.site_info()