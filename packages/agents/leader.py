from langchain_anthropic import ChatAnthropic

from packages.agents.ranker import MessageRanker
from packages.agents.subagents import AwarenessStageClassifierAgent, ContextHistory, ContextHistoryAgent, \
    FaqGameRulesAgent, BestImageAgent, BestVideoAgent, ComplianceAgent, build_candidate_messages
from packages.config import settings
from packages.domain.enums import ConsentState, AwarenessLevel, FunnelStage, LeaderAction
from packages.domain.schemas import LeaderDecision


class LeaderAgent:
    def __init__(self) -> None:
        llm = ChatAnthropic(
            model_name=settings.antropic_model,
            temperature=0.2,
            api_key=settings.antropic_api_key or None
        )
        self.awareness_stage_agent = AwarenessStageClassifierAgent(llm)
        self.context_history_agent = ContextHistoryAgent()
        self.faq_rules_agent = FaqGameRulesAgent()
        self.best_image_agent = BestImageAgent()
        self.best_video_agent = BestVideoAgent()
        self.complience_agent = ComplianceAgent()
        self.ranker = MessageRanker()

    async def decide(
        self,
        message: str,
        history: list[str],
        faq_hits: list[str],
        image_assets: list[dict],
        video_assets: list[dict],
        consent_state: ConsentState
    ) -> LeaderDecision:
        try:
            awareness_stage = await self.awareness_stage_agent.run(message)
            awareness = awareness_stage.awareness_level
            stage = awareness_stage.funnel_stage
            confidence = awareness_stage.confidence
        except Exception:
            # Fallback keeps API responsive when LLM provider is degraded.
            awareness = AwarenessLevel.PROBLEMA
            stage = FunnelStage.NOVO
            confidence = 0.45

        context = await self.context_history_agent.run(history)
        faq_answer = await self.faq_rules_agent.run(message, faq_hits)

        candidates = build_candidate_messages(awareness, stage, context, faq_answer)
        selected_candidate = self.ranker.choose_best(candidates)

        compliance = await self.compliance_agent.run(
            selected_candidate.text,
            consent_opted_in=consent_state == ConsentState.OPTED_IN,
        )

        best_image = await self.best_image_agent.run(image_assets, stage)
        best_video = await self.best_video_agent.run(video_assets, stage)

        action = LeaderAction.SEND if compliance.approved and confidence >= 0.55 else LeaderAction.ASK
        if not compliance.approved:
            action = LeaderAction.HANDOFF

        final_message = selected_candidate.text
        if action == LeaderAction.HANDOFF:
            final_message = (
                "Para garantir conformidade e melhor atendimento, vou encaminhar seu caso para um especialista."
            )

        return LeaderDecision(
            action=action,
            message=final_message,
            awareness_level=awareness,
            funnel_stage=stage,
            confidence=confidence,
            selected_image_url=best_image["url"] if best_image else None,
            selected_video_url=best_video["url"] if best_video else None,
            compliance_approved=compliance.approved,
            compliance_violations=compliance.violations,
        )
