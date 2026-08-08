# PyxCore 4.0 Industrial Language Layer

Esta versão adiciona uma camada industrial sem incluir site, VS Code ou IDLE.

## Adicionado

- `.pybc` v2 com magic header, debug info, cache e stack trace;
- execução `.pybc` via PybcVirtualMachine;
- otimizador com constant folding, dead code elimination e inline candidates;
- registry remoto com HTTP server, login, token, publish e download;
- autenticação por Bearer token;
- assinatura/checksum SHA256 de pacotes;
- stdlib expandida com HTTP server/client, threads/tasks, sockets, compression, serialization, logging e testing;
- checagem simples de match exaustivo para enums;
- benchmarks comparativos;
- mais testes gerados.

## Honesto

LLVM para a linguagem inteira e VM bytecode totalmente nativa ainda são áreas enormes.  
Esta versão entrega infraestrutura real, mas o backend LLVM completo para todos os recursos continua evolutivo.
