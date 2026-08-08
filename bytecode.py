from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

@dataclass
class Instruction:
    op: str
    arg: Any = None

    def to_json(self):
        return {"op": self.op, "arg": self.arg}

    @staticmethod
    def from_json(data):
        return Instruction(data["op"], data.get("arg"))

@dataclass
class BytecodeProgram:
    version: int = 3
    instructions: list[Instruction] = field(default_factory=list)
    source: str = "<memory>"

    def emit(self, op: str, arg: Any = None):
        self.instructions.append(Instruction(op, arg))

    def extend(self, instructions):
        self.instructions.extend(instructions)

    def to_json(self):
        return {
            "format": "pyx-bytecode",
            "version": self.version,
            "source": self.source,
            "instructions": [i.to_json() for i in self.instructions],
        }

    @staticmethod
    def from_json(data):
        return BytecodeProgram(
            version=data.get("version", 3),
            source=data.get("source", "<memory>"),
            instructions=[Instruction.from_json(i) for i in data.get("instructions", [])],
        )
