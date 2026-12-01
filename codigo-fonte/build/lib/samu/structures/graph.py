"""Grafo ponderado representado por lista de adjacência.

A lista de adjacência é um dicionário de dicionários (tabelas hash):
    adj[u][v] = peso da aresta u -> v
Isso permite verificar/atualizar uma aresta em O(1) médio e percorrer os
vizinhos de ``u`` em O(grau(u)). Espaço total: O(V + E).
"""

from __future__ import annotations

from typing import Hashable, Iterator

Node = Hashable


class Graph:
    """Grafo ponderado (não direcionado por padrão) com pesos não negativos."""

    def __init__(self) -> None:
        self._adj: dict[Node, dict[Node, float]] = {}

    def add_node(self, node: Node) -> None:
        self._adj.setdefault(node, {})

    def add_edge(self, a: Node, b: Node, weight: float, directed: bool = False) -> None:
        """Adiciona aresta a->b (e b->a se não direcionada).

        Pesos negativos são proibidos, pois quebrariam a correção do Dijkstra.
        Em arestas paralelas, mantém-se a de menor peso.
        """
        if weight < 0:
            raise ValueError("peso de aresta não pode ser negativo")
        self.add_node(a)
        self.add_node(b)
        self._set_min(a, b, weight)
        if not directed:
            self._set_min(b, a, weight)

    def neighbors(self, node: Node) -> Iterator[tuple[Node, float]]:
        """Itera (vizinho, peso) de um nó. Levanta KeyError se o nó não existe."""
        return iter(self._adj[node].items())

    def nodes(self) -> Iterator[Node]:
        return iter(self._adj)

    def has_node(self, node: Node) -> bool:
        return node in self._adj

    def __contains__(self, node: object) -> bool:
        return node in self._adj

    def __len__(self) -> int:
        """Número de vértices (V)."""
        return len(self._adj)

    @property
    def edge_count(self) -> int:
        """Número de arestas dirigidas armazenadas (uma aresta não direcionada conta 2)."""
        return sum(len(adj) for adj in self._adj.values())

    def _set_min(self, a: Node, b: Node, weight: float) -> None:
        current = self._adj[a].get(b)
        if current is None or weight < current:
            self._adj[a][b] = weight
