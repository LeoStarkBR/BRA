from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class GraphElementData(BaseModel):
    id: str
    label: str
    type: str
    properties: Optional[Dict[str, Any]] = None

class GraphNode(BaseModel):
    data: GraphElementData

class GraphEdgeData(BaseModel):
    id: str
    source: str
    target: str
    label: str
    properties: Optional[Dict[str, Any]] = None

class GraphEdge(BaseModel):
    data: GraphEdgeData

class GraphResponse(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]
