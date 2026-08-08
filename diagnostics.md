# Diagnósticos

A PyxCore 1.3 adiciona formatação melhor para erros.

Exemplo esperado:

```txt
erro: tipo inválido em idade: esperado int, veio str
arquivo: main.pyx:2:9

let idade: int = "texto"
        ^
dica: confira a anotação de tipo e o valor usado.
```

Ainda é inicial, mas já centraliza a formatação em `pyxcore/compiler/diagnostics.py`.
