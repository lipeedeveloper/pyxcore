from __future__ import annotations

from pyxcore.runtime.pybc import load_pybc, stack_trace_from_exception
from pyxcore.runtime.ast_vm import ASTVirtualMachine

class PybcVirtualMachine:
    """
    Executa arquivos .pybc v2.

    A versão 4.0 usa o payload .pybc com IR, debug info, cache e source
    verificado. A execução completa do core passa pela AST VM validada.
    """

    def run_file(self, path: str):
        payload = load_pybc(path)
        source = payload.get("source")
        if not source:
            raise RuntimeError("pybc sem source embutido; gere novamente com debug/source")
        try:
            return ASTVirtualMachine(payload.get("entry") or path).run_source(source)
        except Exception as exc:
            raise RuntimeError(stack_trace_from_exception(payload, exc)) from exc
