# Registry remoto PyxCore

Servidor local/remoto HTTP com token.

## Iniciar servidor

```bash
pyx registry-serve --host 127.0.0.1 --port 8787 --token dev-token
```

## Login

```bash
pyx registry-login http://127.0.0.1:8787 dev-token
```

## Publicar

```bash
pyx publish-remote --name meu_pacote --version 1.0.0
```

## Instalar

```bash
pyx install-remote meu_pacote --version latest
```

## Segurança

- Bearer token;
- SHA256 do pacote;
- tarball `.tar.gz`;
- index JSON.
