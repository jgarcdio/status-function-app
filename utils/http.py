import json
from typing import Any
import azure.functions as func


def json_response(body: Any, status_code: int = 200) -> func.HttpResponse:
    return func.HttpResponse(
        json.dumps(body, ensure_ascii=False, default=str),
        status_code=status_code,
        mimetype="application/json",
    )


def error(status_code: int, message: str, detail: Any = None) -> func.HttpResponse:
    payload = {"message": message}
    if detail is not None:
        payload["detail"] = detail
    return json_response(payload, status_code=status_code)
