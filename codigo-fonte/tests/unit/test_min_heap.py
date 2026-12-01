import heapq
import random
import unittest

from samu.structures import MinHeap


class MinHeapTest(unittest.TestCase):
    def test_pops_in_priority_order(self):
        heap = MinHeap()
        for priority, item in [(5, "e"), (1, "a"), (3, "c"), (2, "b"), (4, "d")]:
            heap.push(priority, item)
        self.assertEqual([heap.pop()[1] for _ in range(5)], ["a", "b", "c", "d", "e"])

    def test_ties_are_fifo(self):
        heap = MinHeap()
        for name in ["primeiro", "segundo", "terceiro"]:
            heap.push(1, name)
        self.assertEqual([heap.pop()[1] for _ in range(3)], ["primeiro", "segundo", "terceiro"])

    def test_items_need_not_be_comparable(self):
        heap = MinHeap()
        heap.push(1, {"a": 1})
        heap.push(1, {"b": 2})
        self.assertEqual(len(heap), 2)
        heap.pop()
        heap.pop()
        self.assertTrue(heap.is_empty())

    def test_peek_does_not_remove(self):
        heap = MinHeap()
        heap.push(2, "x")
        heap.push(1, "y")
        self.assertEqual(heap.peek(), (1, "y"))
        self.assertEqual(len(heap), 2)

    def test_empty_heap_raises(self):
        heap = MinHeap()
        with self.assertRaises(IndexError):
            heap.pop()
        with self.assertRaises(IndexError):
            heap.peek()

    def test_matches_heapq_on_random_interleaved_operations(self):
        rng = random.Random(42)
        mine, reference = MinHeap(), []
        for step in range(5000):
            if reference and rng.random() < 0.4:
                self.assertEqual(mine.pop()[0], heapq.heappop(reference))
            else:
                value = rng.randint(0, 100)
                mine.push(value, step)
                heapq.heappush(reference, value)
            self.assertEqual(len(mine), len(reference))


if __name__ == "__main__":
    unittest.main()
