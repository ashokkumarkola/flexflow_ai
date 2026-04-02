from typing import Any
from pydantic import BaseModel

class BuildRequest(BaseModel):
    prompt: str

class RunRequest(BaseModel):
    tool_name:  str
    input_data: dict[str, Any]