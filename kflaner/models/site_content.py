from django.db import models

from kflaner.domain.site_content import MAX_NAME_LENGTH, MAX_TITLE_LENGTH, GalleryImage, PageSlug, SiteInfo
from kflaner.domain.site_content import Page as PageEntity
from kflaner.domain.site_content import PageSection as PageSectionEntity
from kflaner.domain.site_content import SocialLink as SocialLinkEntity
from kflaner.utils.media import media_url

PAGE_LABELS = {
    PageSlug.ABOUT.value: "Про нас",
    PageSlug.LETTER.value: "Лист К. Фланер (лого)",
    PageSlug.MERCH.value: "Мерч",
    PageSlug.JOIN.value: "Як долучитися",
    PageSlug.ISSUE_PURCHASE.value: "Блок «Як завантажити випуск?»",
}
MARKDOWN_HELP = "Абзаци розділяйте порожнім рядком. Посилання: [текст](https://...), жирний: **текст**, список: рядки з «- »."


class Page(models.Model):
    slug = models.CharField("Сторінка", max_length=32, choices=list(PAGE_LABELS.items()), unique=True)
    title = models.CharField("Заголовок", max_length=MAX_TITLE_LENGTH)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        db_table = "pages"
        ordering = ["slug"]
        verbose_name = "сторінка"
        verbose_name_plural = "сторінки"

    def __str__(self) -> str:
        return self.get_slug_display()

    @classmethod
    def find(cls, slug: PageSlug) -> PageEntity | None:
        record = cls.objects.prefetch_related("sections", "gallery").filter(slug=slug).first()
        return record.to_entity() if record else None

    def to_entity(self) -> PageEntity:
        return PageEntity(
            slug=PageSlug(self.slug),
            title=self.title,
            sections=tuple(section.to_entity() for section in self.sections.all()),
            gallery=tuple(image.to_entity() for image in self.gallery.all()),
            updated_at=self.updated_at,
        )


class PageSection(models.Model):
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="sections")
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    heading = models.CharField("Підзаголовок", max_length=MAX_TITLE_LENGTH, blank=True)
    body = models.TextField("Текст", blank=True, help_text=MARKDOWN_HELP)
    image = models.ImageField("Зображення", upload_to="pages/", blank=True)

    class Meta:
        db_table = "page_sections"
        ordering = ["order", "id"]
        verbose_name = "блок"
        verbose_name_plural = "блоки сторінки"

    def __str__(self) -> str:
        return self.heading or f"Блок {self.order}"

    def to_entity(self) -> PageSectionEntity:
        return PageSectionEntity(heading=self.heading, body=self.body, image_url=media_url(self.image))


class PageImage(models.Model):
    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="gallery")
    image = models.ImageField("Фото", upload_to="pages/gallery/")
    caption = models.CharField("Підпис", max_length=MAX_TITLE_LENGTH, blank=True)
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        db_table = "page_images"
        ordering = ["order", "id"]
        verbose_name = "фото"
        verbose_name_plural = "галерея сторінки"

    def to_entity(self) -> GalleryImage:
        return GalleryImage(image_url=media_url(self.image), caption=self.caption)


class SiteSettings(models.Model):
    """A single row with the data many pages share. Always has id=1."""

    SINGLETON_ID = 1

    tagline = models.TextField("Текст на головній", blank=True)
    email = models.EmailField("Email редакції", blank=True)
    phone = models.CharField("Телефон редакції", max_length=32, blank=True)
    chief_editor_name = models.CharField("Головна редакторка: імʼя", max_length=MAX_NAME_LENGTH, blank=True)
    chief_editor_role = models.CharField("Головна редакторка: посада", max_length=MAX_NAME_LENGTH, blank=True)
    updated_at = models.DateTimeField("Оновлено", auto_now=True)

    class Meta:
        db_table = "site_settings"
        verbose_name = "налаштування сайту"
        verbose_name_plural = "налаштування сайту"

    def __str__(self) -> str:
        return "Налаштування сайту"

    def save(self, *args, **kwargs) -> None:
        self.pk = self.SINGLETON_ID  # whatever happens, there is only one row
        super().save(*args, **kwargs)

    @classmethod
    def load(cls) -> "SiteSettings":
        settings, _ = cls.objects.get_or_create(pk=cls.SINGLETON_ID)
        return settings

    @classmethod
    def site_info(cls) -> SiteInfo:
        settings = cls.load()
        return SiteInfo(
            tagline=settings.tagline,
            email=settings.email,
            phone=settings.phone,
            chief_editor_name=settings.chief_editor_name,
            chief_editor_role=settings.chief_editor_role,
            socials=tuple(link.to_entity() for link in SocialLink.objects.filter(is_visible=True)),
        )


class SocialLink(models.Model):
    name = models.CharField("Назва", max_length=50, help_text="Наприклад: Instagram, Facebook, Telegram.")
    url = models.URLField("Посилання")
    order = models.PositiveSmallIntegerField("Порядок", default=0)
    is_visible = models.BooleanField("Показувати", default=True)

    class Meta:
        db_table = "social_links"
        ordering = ["order", "id"]
        verbose_name = "соцмережа"
        verbose_name_plural = "соцмережі"

    def __str__(self) -> str:
        return self.name

    def to_entity(self) -> SocialLinkEntity:
        return SocialLinkEntity(name=self.name, url=self.url)