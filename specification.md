# PyxCore Language Specification 3.1

Esta especificação descreve o comportamento esperado da linguagem PyxCore.

## Fonte

Arquivos PyxCore usam extensão `.pyx` e UTF-8.

## Comentários

```pyx
// comentário de linha
/* comentário de bloco */
```

## Declarações

```pyx
fn main() {}
let value: int = 10
const name: str = "PyxCore"
```

## Tipos

Tipos primitivos:

- `int`
- `float`
- `str`
- `bool`
- `null`

Tipos compostos:

- `array<T>`
- `map<K,V>`
- `option<T>`
- `union<A,B>`
- structs
- enums

## Structs

```pyx
struct User {
    name: str
    age: int
}
```

## Enums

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

## Erros

Erros devem conter:

- código;
- mensagem;
- arquivo;
- linha;
- coluna;
- dica quando possível.

## Execução

A implementação atual possui:

- runtime interpretado;
- AST VM;
- bytecode inicial;
- contêiner `.pybc`;
- LLVM/JIT para subset numérico.
