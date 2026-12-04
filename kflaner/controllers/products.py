from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from kflaner import models
from kflaner.use_cases.delivery import DeliveryUseCases
from kflaner.use_cases.products import ProductUseCases
from kflaner.use_cases.purchases import PurchaseUseCases
from kflaner.utils.download_links import SignedDownloadLinks
from kflaner.utils.email_notifier import EmailIssueNotifier
from kflaner.utils.payment_manager import PaymentManagerProducts
from kflaner.utils.schema import document

product_catalog = PaymentManagerProducts()
product_use_cases = ProductUseCases(catalog=product_catalog, products=models.Product)
# After a successful payment the buyer of a digital issue gets an email with a download link.
delivery_use_cases = DeliveryUseCases(
    issues=models.Issue,
    purchases=models.Purchase,
    users=models.User,
    links=SignedDownloadLinks(),
    notifier=EmailIssueNotifier(),
)
purchase_use_cases = PurchaseUseCases(
    purchases=models.Purchase,
    products=models.Product,
    catalog=product_catalog,
    users=models.User,
    on_purchased=delivery_use_cases.deliver_purchased_issues,
)


class OwnedProductCollectionController(APIView):
    permission_classes = [IsAuthenticated]

    @document("products", "Мої куплені продукти")
    def get(self, request: Request) -> Response:
        owned = purchase_use_cases.list_owned_products(request.user.id)
        return Response({"items": [product.serialize() for product in owned]})