"""Algoritmo de Dijkstra com heap binário e parada antecipada opcional."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import inf
from typing import Callable, Optional

from samu.structures import Graph, MinHeap, Node


@dataclass(frozen=True)
class ShortestPaths:
    """Resultado do Dijkstra.

    Atenção: com ``stop_when``, apenas ``reached`` (e o caminho até ele) tem
    garantia de ser ótimo; os demais nós podem ter distâncias provisórias.
    """

    source: Node
    distances: dict[Node, float] = field(default_factory=dict)
    predecessors: dict[Node, Node] = field(default_factory=dict)
    reached: Optional[Node] = None  # nó que satisfez ``stop_when`` (se houve)

    def path_to(self, target: Node) -> Optional[list[Node]]:
        """Reconstrói o caminho source -> target, ou None se inalcançável. O(V)."""
        if target not in self.distances:
            return None
        path = [target]
        while path[-1] != self.source:
            path.append(self.predecessors[path[-1]])
        path.reverse()
        return path


def dijkstra(
    graph: Graph,
    source: Node,
    stop_when: Optional[Callable[[Node], bool]] = None,
) -> ShortestPaths:
    """Menores caminhos a partir de ``source`` em grafo com pesos >= 0.

    ``stop_when(nó)`` é testado quando um nó é *finalizado* (retirado do heap
    com a distância definitiva). Se retornar True, o algoritmo para na hora.

    Complexidade: O((V + E) log V) de tempo, O(V + E) de espaço (pior caso).
    Usa "remoção preguiçosa": entradas obsoletas ficam no heap e são ignoradas.
    """
    if source not in graph:
        raise KeyError(f"nó de origem inexistente: {source!r}")

    distances: dict[Node, float] = {source: 0.0}
    predecessors: dict[Node, Node] = {}
    finalized: set[Node] = set()
    heap: MinHeap[Node] = MinHeap()
    heap.push(0.0, source)

    while heap:
        dist_u, u = heap.pop()
        if u in finalized:
            continue  # entrada obsoleta
        finalized.add(u)

        if stop_when is not None and stop_when(u):
            return ShortestPaths(source, distances, predecessors, reached=u)

        for v, weight in graph.neighbors(u):
            candidate = dist_u + weight
            if candidate < distances.get(v, inf):
                distances[v] = candidate
                predecessors[v] = u
                heap.push(candidate, v)

    return ShortestPaths(source, distances, predecessors, reached=None)
