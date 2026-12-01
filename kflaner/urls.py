from django.urls import path

from kflaner.controllers.auth import (
    LoginController,
    LogoutController,
    MeController,
    RefreshController,
    RegisterController,
)
from kflaner.controllers.issues import (
    IssueCollectionController,
    IssueDetailController,
    IssueDownloadController,
    IssueLatestController,
)
from kflaner.controllers.products import OwnedProductCollectionController

urlpatterns = [
    path("auth/register/", RegisterController.as_view(), name="auth-register"),
    path("auth/login/", LoginController.as_view(), name="auth-login"),
    path("auth/refresh/", RefreshController.as_view(), name="auth-refresh"),
    path("auth/logout/", LogoutController.as_view(), name="auth-logout"),
    path("auth/me/", MeController.as_view(), name="auth-me"),
    path("me/products/", OwnedProductCollectionController.as_view(), name="owned-products"),
    path("issues/", IssueCollectionController.as_view(), name="issue-list"),
    path("issues/latest/", IssueLatestController.as_view(), name="issue-latest"),
    path("issues/<int:number>/", IssueDetailController.as_view(), name="issue-detail"),
    path("issues/<int:number>/download/", IssueDownloadController.as_view(), name="issue-download"),
]