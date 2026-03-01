from enum import Enum

class AwarenessLevel(str, Enum):
    INCONSCIENTE = "INCONSCIENTE"
    PROBLEMA = "PROBLEMA"
    SOLUCAO = "SOLUCAO"
    PRODUTO_OBJECAO = "PRODUTO_OBJECAO"
    DECIDICO = "DECIDICO"

class FunnelStage(str, Enum):
    NOVO = "NOVO"
    CADASTRADO = "CADASTRADO"
    VERIFICADO = "VERIFICADO"
    DEPOSITANTE = "DEPOSITANTE"
    APOSTADOR = "APOSTADOR"
    RECORRENTE = "RECORRENTE"

class ConsentState(str, Enum):
    OPTED_IN = "OPTED_IN"
    OPTED_OUT = "OPTED_OUT"
    UNKNOWN = "UNKNOWN"

class LeaderAction(str, Enum):
    SEND = "SEND"
    ASK = "ASK"
    HANDOFF = "HANDOFF"