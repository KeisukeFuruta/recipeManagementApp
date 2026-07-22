from rest_framework import status
from rest_framework.views import exception_handler as drf_exception_handler


def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    not_found = status.HTTP_404_NOT_FOUND
    if response is not None and response.status_code == not_found:
        response.data = {"detail": "見つかりませんでした。"}
    return response
