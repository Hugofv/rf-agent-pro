from packages.agents.leader import LeaderAgent
from packages.domain.enums import ConsentState
from packages.domain.schemas import ChatMessageRequest


class SalesAgentWorkflow:
    def __init__(self, leader_agent: LeaderAgent | None = None) -> None:
        self.leader = leader_agent or LeaderAgent()

    async def execute(
        self,
        request: ChatMessageRequest,
        history: list[str],
        faq_hits: list[str],
        image_assets: list[dict],
        video_assets: list[dict],
        consent_state: ConsentState,
        trace_id: str | None = None,
    ) -> ChatMessageRequest:
        decision = await self.leader.decide(
            message=request.message,
            history=history,
            faq_hits=faq_hits,
            image_assets=image_assets,
            video_assets=video_assets,
            consent_state=consent_state
        )
        return  ChatMessageRequest(
            session_id=request.session_id,
            message=decision.message
        )