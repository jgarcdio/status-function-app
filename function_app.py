import azure.functions as func
from app.handlers import handle_upsert, handle_list, handle_get
from logger.logging import configure_logging

logger = configure_logging()

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)

@app.route(route="v1/documentation-status", methods=["POST"])
def create_or_update_status(req: func.HttpRequest) -> func.HttpResponse:
    return handle_upsert(req)

@app.route(route="v1/documentation-status", methods=["GET"])
def list_all(req: func.HttpRequest) -> func.HttpResponse:
    return handle_list(req)

@app.route(route="v1/documentation-status/{applicationName}/{agentName}/{documentType}", methods=["GET"])
def get(req: func.HttpRequest) -> func.HttpResponse:
    return handle_get(req)
