from django.apps import AppConfig


class KflanerConfig(AppConfig):
    name = "kflaner"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from kflaner.utils import schema  