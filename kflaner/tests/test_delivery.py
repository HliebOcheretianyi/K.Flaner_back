import re
from datetime import date
from uuid import uuid4

import pytest
from django.core.files.base import ContentFile
from django.urls import reverse

from kflaner.controllers.payment_events import handle_payment_message
from kflaner.models import Issue, Product
from kflaner.tests.test_products import payment_message

pytestmark = pytest.mark.django_db

PDF_BYTES = b"%PDF-1.4 kflaner test"


@pytest.fixture
def buyer(make_user):
    return make_user(first_name="Олена")


@pytest.fixture
def product() -> Product:
    return Product.objects.create(id=uuid4(), name="№5 цифровий", price_amount=10000, currency="UAH")


@pytest.fixture(autouse=True)
def issue(settings, tmp_path, product) -> Issue:
    settings.PRIVATE_MEDIA_ROOT = tmp_path  # PDFs from tests go to a temp folder
    issue = Issue.objects.create(number=5, published_on=date(2026, 5, 1), is_published=True, digital_product=product)
    issue.pdf.save("issue-5.pdf", ContentFile(PDF_BYTES))
    return issue


def pay(buyer, product, payment_id: str = "pay-1") -> int:
    return handle_payment_message(payment_message(buyer.id, str(product.id), payment_id=payment_id))


def link_from(mailoutbox) -> str:
    return re.search(r"http://\S+", mailoutbox[0].body).group(0)


# ---------- positive ----------
# mailoutbox is a pytest-django fixture: in tests emails are not sent but collected into this list.


def test_successful_payment_sends_email_with_download_link(buyer, product, mailoutbox):
    pay(buyer, product)

    assert len(mailoutbox) == 1
    assert mailoutbox[0].to == [buyer.email]
    assert "/api/issues/5/download/?token=" in mailoutbox[0].body


def test_link_from_email_downloads_pdf_without_login(api_client, buyer, product, mailoutbox):
    pay(buyer, product)

    response = api_client.get(link_from(mailoutbox))

    assert response.status_code == 200
    assert b"".join(response.streaming_content) == PDF_BYTES


def test_logged_in_buyer_downloads_pdf(api_client, buyer, product):
    pay(buyer, product)
    api_client.force_authenticate(buyer)

    response = api_client.get(reverse("issue-download", args=[5]))

    assert response.status_code == 200
    assert response["Content-Type"] == "application/pdf"


# ---------- negative ----------


def test_redelivered_payment_does_not_send_second_email(buyer, product, mailoutbox):
    pay(buyer, product, payment_id="same")
    pay(buyer, product, payment_id="same")

    assert len(mailoutbox) == 1


def test_user_who_did_not_buy_cannot_download(user_client):
    response = user_client.get(reverse("issue-download", args=[5]))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "forbidden"


def test_link_for_one_issue_does_not_open_another(api_client, buyer, product, mailoutbox):
    pay(buyer, product)
    Issue.objects.create(number=6, published_on=date(2026, 6, 1))
    token = link_from(mailoutbox).split("token=")[1]

    response = api_client.get(reverse("issue-download", args=[6]), {"token": token})

    assert response.status_code == 401