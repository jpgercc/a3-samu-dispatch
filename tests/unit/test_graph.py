import unittest

from samu.structures import Graph


class GraphTest(unittest.TestCase):
    def test_undirected_edge_is_symmetric(self):
        g = Graph()
        g.add_edge("A", "B", 3)
        self.assertEqual(dict(g.neighbors("A")), {"B": 3})
        self.assertEqual(dict(g.neighbors("B")), {"A": 3})
        self.assertEqual(len(g), 2)
        self.assertEqual(g.edge_count, 2)

    def test_directed_edge(self):
        g = Graph()
        g.add_edge("A", "B", 1, directed=True)
        self.assertEqual(dict(g.neighbors("B")), {})

    def test_negative_weight_rejected(self):
        with self.assertRaises(ValueError):
            Graph().add_edge("A", "B", -1)

    def test_parallel_edges_keep_minimum(self):
        g = Graph()
        g.add_edge("A", "B", 5)
        g.add_edge("A", "B", 2)
        g.add_edge("A", "B", 9)
        self.assertEqual(dict(g.neighbors("A")), {"B": 2})

    def test_unknown_node(self):
        g = Graph()
        self.assertNotIn("X", g)
        with self.assertRaises(KeyError):
            list(g.neighbors("X"))


if __name__ == "__main__":
    unittest.main()
