import json
import azure.functions as func
from pydantic import ValidationError
from azure.core.exceptions import ResourceNotFoundError

from domain.models import StatusBase
from infra.table_repo import upsert_status, list_statuses, get_status
from utils.http import json_response, error


def handle_upsert(req: func.HttpRequest) -> func.HttpResponse:
    try:
        data = req.get_json()
    except Exception:
        return error(400, "Invalid JSON body.")

    try:
        payload = StatusBase(**data)
    except ValidationError as ve:
        return error(422, "Validation error.", json.loads(ve.json()))

    try:
        result = upsert_status(payload)
        return json_response(result.model_dump(), 200)
    except Exception:
        return error(500, "Error updating status.")


def handle_list(req: func.HttpRequest) -> func.HttpResponse:
    application_name = req.params.get("applicationName")
    agent_name = req.params.get("agentName")
    document_type = req.params.get("documentType")

    if not application_name:
        return error(400, "Missing required query param: applicationName")

    try:
        results = list_statuses(application_name, agent_name, document_type)
        return json_response([r.model_dump() for r in results], 200)
    except Exception:
        return error(500, "Error listing statuses.")


def handle_get(req: func.HttpRequest) -> func.HttpResponse:
    application_name = req.route_params.get("applicationName")
    agent_name = req.route_params.get("agentName")
    document_type = req.route_params.get("documentType")

    if not application_name or not agent_name or not document_type:
        return error(400, "Missing path params.")

    try:
        result = get_status(application_name, agent_name, document_type)
        return json_response(result.model_dump(), 200)
    except ResourceNotFoundError:
        return error(404, "Status not found for given keys.")
    except Exception:
        return error(500, "Error retrieving status.")
