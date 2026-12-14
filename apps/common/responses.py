from rest_framework.response import Response


def api_response(
    success = True,
    message="Success",
    data=None,
    status_code=200
):
    return Response(
        {
            "success": success,
            "status": status_code,
            "message": message,
            "data": data
        },
        status=status_code
    )