# Contribuindo com a PyxCore

Obrigado por querer contribuir.

## Ambiente

```bash
git clone https://github.com/lipeedeveloper/pyxcore.git
cd pyxcore
pip install -e .
pyx doctor
pyx test
```

## Padrões

- Mantenha o projeto focado na linguagem.
- Não adicione site, extensão VS Code ou IDLE neste pacote core.
- Novas features devem vir com exemplos e testes.
- Erros devem usar diagnósticos claros.
- Mudanças grandes devem atualizar `docs/`.

## Antes de enviar PR

Rode:

```bash
pyx doctor
pyx test
python -m compileall pyxcore
```

## Áreas boas para contribuir

- VM `.pybc`;
- type checker;
- generics;
- LLVM backend;
- stdlib;
- benchmarks;
- package registry;
- documentação técnica.
