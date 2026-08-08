# PyxCore Binary Bytecode

A PyxCore 3.1 adiciona um contêiner binário `.pybc`.

Comandos:

```bash
pyx pybc-build examples/v2_full_core.pyx
pyx pybc-info examples/v2_full_core.pybc
pyx pybc-run examples/v2_full_core.pybc
```

Formato:

- magic header `PYXBC`;
- versão;
- tamanho comprimido;
- payload JSON comprimido com zlib.

O payload atual carrega IR e source embutido para execução via AST VM.
