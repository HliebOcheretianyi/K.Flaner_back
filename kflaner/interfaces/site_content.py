from typing import Protocol

from kflaner.domain.site_content import Page, PageSlug, SiteInfo


class PageRepository(Protocol):
    def find(self, slug: PageSlug) -> Page | None: ...


class SiteInfoRepository(Protocol):
    def site_info(self) -> SiteInfo: ...