"""Serviço de despacho: orquestra heap (triagem), grafo (mapa) e hash (frota).

Regras de negócio:
  1. Chamados mais graves são atendidos primeiro; empate -> quem chegou antes.
  2. Cada chamado recebe a viatura DISPONÍVEL mais próxima (menor tempo de viagem).
  3. Se não há viatura livre, o chamado continua na fila.
"""

from __future__ import annotations

from typing import Iterable, Optional

from samu.algorithms import dijkstra
from samu.domain import Ambulance, AmbulanceStatus, Dispatch, Incident, Severity
from samu.structures import Graph, MinHeap


class Dispatcher:
    def __init__(self, city: Graph, ambulances: Iterable[Ambulance]) -> None:
        self._city = city
        self._queue: MinHeap[Incident] = MinHeap()          # triagem: O(log n)
        self._fleet: dict[str, Ambulance] = {}              # id -> viatura (hash)
        self._available_at: dict[str, list[str]] = {}       # bairro -> ids livres (hash)
        self._active: dict[str, Dispatch] = {}              # id -> missão em curso (hash)
        self._available_count = 0
        self._next_incident_id = 1
        for ambulance in ambulances:
            self._register(ambulance)

    # ------------------------------------------------------------ consultas
    @property
    def pending_count(self) -> int:
        return len(self._queue)

    @property
    def available_count(self) -> int:
        return self._available_count

    def fleet(self) -> list[Ambulance]:
        return list(self._fleet.values())

    # -------------------------------------------------------------- comandos
    def report_incident(self, location: str, severity: Severity) -> Incident:
        """Registra um chamado na fila de prioridade. O(log n)."""
        if location not in self._city:
            raise ValueError(f"local desconhecido: {location!r}")
        incident = Incident(self._next_incident_id, location, Severity(severity))
        self._next_incident_id += 1
        self._queue.push(incident.severity, incident)
        return incident

    def dispatch_next(self) -> Optional[Dispatch]:
        """Despacha o chamado mais urgente, se houver viatura livre.

        Uma única execução de Dijkstra a partir do local do chamado, com parada
        antecipada na primeira viatura disponível encontrada (= a mais próxima).
        """
        if self._queue.is_empty() or self._available_count == 0:
            return None

        _, incident = self._queue.peek()
        result = dijkstra(
            self._city,
            incident.location,
            stop_when=lambda node: bool(self._available_at.get(node)),
        )
        if result.reached is None:
            return None  # nenhuma viatura alcançável a partir daqui

        station = result.reached
        ambulance_id = self._available_at[station].pop(0)
        if not self._available_at[station]:
            del self._available_at[station]

        self._queue.pop()  # só remove da fila depois de ter viatura garantida
        route = result.path_to(station) or [station]
        route.reverse()    # path_to vai chamado -> viatura; queremos viatura -> chamado

        dispatch = Dispatch(incident, ambulance_id, route, result.distances[station])
        self._fleet[ambulance_id].status = AmbulanceStatus.BUSY
        self._available_count -= 1
        self._active[ambulance_id] = dispatch
        return dispatch

    def dispatch_all(self) -> list[Dispatch]:
        """Despacha enquanto houver chamados e viaturas livres."""
        dispatches: list[Dispatch] = []
        while (dispatch := self.dispatch_next()) is not None:
            dispatches.append(dispatch)
        return dispatches

    def complete_mission(self, ambulance_id: str) -> Ambulance:
        """Finaliza a missão: a viatura volta à base e fica disponível. O(1)."""
        if ambulance_id not in self._fleet:
            raise KeyError(f"viatura desconhecida: {ambulance_id!r}")
        if ambulance_id not in self._active:
            raise ValueError(f"viatura {ambulance_id!r} não está em atendimento")
        del self._active[ambulance_id]
        ambulance = self._fleet[ambulance_id]
        ambulance.status = AmbulanceStatus.AVAILABLE
        self._mark_available(ambulance)
        return ambulance

    # ------------------------------------------------------------- internos
    def _register(self, ambulance: Ambulance) -> None:
        if ambulance.id in self._fleet:
            raise ValueError(f"viatura duplicada: {ambulance.id!r}")
        if ambulance.base not in self._city:
            raise ValueError(f"base desconhecida: {ambulance.base!r}")
        self._fleet[ambulance.id] = ambulance
        if ambulance.status is AmbulanceStatus.AVAILABLE:
            self._mark_available(ambulance)

    def _mark_available(self, ambulance: Ambulance) -> None:
        self._available_at.setdefault(ambulance.base, []).append(ambulance.id)
        self._available_count += 1
