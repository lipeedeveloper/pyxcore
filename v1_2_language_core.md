# PyxCore 4.0.0 Language Core

Esta versão foca somente no core da linguagem.

## Adicionado

- `enum`;
- `match / case / default`;
- `assert`;
- tipos genéricos simples: `array<int>`, `map<str,str>`;
- inferência melhor para arrays e maps;
- type checker melhor para indexação;
- stdlib expandida;
- bytecode/VM com mais operações;
- package lockfile inicial;
- novos testes de linguagem.

## Enum

```pyx
enum Status {
    Online,
    Offline
}
```

## Match

```pyx
match status {
    case Status.Online {
        println("online")
    }
    default {
        println("offline")
    }
}
```

## Tipos genéricos

```pyx
let nums: array<int> = [1, 2, 3]
let user: map<str,str> = {
    name: "Lipe"
}
```

## Assert

```pyx
assert len(nums) == 3, "tamanho inválido"
```
