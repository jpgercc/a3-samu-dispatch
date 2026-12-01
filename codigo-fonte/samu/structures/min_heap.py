"""Heap binário mínimo implementado sobre um array (lista Python).

Representação implícita da árvore binária completa:
    pai(i)  = (i - 1) // 2
    filhos  = 2i + 1  e  2i + 2

Cada entrada guarda ``(prioridade, ordem_de_chegada, item)``. A ordem de chegada
funciona como critério de desempate (FIFO) e garante que os itens nunca precisem
ser comparados entre si.
"""

from __future__ import annotations

from typing import Any, Generic, TypeVar

T = TypeVar("T")


class MinHeap(Generic[T]):
    """Fila de prioridade: sempre remove o item de MENOR prioridade primeiro."""

    def __init__(self) -> None:
        self._data: list[tuple[Any, int, T]] = []
        self._counter = 0  # contador crescente usado como desempate

    # ------------------------------------------------------------------ API
    def __len__(self) -> int:
        return len(self._data)

    def is_empty(self) -> bool:
        return not self._data

    def push(self, priority: Any, item: T) -> None:
        """Insere um item. Complexidade: O(log n)."""
        self._data.append((priority, self._counter, item))
        self._counter += 1
        self._sift_up(len(self._data) - 1)

    def peek(self) -> tuple[Any, T]:
        """Consulta o item de menor prioridade sem removê-lo. O(1)."""
        if not self._data:
            raise IndexError("peek em heap vazio")
        priority, _, item = self._data[0]
        return priority, item

    def pop(self) -> tuple[Any, T]:
        """Remove e devolve o item de menor prioridade. O(log n)."""
        if not self._data:
            raise IndexError("pop em heap vazio")
        top = self._data[0]
        last = self._data.pop()
        if self._data:
            self._data[0] = last
            self._sift_down(0)
        return top[0], top[2]

    # ------------------------------------------------------------ internos
    def _sift_up(self, index: int) -> None:
        """Sobe a entrada enquanto ela for menor que o pai."""
        data = self._data
        entry = data[index]
        key = entry[:2]
        while index > 0:
            parent = (index - 1) // 2
            if data[parent][:2] <= key:
                break
            data[index] = data[parent]
            index = parent
        data[index] = entry

    def _sift_down(self, index: int) -> None:
        """Desce a entrada enquanto ela for maior que algum filho."""
        data = self._data
        size = len(data)
        entry = data[index]
        key = entry[:2]
        while True:
            child = 2 * index + 1
            if child >= size:
                break
            right = child + 1
            if right < size and data[right][:2] < data[child][:2]:
                child = right
            if key <= data[child][:2]:
                break
            data[index] = data[child]
            index = child
        data[index] = entry
