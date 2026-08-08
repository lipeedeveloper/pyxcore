# GitHub Upload Friendly

Esta versão foi reduzida para facilitar upload pelo site do GitHub.

## O que foi removido

- testes gerados em massa;
- arquivos de validação `TEST_RESULT_*`;
- caches Python;
- `.pybc` gerado;
- `.pyxir.json` gerado;
- arquivos duplicados da IDLE, caso existissem.

## Por quê

O upload pelo site do GitHub pode falhar ou limitar muitos arquivos enviados de uma vez.  
Esta versão mantém o core do projeto, mas reduz bastante a quantidade de arquivos.

## Testes mantidos

Foram mantidos testes principais em `tests/`.

## Para projeto completo

Depois que o repositório estiver criado, você pode adicionar testes grandes usando Git no terminal:

```bash
git add .
git commit -m "add generated tests"
git push
```
