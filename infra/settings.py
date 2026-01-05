import os
from functools import lru_cache
from pydantic import BaseModel, Field


class Settings(BaseModel):
    tables_conn_string: str = Field(..., alias="AZURE_TABLES_CONN_STRING")
    status_table_name: str = Field("DocumentationStatus", alias="STATUS_TABLE_NAME")

    model_config = {"populate_by_name": True}


@lru_cache()
def get_settings() -> Settings:
    env = {k: v for k, v in os.environ.items()}
    return Settings(**env)
