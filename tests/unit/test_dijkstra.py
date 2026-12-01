import random
import unittest
from math import inf

from samu.algorithms import dijkstra
from samu.structures import Graph


def floyd_warshall(n, edges):
    """Referência independente (força bruta O(n^3)) para validar o Dijkstra."""
    d = [[inf] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for a, b, w in edges:
        d[a][b] = min(d[a][b], w)
        d[b][a] = min(d[b][a], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


class DijkstraTest(unittest.TestCase):
    def setUp(self):
        g = Graph()
        for a, b, w in [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 5), ("C", "D", 8)]:
            g.add_edge(a, b, w)
        g.add_node("ILHA")  # nó isolado
        self.graph = g

    def test_shortest_distances_and_path(self):
        result = dijkstra(self.graph, "A")
        self.assertEqual(result.distances["B"], 3)   # A->C->B
        self.assertEqual(result.distances["D"], 8)   # A->C->B->D
        self.assertEqual(result.path_to("D"), ["A", "C", "B", "D"])

    def test_unreachable_node(self):
        result = dijkstra(self.graph, "A")
        self.assertIsNone(result.path_to("ILHA"))

    def test_source_path_is_itself(self):
        self.assertEqual(dijkstra(self.graph, "A").path_to("A"), ["A"])

    def test_unknown_source(self):
        with self.assertRaises(KeyError):
            dijkstra(self.graph, "Z")

    def test_early_stop_returns_nearest_matching_node(self):
        result = dijkstra(self.graph, "A", stop_when=lambda n: n in {"B", "D"})
        self.assertEqual(result.reached, "B")
        self.assertEqual(result.distances["B"], 3)
        self.assertEqual(result.path_to("B"), ["A", "C", "B"])

    def test_early_stop_without_match(self):
        result = dijkstra(self.graph, "A", stop_when=lambda n: n == "ILHA")
        self.assertIsNone(result.reached)

    def test_matches_floyd_warshall_on_random_graphs(self):
        rng = random.Random(7)
        for _ in range(30):
            n = rng.randint(2, 18)
            edges = [(rng.randrange(n), rng.randrange(n), rng.randint(0, 20))
                     for _ in range(rng.randint(1, 3 * n))]
            g = Graph()
            for i in range(n):
                g.add_node(i)
            for a, b, w in edges:
                g.add_edge(a, b, w)
            expected = floyd_warshall(n, edges)
            for source in range(n):
                result = dijkstra(g, source)
                for target in range(n):
                    self.assertEqual(result.distances.get(target, inf), expected[source][target])


if __name__ == "__main__":
    unittest.main()
