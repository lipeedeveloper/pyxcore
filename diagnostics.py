from __future__ import annotations

from dataclasses import dataclass
import re
from pyxcore.compiler.error_codes import classify_error

@dataclass
class Diagnostic:
    filename: str
    line: int
    col: int
    message: str
    kind: str = "erro"
    hint: str | None = None
    source: str | None = None

    def format(self) -> str:
        out = [
            f"{self.kind}[{classify_error(self.message)}]: {self.message}",
            f"arquivo: {self.filename}:{self.line}:{self.col}",
        ]

        if self.source:
            lines = self.source.splitlines()
            if 1 <= self.line <= len(lines):
                code = lines[self.line - 1]
                out.append("")
                out.append(code)
                out.append(" " * max(0, self.col - 1) + "^")

        if self.hint:
            out.append("")
            out.append(f"dica: {self.hint}")

        return "\n".join(out)

def infer_hint(msg: str) -> str | None:
    low = msg.lower()

    if "nome não definido" in low or "função não definida" in low:
        return "verifique se o nome foi declarado, importado ou escrito corretamente."

    if "tipo inválido" in low or "esperado" in low or "incompatível" in low:
        return "confira a anotação de tipo, o valor usado e a assinatura da função."

    if "módulo não encontrado" in low or "import não encontrado" in low:
        return "confira o caminho do import ou mova o arquivo para a raiz, src/ ou lib/."

    if "campo não existe" in low:
        return "confira os campos declarados na struct."

    if "variante não existe" in low:
        return "confira as variantes declaradas no enum."

    if "break" in low or "continue" in low:
        return "use break/continue apenas dentro de while ou for."

    return None

def format_exception(exc: Exception, filename="<memory>", source: str | None = None) -> str:
    text = str(exc)

    patterns = [
        r"^(?P<file>.*?):(?P<line>\d+):(?P<col>\d+): (?P<msg>.*)$",
        r"^(?P<line>\d+):(?P<col>\d+): (?P<msg>.*)$",
    ]

    for pattern in patterns:
        m = re.match(pattern, text)
        if m:
            line = int(m.group("line"))
            col = int(m.group("col"))
            file = m.groupdict().get("file") or filename
            msg = m.group("msg")
            return Diagnostic(file, line, col, msg, source=source, hint=infer_hint(msg)).format()

    return f"erro: {text}" + (f"\n\ndica: {infer_hint(text)}" if infer_hint(text) else "")
