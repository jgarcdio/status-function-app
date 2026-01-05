from functools import lru_cache
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from azure.data.tables import TableServiceClient, UpdateMode

from domain.models import StatusBase, StatusOut, StatusEnum
from infra.settings import get_settings


@lru_cache()
def get_table_client():
    settings = get_settings()
    service = TableServiceClient.from_connection_string(settings.tables_conn_string)
    table_client = service.get_table_client(settings.status_table_name)

    try:
        table_client.create_table()
    except Exception:
        pass

    return table_client


def build_keys(application_name: str, agent_name: str, document_type: str) -> Tuple[str, str]:
    return application_name, f"{agent_name}|{document_type}"


def entity_from_model(model: StatusBase) -> Dict[str, Any]:
    pk, rk = build_keys(model.applicationName, model.agentName, model.documentType)
    return {
        "PartitionKey": pk,
        "RowKey": rk,
        "applicationName": model.applicationName,
        "agentName": model.agentName,
        "documentType": model.documentType,
        "status": model.status.value,
        "errorMessage": model.errorMessage,
        "documentSizeBytes": model.documentSizeBytes,
        "updatedAt": datetime.now(timezone.utc),
    }


def model_from_entity(entity: Dict[str, Any]) -> StatusOut:
    return StatusOut(
        applicationName=entity.get("applicationName"),
        agentName=entity.get("agentName"),
        documentType=entity.get("documentType"),
        status=StatusEnum(entity.get("status")),
        errorMessage=entity.get("errorMessage"),
        documentSizeBytes=entity.get("documentSizeBytes"),
        partitionKey=entity.get("PartitionKey"),
        rowKey=entity.get("RowKey"),
        updatedAt=entity.get("updatedAt") or datetime.now(timezone.utc),
    )


def upsert_status(model: StatusBase) -> StatusOut:
    table = get_table_client()
    table.upsert_entity(entity=entity_from_model(model), mode=UpdateMode.MERGE)

    pk, rk = build_keys(model.applicationName, model.agentName, model.documentType)
    stored = table.get_entity(partition_key=pk, row_key=rk)
    return model_from_entity(stored)


def list_statuses(
    application_name: str,
    agent_name: Optional[str] = None,
    document_type: Optional[str] = None,
) -> List[StatusOut]:
    table = get_table_client()
    filter_expr = f"PartitionKey eq '{application_name}'"
    entities = table.query_entities(query_filter=filter_expr)

    results: List[StatusOut] = []
    for ent in entities:
        s = model_from_entity(ent)
        if agent_name and s.agentName != agent_name:
            continue
        if document_type and s.documentType != document_type:
            continue
        results.append(s)

    return results


def get_status(application_name: str, agent_name: str, document_type: str) -> StatusOut:
    table = get_table_client()
    pk, rk = build_keys(application_name, agent_name, document_type)
    ent = table.get_entity(partition_key=pk, row_key=rk)
    return model_from_entity(ent)
