# Otimizador

Comando:

```bash
pyx optimize examples/v2_full_core.pyx
```

Otimizações atuais:

- constant folding;
- dead code elimination após return/break/continue;
- detecção de candidatos a inline;
- IR otimizado para `.pybc`.

Planejado:

- inlining real;
- loop optimization;
- escape analysis;
- register allocation para backend nativo.
