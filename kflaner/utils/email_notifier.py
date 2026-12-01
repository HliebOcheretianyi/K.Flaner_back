from django.core.mail import send_mail

from kflaner.domain.delivery import IssueLink
from kflaner.domain.users import User


class EmailIssueNotifier:
    def send_issues(self, user: User, links: list[IssueLink]) -> None:
        greeting = f"Вітаємо, {user.first_name}!" if user.first_name else "Вітаємо!"
        lines = [f"№{link.issue.number} — {link.issue.title}:\n{link.url}" for link in links]
        body = "\n\n".join([
            greeting,
            "Дякуємо за підтримку «К. Фланера». Ваші цифрові випуски можна завантажити за посиланнями:",
            *lines,
            "Посилання діють обмежений час. Пізніше випуски можна завантажити з особистого кабінету.",
        ])
        send_mail(subject="Ваш випуск «К. Фланер»", message=body, from_email=None, recipient_list=[user.email])