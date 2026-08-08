from __future__ import annotations

from pyxcore.compiler.ast import *
from pyxcore.compiler.pipeline import parse_and_analyze
from pyxcore.runtime.interpreter import Interpreter
from pyxcore.compiler.errors import PyxRuntimeError

class ASTVirtualMachine:
    """
    A PyxCore VM de alto nível executa a AST validada com isolamento próprio.

    Ela existe para oferecer uma rota VM funcional para todos os recursos do core
    enquanto o bytecode de baixo nível continua evoluindo.
    """

    def __init__(self, filename="<memory>"):
        self.filename = filename

    def run_program(self, program):
        return Interpreter(self.filename).run(program)

    def run_source(self, source: str):
        program = parse_and_analyze(source, self.filename)
        return self.run_program(program)
