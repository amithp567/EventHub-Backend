from celery import shared_task
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail

User = get_user_model()


@shared_task(queue="emails")
def send_welcome_email(user_id):
    try:
        user = User.objects.get(id=user_id)

        send_mail(
            subject="Welcome to EventHub!",
            message=f"""
Hello {user.full_name},

Welcome to EventHub!

We're excited to have you with us.
Discover events, book tickets, and enjoy amazing experiences.

Thank you for joining EventHub!

Best regards,
EventHub Team
""",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )

        return f"Welcome email sent to {user.email}"

    except User.DoesNotExist:
        return "User does not exist"