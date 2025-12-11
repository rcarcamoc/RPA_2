from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime

class ModuleMetadata(BaseModel):
    id: str
    name: str
    version: str
    description: str
    author: str
    entry_point: str
    dependencies: List[str]
    inputs: Dict[str, Any]
    outputs: Dict[str, Any]
    timeout: int
    retry_count: int
    env_variables: Dict[str, str]

class FlowNode(BaseModel):
    id: str
    module_id: str
    position: Dict[str, int]  # {"x": 100, "y": 100}
    config: Dict[str, Any]
    depends_on: List[str] = []

class FlowConfig(BaseModel):
    flow_id: str
    name: str
    created_at: datetime
    modules: List[FlowNode]

class ExecutionResult(BaseModel):
    execution_id: str
    status: str  # pending, running, completed, failed
    start_time: datetime
    end_time: Optional[datetime]
    logs: List[str]
    errors: List[str]
    module_results: Dict[str, Any]
