"""Mapa ILUSTRATIVO de Porto Alegre: bairros como nós, tempo de viagem (min) como peso.

Os tempos são aproximações didáticas, não dados oficiais de trânsito.
"""

from __future__ import annotations

from samu.domain import Ambulance
from samu.structures import Graph

# (bairro A, bairro B, minutos)
_EDGES: list[tuple[str, str, float]] = [
    ("Centro Histórico", "Cidade Baixa", 4),
    ("Centro Histórico", "Bom Fim", 6),
    ("Centro Histórico", "Floresta", 7),
    ("Centro Histórico", "Menino Deus", 8),
    ("Cidade Baixa", "Menino Deus", 5),
    ("Cidade Baixa", "Bom Fim", 4),
    ("Bom Fim", "Independência", 4),
    ("Bom Fim", "Santana", 5),
    ("Independência", "Moinhos de Vento", 4),
    ("Independência", "Petrópolis", 7),
    ("Moinhos de Vento", "Petrópolis", 6),
    ("Floresta", "Navegantes", 6),
    ("Floresta", "São João", 5),
    ("São João", "Sarandi", 10),
    ("Navegantes", "Sarandi", 9),
    ("Menino Deus", "Azenha", 5),
    ("Azenha", "Santana", 6),
    ("Azenha", "Partenon", 9),
    ("Santana", "Partenon", 8),
    ("Menino Deus", "Cristal", 10),
    ("Cristal", "Tristeza", 7),
    ("Cristal", "Cavalhada", 8),
    ("Tristeza", "Ipanema", 6),
    ("Cavalhada", "Ipanema", 7),
]

_BASES: dict[str, str] = {
    "SAMU-01": "Centro Histórico",
    "SAMU-02": "Moinhos de Vento",
    "SAMU-03": "Partenon",
    "SAMU-04": "Sarandi",
    "SAMU-05": "Tristeza",
}


def build_city_graph() -> Graph:
    city = Graph()
    for a, b, minutes in _EDGES:
        city.add_edge(a, b, minutes)
    return city


def build_fleet() -> list[Ambulance]:
    return [Ambulance(id=amb_id, base=base) for amb_id, base in _BASES.items()]
