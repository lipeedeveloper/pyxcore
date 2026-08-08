# Roadmap da linguagem

## Prioridade 1: bytecode VM completa

Hoje existe:

- bytecode inicial;
- VM inicial;
- AST VM para executar o core completo.

Falta:

- compilar funções para bytecode;
- compilar if/else;
- compilar while/for;
- compilar arrays/maps;
- compilar structs/enums/match;
- executar `.pybc`.

## Prioridade 2: type checker mais forte

Falta:

- null safety;
- union types;
- tipos de funções;
- inferência melhor;
- array<Struct>;
- map<str, Struct>;
- mensagens com linha/coluna perfeitas.

## Prioridade 3: package manager real

Hoje é local.

Falta:

- registry remoto;
- download de pacotes;
- versões reais;
- resolução de dependências;
- cache global robusto.

## Prioridade 4: backend nativo

Futuro:

- LLVM real;
- binários;
- otimizações;
- JIT real.
