from pydantic import BaseModel, Field

from packages.domain.enums import LeaderAction


class SessionStartRequest(BaseModel):
    name: str = Field(default="")
    phone: str = Field(default="")

class SessionStartResponse(BaseModel):
    session_id: str

class ChatMessageRequest(BaseModel):
    message: str
    session_id: str

class CandidateMessage(BaseModel):
    message: str
    stage_fit: float = 0
    awareness_fit: float = 0
    histtorical_affinity: float = 0
    asset_relevance: float = 0
    compliance_risk: float = 0
    reasons: list[str] = Field(default_factory=list)

class LeaderDecision(BaseModel):
    decision: str
    lead_id: str
    action: LeaderAction
    message: str
    image_url: str | None = None
    video_url: str | None = None
    trace_id: str | None = None
