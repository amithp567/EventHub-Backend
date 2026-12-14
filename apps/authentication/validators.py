import re
from django.core.exceptions import ValidationError


class StrongPasswordValidator:

    def validate(self, password, user=None):

        if not re.search(r'[A-Z]', password):
            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not re.search(r'[a-z]', password):
            raise ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not re.search(r'\d', password):
            raise ValidationError(
                "Password must contain at least one digit."
            )

        if not re.search(r'[^a-zA-Z0-9\s]', password):
            raise ValidationError(
                "Password must contain at least one special character."
            )

    def get_help_text(self):
        return (
            "Your password must contain at least one uppercase letter, "
            "one lowercase letter, one digit, and one special character."
        )