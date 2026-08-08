# Changelog

Todas as mudanças importantes da PyxCore serão documentadas aqui.

## Não lançado - Etapa 1 do plano de evolução (higiene + correções)

### Corrigido

- `cli.py`: removidas 3 duplicações de função (`cmd_pkg_list`, `cmd_pkg_remove`, `cmd_registry_serve`) — a primeira cópia de cada uma era código morto inalcançável, sobrescrita silenciosamente pela segunda.
- `scripts/check_all.py`: corrigidos nomes de exemplo obsoletos (`v1_structs.pyx`/`v1_errors.pyx` → `structs.pyx`/`errors.pyx`), o script de validação estava quebrado.
- `tests/modules_import.pyx`: recriado o exemplo `examples/v1_3_modules/math_extra.pyx` que o teste referenciava e não existia no repositório (suíte agora fecha 9/9).
- `compiler/optimizer.py`: divisão/módulo por zero em expressão constante agora gera um erro de compilação claro (`PyxSemanticError`) em vez de ser silenciosamente ignorado.
- `compiler/llvm_backend.py`: funções com tipo de retorno/parâmetro não suportado pelo backend LLVM agora falham com diagnóstico explícito, em vez de serem tratadas silenciosamente como `int`.
- Removidas menções a "IA"/"Groq"/`pyx ask` do `README.md` (recursos que nunca existiram no código desta build).

### Não removido

- Nenhuma funcionalidade existente foi removida; todos os módulos (Lexer, Parser, AST, Semantic Analyzer, IR, Bytecode, VM, Runtime) permanecem intactos.

## 4.0.0 - Language Industrial

### Adicionado

- `.pybc` v2 com debug info, cache e stack trace.
- `pybc-build`, `pybc-info` e `pybc-run`.
- Otimizador com constant folding, dead code elimination e detecção de inline candidates.
- Registry remoto com HTTP server, login, token, publish e download.
- Verificação SHA256 para pacotes.
- Standard library expandida:
  - HTTP client;
  - HTTP server estático;
  - threads/tasks;
  - sockets;
  - gzip compression;
  - serialization;
  - logging avançado;
  - testing avançado.
- Checagem simples de match exaustivo para enums.
- Benchmarks comparativos.
- Mais de 500 testes `.pyx`.

### Mantido

- Build somente da linguagem.
- Sem site.
- Sem extensão VS Code.
- Sem IDLE.

### Observação

LLVM para a linguagem inteira ainda é roadmap técnico grande. A versão atual mantém LLVM/JIT real para subset numérico e infraestrutura para evolução.
