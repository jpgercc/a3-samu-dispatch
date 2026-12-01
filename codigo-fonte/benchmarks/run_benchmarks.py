"""Benchmarks empíricos para validar a análise de complexidade (Etapa 4).

Uso (na raiz do projeto):
    python -m benchmarks.run_benchmarks           # completo
    python -m benchmarks.run_benchmarks --quick   # tamanhos menores

Ideia central: se T(n) ~ c * f(n), então T(n) / f(n) deve ficar ~constante
quando n cresce. É isso que as colunas "normalizado" mostram.
"""

from __future__ import annotations

import argparse
import random
import time
import tracemalloc
from math import inf, log2
from typing import Callable

from samu.algorithms import dijkstra
from samu.domain import Ambulance, Severity
from samu.services import Dispatcher
from samu.structures import Graph, MinHeap

SEED = 2026


def best_of(fn: Callable[[], object], repeat: int = 3) -> float:
    """Menor tempo (s) entre ``repeat`` execuções - reduz ruído do sistema."""
    best = inf
    for _ in range(repeat):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best


def random_graph(n: int, extra_edges_per_node: int = 3, seed: int = SEED) -> Graph:
    """Grafo conexo: árvore aleatória (garante conectividade) + arestas extras. E ~ 4V."""
    rng = random.Random(seed)
    g = Graph()
    for v in range(1, n):
        g.add_edge(v, rng.randrange(v), rng.randint(1, 20))
    for _ in range(extra_edges_per_node * n):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            g.add_edge(a, b, rng.randint(1, 20))
    return g


# ------------------------------------------------------------------ heap
def bench_heap(sizes: list[int]) -> None:
    print("\n[1] MinHeap: n inserções + n remoções  (esperado: O(n log n))")
    print(f"{'n':>9} {'tempo (ms)':>12} {'ns por (n·log2 n)':>20}")
    for n in sizes:
        rng = random.Random(SEED)
        values = [rng.random() for _ in range(n)]

        def run() -> None:
            heap: MinHeap[int] = MinHeap()
            for i, v in enumerate(values):
                heap.push(v, i)
            while heap:
                heap.pop()

        t = best_of(run)
        print(f"{n:>9,} {t * 1e3:>12.1f} {t * 1e9 / (n * log2(n)):>20.1f}")


# --------------------------------------------------- heap x lista ingênua
def bench_heap_vs_naive(sizes: list[int]) -> None:
    print("\n[2] Fila de chamados: Heap O(log n) x lista com busca linear O(n)")
    print(f"{'chamados':>9} {'heap (ms)':>11} {'lista (ms)':>11} {'lista/heap':>11}")
    for n in sizes:
        rng = random.Random(SEED)
        values = [rng.randint(1, 4) for _ in range(n)]  # gravidades 1..4

        def with_heap() -> None:
            heap: MinHeap[int] = MinHeap()
            for i, v in enumerate(values):
                heap.push(v, i)
            while heap:
                heap.pop()

        def with_list() -> None:
            items = [(v, i) for i, v in enumerate(values)]
            while items:
                items.remove(min(items))  # varredura linear a cada remoção

        th, tl = best_of(with_heap), best_of(with_list)
        print(f"{n:>9,} {th * 1e3:>11.1f} {tl * 1e3:>11.1f} {tl / th:>10.1f}x")


# --------------------------------------------------------------- dijkstra
def bench_dijkstra(sizes: list[int]) -> None:
    print("\n[3] Dijkstra completo em grafo aleatório com E ~ 4V  (esperado: O((V+E) log V))")
    print(f"{'V':>9} {'E (dir.)':>10} {'tempo (ms)':>12} {'ns por ((V+E)·log2 V)':>23}")
    for v in sizes:
        g = random_graph(v)
        e = g.edge_count
        t = best_of(lambda: dijkstra(g, 0))
        print(f"{v:>9,} {e:>10,} {t * 1e3:>12.1f} {t * 1e9 / ((v + e) * log2(v)):>23.1f}")


# ----------------------------------------------------------------- espaço
def bench_memory(sizes: list[int]) -> None:
    print("\n[4] Memória de pico do Dijkstra (tracemalloc)  (esperado: O(V + E))")
    print(f"{'V':>9} {'pico (KiB)':>12} {'bytes por V':>13}")
    for v in sizes:
        g = random_graph(v)
        tracemalloc.start()
        dijkstra(g, 0)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        print(f"{v:>9,} {peak / 1024:>12.1f} {peak / v:>13.1f}")


# --------------------------------------------------- despacho (parada antecipada)
def bench_dispatch(city_size: int, incidents: int) -> None:
    print(f"\n[5] Despacho ponta a ponta: {incidents} chamados, mapa com {city_size:,} bairros, 40 viaturas")
    g = random_graph(city_size)
    rng = random.Random(SEED)
    bases = rng.sample(range(city_size), 40)
    places = [rng.randrange(city_size) for _ in range(incidents)]
    severities = [Severity(rng.randint(1, 4)) for _ in range(incidents)]

    def with_early_stop() -> None:
        d = Dispatcher(g, [Ambulance(f"V{i}", b) for i, b in enumerate(bases)])
        for place, sev in zip(places, severities):
            d.report_incident(place, sev)
            dispatch = d.dispatch_next()
            d.complete_mission(dispatch.ambulance_id)

    base_set = set(bases)

    def full_dijkstra_baseline() -> None:
        for place in places:
            result = dijkstra(g, place)  # sem parada antecipada
            min(result.distances[b] for b in base_set)

    t_early = best_of(with_early_stop, repeat=2)
    t_full = best_of(full_dijkstra_baseline, repeat=2)
    print(f"  com parada antecipada : {t_early * 1e3:>9.1f} ms  ({t_early / incidents * 1e3:.2f} ms/despacho)")
    print(f"  Dijkstra completo     : {t_full * 1e3:>9.1f} ms  ({t_full / incidents * 1e3:.2f} ms/despacho)")
    print(f"  ganho                 : {t_full / t_early:>9.1f}x")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="tamanhos menores (mais rápido)")
    quick = parser.parse_args().quick

    print("Benchmarks - SAMU Dispatch (melhor de 3 execuções; resultados dependem da máquina)")
    bench_heap([1_000, 2_000, 4_000, 8_000, 16_000] if quick else [5_000, 10_000, 20_000, 40_000, 80_000, 160_000])
    bench_heap_vs_naive([500, 1_000, 2_000, 4_000] if quick else [1_000, 2_000, 4_000, 8_000, 16_000])
    bench_dijkstra([500, 1_000, 2_000, 4_000] if quick else [2_000, 4_000, 8_000, 16_000, 32_000, 64_000])
    bench_memory([500, 1_000, 2_000, 4_000] if quick else [2_000, 4_000, 8_000, 16_000, 32_000, 64_000])
    bench_dispatch(2_000 if quick else 10_000, 100 if quick else 300)


if __name__ == "__main__":
    main()
