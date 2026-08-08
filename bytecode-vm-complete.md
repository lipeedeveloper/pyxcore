# Bytecode VM completa do core

A PyxCore 3.0 adiciona uma VM de bytecode para o core da linguagem.

## Suporta

- funções;
- structs;
- enums;
- arrays;
- maps;
- campo com ponto;
- indexação;
- if/else;
- while;
- for/in;
- try/catch;
- match/case/default;
- assert;
- imports;
- chamadas de stdlib;
- SQL via builtins.

## Comandos

```bash
pyx bytecode examples/v3_bytecode_full.pyx
pyx vm examples/v3_bytecode_full.pyx
```
