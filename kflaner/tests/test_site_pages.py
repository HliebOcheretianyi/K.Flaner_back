import pytest
from django.urls import reverse

from kflaner.models import Page, PageImage, SiteSettings, SocialLink

pytestmark = pytest.mark.django_db

# Pages, contacts and social links are created by migration 0005 with texts from the Figma design.


# ---------- positive ----------


def test_about_page_comes_with_texts_from_the_design(api_client):
    response = api_client.get(reverse("page-detail", args=["about"]))

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Про нас"
    assert [section["heading"] for section in data["sections"]] == [
        "Хто ми й чому ми це робимо?",
        "Чому «К. Фланер»?",
        "Що таке часопис «К.Фланер»?",
    ]


def test_site_info_has_contacts_and_only_visible_socials(api_client):
    SocialLink.objects.filter(name="Telegram").update(is_visible=False)

    data = api_client.get(reverse("site-info")).json()

    assert data["email"] == "k.flanerr@gmail.com"
    assert data["chief_editor_name"] == "Вероніка Мартинова"
    assert [link["name"] for link in data["socials"]] == ["Instagram", "Facebook"]


def test_merch_gallery_photos_come_in_admin_order(api_client):
    merch = Page.objects.get(slug="merch")
    PageImage.objects.create(page=merch, image="pages/gallery/scarf-2.jpg", order=2)
    PageImage.objects.create(page=merch, image="pages/gallery/scarf-1.jpg", order=1)

    gallery = api_client.get(reverse("page-detail", args=["merch"])).json()["gallery"]

    assert [photo["image_url"].rsplit("/", 1)[1] for photo in gallery] == ["scarf-1.jpg", "scarf-2.jpg"]


# ---------- negative ----------


def test_unknown_page_is_not_found(api_client):
    response = api_client.get(reverse("page-detail", args=["news"]))

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_pages_cannot_be_changed_through_the_api(user_client):
    response = user_client.put(reverse("page-detail", args=["about"]), {"title": "Hacked"}, format="json")

    assert response.status_code == 405
    assert Page.objects.get(slug="about").title == "Про нас"


def test_there_is_never_a_second_settings_row():
    SiteSettings(tagline="Друга копія").save()

    assert SiteSettings.objects.count() == 1
    assert SiteSettings.load().tagline == "Друга копія"