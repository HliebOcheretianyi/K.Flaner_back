from datetime import date
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.urls import reverse

from kflaner.models import Issue, IssueImage, Product

pytestmark = pytest.mark.django_db


def make_product(price_amount: int = 7000) -> Product:
    return Product.objects.create(id=uuid4(), name="Цифровий випуск", price_amount=price_amount, currency="UAH")


def make_issue(number: int, **fields) -> Issue:
    fields.setdefault("published_on", date(2024, 9, 1))
    fields.setdefault("is_published", True)
    return Issue.objects.create(number=number, **fields)


# ---------- positive ----------


def test_read_page_lists_published_covers_newest_first(api_client):
    make_issue(1)
    make_issue(2)
    make_issue(3, is_published=False)

    response = api_client.get(reverse("issue-list"))

    assert response.status_code == 200
    data = response.json()
    assert [item["number"] for item in data["items"]] == [2, 1]
    assert data["items"][0]["published_on"] == "2024-09-01"  # the frontend shows "Вересень 2024"
    assert "description" not in data["items"][0]


def test_issue_page_has_title_gallery_and_donation_buttons(api_client, settings, tmp_path):
    settings.PRIVATE_MEDIA_ROOT = tmp_path  # PDFs from tests go to a temp folder
    product = make_product(price_amount=7000)
    issue = make_issue(1, digital_product=product, donation_amounts="70, 100, 150")
    IssueImage.objects.create(issue=issue, image="issues/gallery/b.jpg", order=2)
    IssueImage.objects.create(issue=issue, image="issues/gallery/a.jpg", order=1)
    issue.pdf.save("issue-1.pdf", ContentFile(b"%PDF-1.4"))

    data = api_client.get(reverse("issue-detail", args=[1])).json()

    assert data["title"] == "К. Фланер №1 2024"
    assert [url.rsplit("/", 1)[1] for url in data["images"]] == ["a.jpg", "b.jpg"]
    assert data["donation"]["min_amount"] == 7000
    assert data["donation"]["suggested_amounts"] == [7000, 10000, 15000]
    assert data["has_pdf"] is True
    assert "issue-1.pdf" not in str(data)  # the PDF itself is never exposed


def test_latest_issue_is_the_newest_published(api_client):
    make_issue(1)
    make_issue(2)
    make_issue(3, is_published=False)

    response = api_client.get(reverse("issue-latest"))

    assert response.status_code == 200
    assert response.json()["number"] == 2


# ---------- negative ----------


def test_unpublished_issue_is_not_found(api_client):
    make_issue(5, is_published=False)

    response = api_client.get(reverse("issue-detail", args=[5]))

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_latest_is_not_found_while_nothing_is_published(api_client):
    make_issue(1, is_published=False)

    assert api_client.get(reverse("issue-latest")).status_code == 404


@pytest.mark.parametrize("amounts", ["50, 100", "сто", ""])
def test_admin_cannot_save_bad_donation_amounts(amounts):
    issue = Issue(number=9, published_on=date(2024, 9, 1), digital_product=make_product(7000), donation_amounts=amounts)

    with pytest.raises(ValidationError) as error:
        issue.full_clean()  # the same check the admin form runs

    assert "donation_amounts" in error.value.message_dict