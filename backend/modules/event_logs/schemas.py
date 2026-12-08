from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class EventLogCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    event_id: str = Field(min_length=1)
    event_type: str = Field(min_length=1)
    direction: Literal["inbound", "outbound"]
    partner_module: Literal["crm", "scm", "finance"]
    entity_type: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)

class EventLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_id: str
    event_type: str
    direction: str
    partner_module: str
    entity_type: str
    entity_id: str
    status: str
    processed_at: datetime | None