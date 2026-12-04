from typing import BinaryIO
from uuid import UUID, uuid4

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import models
from django.db.models import QuerySet

from kflaner.domain.delivery import DeliverableIssue
from kflaner.domain.errors import ValidationError
from kflaner.domain.issues import (
    DEFAULT_DONATION_AMOUNTS,
    MAX_ISSUE_TITLE_LENGTH,
    Donation,
    IssueSummary,
    display_title,
    parse_donation_amounts,
)
from kflaner.domain.issues import Issue as IssueEntity
from kflaner.models.products import Product
from kflaner.utils.media import media_url
from kflaner.utils.pagination import Page
from kflaner.utils.storage import private_storage


class Issue(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    number = models.PositiveIntegerField("Номер", unique=True)
    title = models.CharField(
        "Назва", max_length=MAX_ISSUE_TITLE_LENGTH, blank=True,
        help_text="Якщо порожньо, на сайті буде «К. Фланер №<номер> <рік>».",
    )
    description = models.TextField("Опис", blank=True)
    cover = models.ImageField("Обкладинка", upload_to="issues/", blank=True)
    published_on = models.DateField("Дата виходу", help_text="На сайті показуються лише місяць і рік.")
    is_published = models.BooleanField("Опубліковано", default=False)
    # SET_NULL: if the product is deleted in the admin, the issue stays and just stops being for sale.
    digital_product = models.OneToOneField(
        Product, on_delete=models.SET_NULL, null=True, blank=True, related_name="issue",
        verbose_name="Продукт у payment-manager", help_text="Ціна продукту — мінімальна сума внеску.",
    )
    donation_amounts = models.CharField(
        "Суми внеску, грн", max_length=100, default=DEFAULT_DONATION_AMOUNTS,
        help_text="Кнопки «Оберіть суму внеску», через кому. Кожна не менша за ціну продукту.",
    )
    pdf = models.FileField("PDF (приватний)", upload_to="issues/", storage=private_storage, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "issues"
        ordering = ["-number"]
        verbose_name = "випуск"
        verbose_name_plural = "випуски"

    def __str__(self) -> str:
        return self.title or display_title(self.number, self.published_on)

    def clean(self) -> None:
        # Runs when the admin form is saved: wrong amounts are shown on the form instead of breaking the site.
        if self.digital_product_id is None:
            return
        try:
            parse_donation_amounts(self.donation_amounts, self.digital_product.price_amount)
        except ValidationError as error:
            raise DjangoValidationError({"donation_amounts": error.message}) from error

    # ---- repository methods (used by IssueUseCases) ----

    @classmethod
    def published(cls) -> QuerySet["Issue"]:
        return cls.objects.filter(is_published=True).select_related("digital_product").prefetch_related("images")

    @classmethod
    def list_published(cls, page: Page) -> tuple[list[IssueSummary], int]:
        queryset = cls.published()
        count = queryset.count()
        return [record.to_summary() for record in queryset[page.offset : page.offset + page.limit]], count

    @classmethod
    def find_published(cls, number: int) -> IssueEntity | None:
        record = cls.published().filter(number=number).first()
        return record.to_entity() if record else None

    @classmethod
    def latest_published(cls) -> IssueEntity | None:
        record = cls.published().first()  # ordering is -number, so the first is the newest
        return record.to_entity() if record else None

    # ---- delivery of purchased PDFs (used by DeliveryUseCases) ----

    @classmethod
    def deliverable(cls) -> QuerySet["Issue"]:
        return cls.objects.filter(digital_product__isnull=False).exclude(pdf="")

    @classmethod
    def digital_issues_for(cls, product_ids: list[UUID]) -> list[DeliverableIssue]:
        return [record.to_deliverable() for record in cls.deliverable().filter(digital_product_id__in=product_ids)]

    @classmethod
    def find_deliverable(cls, number: int) -> DeliverableIssue | None:
        record = cls.deliverable().filter(number=number).first()
        return record.to_deliverable() if record else None

    @classmethod
    def open_pdf(cls, number: int) -> BinaryIO:
        return cls.objects.get(number=number).pdf.open("rb")

    # ---- conversion to domain entities ----

    def to_deliverable(self) -> DeliverableIssue:
        return DeliverableIssue(number=self.number, title=str(self), digital_product_id=self.digital_product_id)


    def to_summary(self) -> IssueSummary:
        return IssueSummary(
            id=self.id,
            number=self.number,
            title=str(self),
            cover_url=media_url(self.cover),
            published_on=self.published_on,
        )

    def to_entity(self) -> IssueEntity:
        return IssueEntity(
            **vars(self.to_summary()),
            description=self.description,
            images=tuple(media_url(image.image) for image in self.images.all()),
            donation=self._donation(),
            has_pdf=bool(self.pdf),
        )

    def _donation(self) -> Donation | None:
        product = self.digital_product
        if product is None:
            return None
        try:
            amounts = parse_donation_amounts(self.donation_amounts, product.price_amount)
        except ValidationError:
            amounts = (product.price_amount,)  # data saved before validation existed: offer just the minimum
        return Donation(
            product_id=product.id, min_amount=product.price_amount, suggested_amounts=amounts, currency=product.currency
        )


class IssueImage(models.Model):

    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField("Зображення", upload_to="issues/gallery/")
    order = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        db_table = "issue_images"
        ordering = ["order", "id"]
        verbose_name = "зображення випуску"
        verbose_name_plural = "галерея"