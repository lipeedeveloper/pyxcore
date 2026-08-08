# Prioridade da PyxCore

Esta é a ordem de prioridade para a PyxCore virar uma linguagem mais forte e respeitada no GitHub.

## 1. Estabilidade e testes

Antes de adicionar grandes promessas, a prioridade é garantir que tudo funcione sempre.

Áreas prioritárias:

- lexer;
- parser;
- AST;
- análise semântica;
- type checker;
- structs;
- imports;
- try/catch;
- SQL;
- stdlib;
- CLI;
- IDLE.

## 2. Sistema de tipos

Melhorar:

- tipos de arrays;
- tipos de maps;
- tipos de structs;
- validação de retorno;
- validação de operadores;
- mensagens de erro.

## 3. Módulos

Melhorar:

- resolução por `pyxcore.toml`;
- import por package;
- cache de módulos;
- detecção de import circular;
- mensagens de erro melhores.

## 4. Package manager

Evoluir:

```bash
pyx init
pyx add
pyx install
pyx publish
```

Para ter lockfile, cache e registry real no futuro.

## 5. VM e bytecode

Transformar o bytecode inicial em uma VM real:

- instruções completas;
- execução de `.pybc`;
- benchmarks;
- otimizações simples.
