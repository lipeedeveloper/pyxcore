# Package Registry

A PyxCore 3.0 inclui um registry local real baseado em diretório.

## Comandos

```bash
pyx registry-init ~/.pyxcore/registry
pyx publish --registry ~/.pyxcore/registry
pyx add pacote 1.0.0
pyx install --registry ~/.pyxcore/registry
pyx registry-serve ~/.pyxcore/registry --port 8765
```

O servidor HTTP expõe os arquivos do registry local. O install usa registry em filesystem.
