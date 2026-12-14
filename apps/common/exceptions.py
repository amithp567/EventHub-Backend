from rest_framework.exceptions import APIException
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.exceptions import ValidationError

class RaiseException(APIException):
    status_code = 400
    default_detail = "Something went wrong."
    default_code = "error"

    def __init__(self, message=None, status_code=None):
        if status_code is not None:
            self.status_code = status_code

        super().__init__(
            detail=message or self.default_detail
        )


from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.exceptions import ValidationError


def custom_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)

    if response is None:
        return None

    if isinstance(exc, ValidationError):
        errors = response.data
        messages = []

        def extract_errors(data, field=None):
            if isinstance(data, dict):
                for key, value in data.items():
                    if key == "non_field_errors":
                        extract_errors(value)
                    else:
                        extract_errors(value, key)

            elif isinstance(data, list):
                for item in data:
                    extract_errors(item, field)

            else:
                if field:
                    messages.append(f"{field}: {data}")
                else:
                    messages.append(str(data))

        extract_errors(errors)

        message = messages[0] if messages else "Invalid input."

    else:
        message = str(
            response.data.get(
                "detail",
                "Something went wrong."
            )
        ) if isinstance(response.data, dict) else str(response.data)

    response.data = {
        "success": False,
        "status": response.status_code,
        "message": message
    }

    return response