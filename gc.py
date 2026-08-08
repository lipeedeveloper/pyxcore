from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

@dataclass
class GCObject:
    object_id: int
    value: Any
    marked: bool = False
    refs: set[int] = field(default_factory=set)

class GarbageCollector:
    """
    Mark-and-sweep heap used by PyxCore runtime experiments.

    Python still owns the host process memory, but this heap gives PyxCore
    a real managed-object layer for VM/runtime objects, stats and collection.
    """

    def __init__(self):
        self.heap: dict[int, GCObject] = {}
        self.roots: set[int] = set()
        self.next_id = 1
        self.collections = 0
        self.freed_total = 0

    def alloc(self, value: Any, root: bool = False) -> int:
        oid = self.next_id
        self.next_id += 1
        self.heap[oid] = GCObject(oid, value)
        if root:
            self.roots.add(oid)
        return oid

    def get(self, oid: int) -> Any:
        return self.heap[oid].value

    def set(self, oid: int, value: Any) -> None:
        self.heap[oid].value = value

    def add_root(self, oid: int) -> None:
        if oid in self.heap:
            self.roots.add(oid)

    def remove_root(self, oid: int) -> None:
        self.roots.discard(oid)

    def add_ref(self, source: int, target: int) -> None:
        if source in self.heap and target in self.heap:
            self.heap[source].refs.add(target)

    def remove_ref(self, source: int, target: int) -> None:
        if source in self.heap:
            self.heap[source].refs.discard(target)

    def mark(self, oid: int) -> None:
        obj = self.heap.get(oid)
        if obj is None or obj.marked:
            return
        obj.marked = True
        for ref in list(obj.refs):
            self.mark(ref)

    def collect(self) -> int:
        self.collections += 1

        for obj in self.heap.values():
            obj.marked = False

        for root in list(self.roots):
            self.mark(root)

        dead = [oid for oid, obj in self.heap.items() if not obj.marked]
        for oid in dead:
            self.heap.pop(oid, None)
            self.roots.discard(oid)

        self.freed_total += len(dead)
        return len(dead)

    def stats(self) -> dict[str, int]:
        return {
            "objects": len(self.heap),
            "roots": len(self.roots),
            "collections": self.collections,
            "freed_total": self.freed_total,
            "next_id": self.next_id,
        }

GLOBAL_GC = GarbageCollector()

def gc_alloc(value: Any, root: bool = False) -> int:
    return GLOBAL_GC.alloc(value, root=root)

def gc_get(oid: int) -> Any:
    return GLOBAL_GC.get(int(oid))

def gc_set(oid: int, value: Any) -> bool:
    GLOBAL_GC.set(int(oid), value)
    return True

def gc_add_root(oid: int) -> bool:
    GLOBAL_GC.add_root(int(oid))
    return True

def gc_remove_root(oid: int) -> bool:
    GLOBAL_GC.remove_root(int(oid))
    return True

def gc_add_ref(source: int, target: int) -> bool:
    GLOBAL_GC.add_ref(int(source), int(target))
    return True

def gc_collect() -> int:
    return GLOBAL_GC.collect()

def gc_stats() -> dict[str, int]:
    return GLOBAL_GC.stats()
