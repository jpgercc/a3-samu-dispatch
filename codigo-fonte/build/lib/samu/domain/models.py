"""Entidades do domínio (sem lógica de algoritmos)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum


class Severity(IntEnum):
    """Gravidade do chamado (protocolo de classificação por cores).

    Valor MENOR = MAIS urgente, o que combina com um heap mínimo.
    """

    CRITICAL = 1  # vermelho
    SERIOUS = 2   # laranja
    MODERATE = 3  # amarelo
    LIGHT = 4     # verde

    @property
    def label(self) -> str:
        return {1: "CRÍTICO", 2: "GRAVE", 3: "MODERADO", 4: "LEVE"}[self.value]


class AmbulanceStatus(Enum):
    AVAILABLE = "disponível"
    BUSY = "em atendimento"


@dataclass(frozen=True)
class Incident:
    """Chamado de emergência."""

    id: int
    location: str
    severity: Severity


@dataclass
class Ambulance:
    """Viatura. ``base`` é o bairro onde fica estacionada quando disponível."""

    id: str
    base: str
    status: AmbulanceStatus = AmbulanceStatus.AVAILABLE


@dataclass(frozen=True)
class Dispatch:
    """Decisão de despacho: qual viatura vai a qual chamado e por onde."""

    incident: Incident
    ambulance_id: str
    route: list[str]
    eta_minutes: float
