# Como enviar para o GitHub pelo site

1. Extraia este ZIP.
2. Entre no repositório no GitHub.
3. Clique em `Add file`.
4. Clique em `Upload files`.
5. Arraste os arquivos e pastas extraídos.
6. Escreva uma mensagem de commit.
7. Clique em `Commit changes`.

Se ainda aparecer limite, envie em partes:

1. primeiro `pyxcore/`;
2. depois `docs/`;
3. depois `examples/`;
4. depois `tests/`;
5. depois os arquivos da raiz.

Melhor opção se conseguir usar terminal:

```bash
git init
git remote add origin https://github.com/lipeedeveloper/pyxcore.git
git add .
git commit -m "initial PyxCore language"
git branch -M main
git push -u origin main
```
