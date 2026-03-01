from dataclasses import dataclass

from packages.domain.schemas import CandidateMessage


@dataclass(slots=True)
class RankWeights:
    stage_fit: float = 0.30
    awareness_fit: float = 0.25
    historical_affinity: float = 0.20
    asset_relevance: float = 0.15
    compliance_risk: float = 0.10

class MessageRanker:
    def __init__(self, weights: RankWeights | None = None) -> None:
        self.weights = weights or RankWeights()

    def score(self, candidate: CandidateMessage) -> float:
        return  (
                self.weights.stage_fit * candidate.stage_fit
                + self.weights.awareness_fit * candidate.awareness_fit
                + self.weights.historical_affinity * candidate.historical_affinity
                + self.weights.asset_relevance * candidate.asset_relevance
                - self.weights.compliance_risk * candidate.compliance_risk
        )

    def choose_best(self, candidates: list[CandidateMessage]) -> CandidateMessage:
        if not candidates:
            return CandidateMessage(message="Nenhuma mensagem encontrada.")
        return max(candidates, key=self.score)