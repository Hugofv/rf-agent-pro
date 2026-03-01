import datetime
from dataclasses import dataclass, field

from packages.domain.enums import AwarenessLevel, FunnelStage, ConsentSate


@dataclass(slots=True)
class Lead:
    lead_id: str
    name: str | None
    phone: str | None
    awareness_level: AwarenessLevel | None = None
    funnel_stage: FunnelStage | None = None
    consent_state: ConsentSate = ConsentSate.UNKNOWN
    tags: list[str] = field(default_factory=list)

@dataclass(slots=True)
class LeadMessage:
    role: str
    content: str
    ts: datetime
