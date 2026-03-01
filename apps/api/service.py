from packages.observability.logging import get_logger


class OrchestratorService:
    def __init__(self) -> None:
        self.logger = get_logger(__name__)