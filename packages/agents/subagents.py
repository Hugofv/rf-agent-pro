from collections.abc import Sequence

from langchain_anthropic import AnthropicLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from pydantic import Field
from pydantic.v1 import BaseModel

from packages.domain.enums import AwarenessLevel, FunnelStage
from packages.domain.schemas import CandidateMessage


class AwarenessStageOutput(BaseModel):
    awareness_level: AwarenessLevel
    funnel_stage: FunnelStage
    confidence: float = Field(ge=0, le=1)

class ContextSummary(BaseModel):
    summary: str
    objections: list[str] = Field(default_factory=list)
    preferences: list[str] = Field(default_factory=list)

class ComplianceResult(BaseModel):
    approved: bool
    violations: list[str] = Field(default_factory=list)
    risk_score: float = Field(ge=0, le=1, default=0)


class AwarenessStageClassifierAgent:
    def __init__(self, llm: AnthropicLLM) -> None:
        self.chain = (
            ChatPromptTemplate.from_messages(
                [
                    (
                        "system",
                        "Classifique o nível de consciência do cliente com base no contexto fornecido.",
                        "Respond in valid JSON with fields awareness_level, funnel_stage, confidence"
                    ),
                    ("human", "{lead_text}"),
                ]
            )
            | llm.with_structured_output(AwarenessStageOutput)
        )

    async def run(self, lead_text: str) -> AwarenessStageOutput:
        return await self.chain.ainvoke({"lead_text": lead_text})

class ContextHistoryAgent:
    async def run(self, history: Sequence[str]) -> ContextSummary:
        if not history:
            return ContextSummary(summary="No prior user history found.")
        last_context = " | ".join(history[-5:])
        objections = [m for m in history if "nao" in m.lower() or "caro" in m.lower()]
        return ContextSummary(
            summary=f"Recent user context: {last_context}",
            objections=objections[-3:],
            preferences=[]
        )

class FaqGameRulesAgent:
    async def run(self, question: str, retrieved_rules: list[str]) -> str:
        if not retrieved_rules:
            return "Não encontrei nenhuma regra relacionada a essa pergunta."
        return f"Baseado nas regras oficiais: {retrieved_rules[0]}"

class BestImageAgent:
    async def run(self, assets: list[dict], stage: FunnelStage) -> dict | None:
        if not assets:
            return None
        return max(assets, key=lambda item: item.get("stage_scores", {}).get(stage.value, 0))

class BestVideoAgent:
    async def run(self, assets: list[dict], stage: FunnelStage) -> dict | None:
        if not assets:
            return None
        return max(assets, key=lambda item: item.get("stage_scores", {}).get(stage.value, 0))

class ComplianceAgent:
    BANNED_TERMS = {"garantido", "sem risco", "promessa absoluta"}

    async def run(self, message: str, consent_opted_in: bool) -> ComplianceResult:
        violations: list[str] = []
        lowered = message.lower()
        for term in self.BANNED_TERMS:
            if term in lowered:
                violations.append(f"prohibited_claim:{term}")
        if not consent_opted_in:
            violations.append("missing_marketing_consent")
        risk_score = min(1.0, len(violations) * 0.35)
        return ComplianceResult(approved=len(violations) == 0, violations=violations, risk_score=risk_score)

def build_candidate_messages(
        awareness: AwarenessLevel,
        stage: FunnelStage,
        context: ContextSummary,
        faq_answer: str,
) -> list[CandidateMessage]:
    return [
        CandidateMessage(
            message=f"{faq_answer} Posso te mostrar a melhor opcao para seu perfil agora.",
            stage_fit=0.80 if stage == FunnelStage.DEPOSITANTE else 0.60,
            awareness_fit=0.90 if awareness in {AwarenessLevel.SOLUCAO, AwarenessLevel.PRODUTO_OBJECAO} else 0.60,
            histtorical_affinity=0.75 if context.objections else 0.55,
            asset_relevance=0.70,
            compliance_risk=0.10,
            reasons=["faq-grounded", "stage-tuned", "context-aware"],
        ),
        CandidateMessage(
            text="Entendi seu contexto. Quer uma explicacao rapida de como funciona e os proximos passos?",
            stage_fit=0.70,
            awareness_fit=0.65,
            historical_affinity=0.70,
            asset_relevance=0.40,
            compliance_risk=0.05,
            reasons=["educational", "low-friction"],
        )
    ]