# Backend LLVM/nativo

A PyxCore 3.0 inclui backend LLVM real via llvmlite para um subset numérico.

## Suporta

- funções com `int`;
- parâmetros `int`;
- retorno `int`;
- `let`;
- `return`;
- chamadas de função;
- operadores aritméticos.

## Comandos

```bash
pyx llvm examples/llvm_math.pyx
pyx jit examples/llvm_math.pyx
pyx native examples/llvm_math.pyx
```

`pyx native --link` tenta usar `cc/gcc/clang` para gerar executável.
