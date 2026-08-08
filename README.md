<div align="center">
  <img height="200" src="https://i.ibb.co/qMYNww1G/rounded-in-photoretrica-1.png" />
</div>

###

<h1 align="center">pyxcore.language</h1>

###

<div align="center">
  <p>
    <strong>Uma linguagem de programação experimental, organizada e em evolução, criada para estudar compiladores, runtime, VM, bytecode, stdlib e design de linguagens.</strong>
  </p>
</div>

###

<div align="center">

<img src="https://img.shields.io/badge/status-em%20desenvolvimento-111827?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/version-4.0.0-6366f1?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/language-pyxcore-22c55e?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/core-language%20only-f97316?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/tests-600%2B-0ea5e9?style=for-the-badge&labelColor=000000" />

</div>

---

<h2>
  <img src="https://api.iconify.design/material-symbols/info.svg?color=%236366f1" width="28" />
  Sobre a PyxCore
</h2>

**PyxCore** é uma linguagem de programação experimental em desenvolvimento, criada com foco em clareza, organização e aprendizado real sobre construção de linguagens.

O projeto possui uma base própria para transformar código `.pyx` em tokens, gerar AST, realizar análise semântica, validar tipos, executar programas no runtime, gerar IR, gerar bytecode `.pybc`, rodar testes, usar uma stdlib expandida e experimentar componentes mais avançados como VM, GC, registry e LLVM/JIT em subset numérico.

Esta build é **somente da linguagem**. Ela não inclui site, extensão VS Code ou IDLE.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/link.svg?color=%2306b6d4" width="28" />
  Repositório
</h2>

Repositório oficial:

~~~txt
https://github.com/lipeedeveloper/pyxcore
~~~

Clone o projeto:

~~~bash
git clone https://github.com/lipeedeveloper/pyxcore.git
cd pyxcore
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/person.svg?color=%23f97316" width="28" />
  Criador
</h2>

Projeto criado por:

~~~txt
Lipe Developer / Emanuel Felipe
~~~

Usuário do GitHub:

~~~txt
lipeedeveloper
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/checklist.svg?color=%2322c55e" width="28" />
  Estado atual do projeto
</h2>

A PyxCore possui uma base funcional e continua em evolução. Abaixo está o estado real desta versão.

### <img src="https://api.iconify.design/material-symbols/check-circle.svg?color=%2322c55e" width="22" /> Implementado

- Lexer funcional;
- Parser funcional;
- AST estruturada;
- Diagnósticos com códigos de erro;
- Análise semântica;
- Type checker em evolução;
- Runtime interpretado;
- VM de AST;
- Bytecode inicial;
- Arquivo binário `.pybc` v2;
- Debug info para `.pybc`;
- Cache de bytecode;
- Stack trace para execução `.pybc`;
- Garbage collector experimental;
- IR JSON;
- Otimizador com constant folding e dead code elimination;
- CLI `pyx`;
- Test runner;
- Formatter;
- REPL;
- Package tooling local;
- Registry remoto experimental com token;
- Publish/download remoto;
- Verificação SHA256 de pacotes;
- Standard library expandida;
- SQL integrado;
- Benchmarks comparativos;
- Mais de 600 testes `.pyx`;
- Documentação técnica em `docs/`;
- Exemplos em `examples/`.

### <img src="https://api.iconify.design/material-symbols/science.svg?color=%2306b6d4" width="22" /> Experimental

- LLVM/JIT para subset numérico;
- Garbage collector experimental em camada runtime;
- Registry remoto experimental;
- VM `.pybc` usando payload com IR/source validado;
- Type checker avançando para generics, option e union;
- Otimizações iniciais de AST/IR.

### <img src="https://api.iconify.design/material-symbols/pending-actions.svg?color=%23facc15" width="22" /> Roadmap honesto

- LLVM para a linguagem inteira;
- VM `.pybc` totalmente nativa, sem depender de source embutido;
- Generics completos com constraints;
- Traits/interfaces;
- Null safety mais forte;
- Inferência avançada;
- Registry remoto público com autenticação robusta;
- Debugger;
- Stdlib ainda maior;
- Testes e benchmarks ainda mais completos.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/target.svg?color=%23ef4444" width="28" />
  Propósito da linguagem
</h2>

A PyxCore foi criada para ser uma linguagem simples de escrever, fácil de entender e preparada para crescer de forma organizada.

O objetivo principal é construir uma base real de linguagem, sem misturar recursos falsos no README e sem vender como finalizado aquilo que ainda está em evolução.

A PyxCore busca resolver três pontos:

### <img src="https://api.iconify.design/material-symbols/check-circle.svg?color=%2322c55e" width="22" /> Código claro

Sintaxe objetiva para funções, variáveis, estruturas, condições, loops, match e chamadas de função.

### <img src="https://api.iconify.design/material-symbols/account-tree.svg?color=%2306b6d4" width="22" /> Arquitetura organizada

Separação clara entre compilador, lexer, parser, AST, semântica, type checker, runtime, VM, stdlib, registry, testes e ferramentas.

### <img src="https://api.iconify.design/material-symbols/bolt.svg?color=%23facc15" width="22" /> Evolução técnica

A linguagem possui base para crescer com bytecode, `.pybc`, otimizações, LLVM, JIT, generics, gerenciamento de memória, package registry e ferramentas futuras.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/auto-awesome.svg?color=%23facc15" width="28" />
  Filosofia da PyxCore
</h2>

A filosofia da PyxCore é baseada em uma ideia simples:

> Uma linguagem deve ser simples o suficiente para começar, organizada o suficiente para crescer e poderosa o suficiente para evoluir sem perder clareza.

A linguagem valoriza:

- código limpo;
- sintaxe legível;
- arquitetura modular;
- mensagens de erro compreensíveis;
- testes reais;
- documentação técnica;
- evolução honesta;
- base preparada para estudos e projetos experimentais;
- separação entre core da linguagem e ferramentas externas.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/code-blocks.svg?color=%236366f1" width="28" />
  Exemplo de código
</h2>

Programa simples:

~~~pyx
fn main() {
    println("Bem-vindo ao PyxCore!")
    let nome = "Mundo"
    println("Olá, " + nome + "!")
}
~~~

Função com retorno:

~~~pyx
fn soma(a: int, b: int): int {
    return a + b
}

fn main() {
    let resultado: int = soma(10, 20)
    println("Resultado: " + resultado)
}
~~~

Struct e enum:

~~~pyx
enum Status {
    Online,
    Offline
}

struct User {
    name: str
    age: int
    status: Status
}

fn main() {
    let user: User = User("Lipe", 18, Status.Online)
    println(user.name)
}
~~~

Match:

~~~pyx
enum Status {
    Online,
    Offline
}

fn describe(status: Status): str {
    match status {
        case Status.Online {
            return "online"
        }
        case Status.Offline {
            return "offline"
        }
    }
}

fn main() {
    println(describe(Status.Online))
}
~~~

Try/catch:

~~~pyx
fn main() {
    try {
        println("executando")
    } catch err {
        println("erro: " + err)
    }
}
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/account-tree.svg?color=%2306b6d4" width="28" />
  Como a PyxCore funciona
</h2>

A PyxCore segue um pipeline modular:

~~~txt
Código .pyx
    ↓
Lexer
    ↓
Parser
    ↓
AST
    ↓
Análise Semântica
    ↓
Type Checker
    ↓
IR / Otimizador
    ↓
Runtime / VM / .pybc
    ↓
Stdlib / SQL / Registry
~~~

### <img src="https://api.iconify.design/material-symbols/filter-list.svg?color=%236366f1" width="22" /> Lexer

Transforma o texto do arquivo `.pyx` em tokens.

### <img src="https://api.iconify.design/material-symbols/schema.svg?color=%23f97316" width="22" /> Parser

Recebe tokens e monta a AST.

### <img src="https://api.iconify.design/material-symbols/account-tree.svg?color=%2306b6d4" width="22" /> AST

Representa o programa com nós para funções, variáveis, expressões, structs, enums, match, loops e chamadas.

### <img src="https://api.iconify.design/material-symbols/rule.svg?color=%2322c55e" width="22" /> Análise semântica

Valida nomes, escopos, funções, variáveis e uso correto dos símbolos.

### <img src="https://api.iconify.design/material-symbols/type-specimen.svg?color=%23a855f7" width="22" /> Type checker

Valida tipos primitivos, structs, enums, arrays, maps, option/union em evolução e compatibilidade de operadores.

### <img src="https://api.iconify.design/material-symbols/manufacturing.svg?color=%23f97316" width="22" /> IR e otimização

Gera IR JSON e aplica otimizações iniciais, como constant folding e dead code elimination.

### <img src="https://api.iconify.design/material-symbols/memory-alt.svg?color=%23ef4444" width="22" /> Runtime e VM

Executa programas por runtime interpretado, VM de AST e fluxo `.pybc`.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/folder.svg?color=%23facc15" width="28" />
  Estrutura do projeto
</h2>

~~~txt
pyxcore/
├── pyxcore/
│   ├── compiler/
│   │   ├── ast.py
│   │   ├── diagnostics.py
│   │   ├── error_codes.py
│   │   ├── errors.py
│   │   ├── ir_compiler.py
│   │   ├── lexer.py
│   │   ├── modules.py
│   │   ├── optimizer.py
│   │   ├── parser.py
│   │   ├── pipeline.py
│   │   ├── semantic.py
│   │   ├── token.py
│   │   └── type_checker.py
│   │
│   ├── runtime/
│   │   ├── ast_vm.py
│   │   ├── bytecode.py
│   │   ├── gc.py
│   │   ├── interpreter.py
│   │   ├── pybc.py
│   │   ├── pybc_vm.py
│   │   ├── vm.py
│   │   └── database/
│   │
│   ├── registry/
│   │   └── remote.py
│   │
│   ├── stdlib/
│   │   └── core.py
│   │
│   ├── tools/
│   │   ├── formatter.py
│   │   └── test_runner.py
│   │
│   ├── cli.py
│   └── package.py
│
├── benchmarks/
├── docs/
├── examples/
├── tests/
├── pyproject.toml
└── README.md
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/download.svg?color=%2322c55e" width="28" />
  Instalação
</h2>

Instalação em modo desenvolvimento:

~~~bash
pip install -e .
~~~

Verificar instalação:

~~~bash
pyx doctor
~~~

Mostrar versão:

~~~bash
pyx --version
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/terminal.svg?color=%23f97316" width="28" />
  CLI
</h2>

Diagnóstico:

~~~bash
pyx doctor
~~~

Executar arquivo `.pyx`:

~~~bash
pyx run examples/v4_stdlib_big.pyx
~~~

Verificar sintaxe, semântica e tipos:

~~~bash
pyx check examples/v4_stdlib_big.pyx
~~~

Mostrar tokens:

~~~bash
pyx tokens examples/v4_stdlib_big.pyx
~~~

Mostrar AST:

~~~bash
pyx ast examples/v4_stdlib_big.pyx
~~~

Gerar IR:

~~~bash
pyx ir examples/v4_stdlib_big.pyx
~~~

Otimizar:

~~~bash
pyx optimize examples/v4_optimizer.pyx
~~~

Gerar `.pybc`:

~~~bash
pyx pybc-build examples/v4_stdlib_big.pyx
~~~

Ver informações do `.pybc`:

~~~bash
pyx pybc-info examples/v4_stdlib_big.pybc
~~~

Executar `.pybc`:

~~~bash
pyx pybc-run examples/v4_stdlib_big.pybc
~~~

Rodar testes:

~~~bash
pyx test
~~~

Rodar benchmark comparativo:

~~~bash
pyx bench-compare benchmarks/v4_benchmark.pyx --rounds 3
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/library-books.svg?color=%236366f1" width="28" />
  Recursos da linguagem
</h2>

A sintaxe atual suporta:

~~~txt
fn
let
const
return
if / else
while
for / in
break / continue
try / catch
struct
enum
match / case / default
assert
true / false / null
strings
números
arrays
maps
comentários //
operações + - * / %
comparações == != > >= < <=
lógica && || !
funções
chamadas de função
imports
SQL integrado
println / print
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/deployed-code.svg?color=%23a855f7" width="28" />
  Tipos
</h2>

A PyxCore possui type checker em evolução com suporte para:

~~~txt
int
float
str
bool
null
array<T>
map<K,V>
option<T>
union<A,B>
structs
enums
~~~

Exemplo:

~~~pyx
let nums: array<int> = [1, 2, 3]
let user: map<str,str> = {
    name: "PyxCore",
    type: "language"
}
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/storage.svg?color=%2306b6d4" width="28" />
  Standard Library
</h2>

A stdlib atual inclui recursos para:

- strings;
- arrays e maps;
- JSON;
- CSV;
- config simples;
- YAML/TOML simples;
- arquivos;
- paths;
- regex;
- SHA256;
- SQL;
- HTTP client;
- HTTP server estático;
- sockets;
- threads/tasks;
- gzip compression;
- serialization;
- logging;
- testing;
- sistema;
- matemática.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/inventory-2.svg?color=%23f97316" width="28" />
  Package registry
</h2>

A PyxCore possui registry remoto experimental com HTTP server, token, publish, download e verificação SHA256.

Iniciar registry:

~~~bash
pyx registry-serve --token dev-token
~~~

Salvar login:

~~~bash
pyx registry-login http://127.0.0.1:8787 dev-token
~~~

Publicar pacote:

~~~bash
pyx publish-remote --name meu_pacote --version 1.0.0
~~~

Instalar pacote:

~~~bash
pyx install-remote meu_pacote
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/speed.svg?color=%23facc15" width="28" />
  LLVM e JIT
</h2>

A PyxCore possui backend LLVM/JIT real para um **subset numérico** da linguagem.

Esse recurso existe para estudo e evolução do backend, mas ainda não compila 100% da linguagem.

Status honesto:

~~~txt
LLVM/JIT subset numérico: implementado
LLVM para toda a linguagem: roadmap
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/memory-alt.svg?color=%23ef4444" width="28" />
  Garbage Collector
</h2>

A PyxCore inclui um garbage collector experimental em camada runtime, com mark-and-sweep para objetos gerenciados pela própria camada PyxCore.

Funções disponíveis:

~~~txt
gc_alloc
gc_get
gc_set
gc_add_root
gc_remove_root
gc_add_ref
gc_collect
gc_stats
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/science.svg?color=%2322c55e" width="28" />
  Testes
</h2>

Rodar todos os testes:

~~~bash
pyx test
~~~

A versão atual possui mais de 600 testes `.pyx`.

Também existem testes para:

- lexer;
- parser;
- erros;
- type checker;
- runtime;
- VM;
- `.pybc`;
- registry;
- stdlib;
- imports;
- structs;
- enums;
- match;
- benchmarks.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/construction.svg?color=%23f97316" width="28" />
  Roadmap
</h2>

### <img src="https://api.iconify.design/material-symbols/check-circle.svg?color=%2322c55e" width="22" /> Base atual

- [x] Estrutura de package Python;
- [x] CLI `pyx`;
- [x] Lexer;
- [x] Parser;
- [x] AST;
- [x] Análise semântica;
- [x] Type checker;
- [x] Runtime interpretado;
- [x] VM de AST;
- [x] Bytecode inicial;
- [x] `.pybc` v2;
- [x] Otimizador inicial;
- [x] Garbage collector experimental;
- [x] Package registry remoto experimental;
- [x] Standard library expandida;
- [x] SQL integrado;
- [x] Test runner;
- [x] Formatter;
- [x] Exemplos `.pyx`;
- [x] Documentação técnica.

### <img src="https://api.iconify.design/material-symbols/pending-actions.svg?color=%23facc15" width="22" /> Próximos passos

- [ ] LLVM para a linguagem inteira;
- [ ] VM `.pybc` totalmente nativa;
- [ ] Generics completos com constraints;
- [ ] Traits/interfaces;
- [ ] Null safety mais forte;
- [ ] Debugger;
- [ ] Registry remoto público;
- [ ] Assinatura de pacotes mais robusta;
- [ ] Stdlib ainda maior;
- [ ] Benchmarks maiores;
- [ ] 1000+ testes.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/warning.svg?color=%23facc15" width="28" />
  O que esta versão não possui
</h2>

Esta build **não inclui**:

- site;
- extensão VS Code;
- IDLE;
- LSP dentro deste pacote core;
- LLVM completo para 100% da linguagem;
- VM `.pybc` totalmente nativa sem source embutido;
- debugger completo.

Esses recursos podem existir futuramente, mas não são marcados como finalizados nesta versão.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/groups.svg?color=%2306b6d4" width="28" />
  Contribuição
</h2>

Contribuições são bem-vindas.

Você pode ajudar com:

- correção de bugs;
- exemplos `.pyx`;
- testes;
- documentação;
- melhorias no lexer;
- melhorias no parser;
- melhorias no type checker;
- melhorias no runtime;
- melhorias na VM;
- melhorias no `.pybc`;
- melhorias na stdlib;
- melhorias no registry;
- melhorias na CLI.

Fluxo básico:

~~~bash
git checkout -b minha-feature
git add .
git commit -m "feat: adiciona nova funcionalidade"
git push origin minha-feature
~~~

Depois, abra um Pull Request no repositório:

~~~txt
https://github.com/lipeedeveloper/pyxcore
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/bug-report.svg?color=%23ef4444" width="28" />
  Reportar problemas
</h2>

Caso encontre algum erro, abra uma issue:

~~~txt
https://github.com/lipeedeveloper/pyxcore/issues
~~~

Inclua:

- descrição do problema;
- código que causou o erro;
- mensagem de erro recebida;
- comportamento esperado;
- sistema operacional;
- versão do Python;
- versão da PyxCore;
- passos para reproduzir.

---

<h2>
  <img src="https://api.iconify.design/material-symbols/security.svg?color=%2322c55e" width="28" />
  Licença
</h2>

Este projeto pode ser distribuído sob a licença MIT.

~~~txt
MIT License

Copyright (c) 2026 Lipe Developer / Emanuel Felipe
~~~

---

<h2>
  <img src="https://api.iconify.design/material-symbols/favorite.svg?color=%23ef4444" width="28" />
  Apoie o projeto
</h2>

Se você gostou da PyxCore, considere deixar uma estrela no repositório:

~~~txt
https://github.com/lipeedeveloper/pyxcore
~~~

---

<div align="center">

<h2>
  <img src="https://api.iconify.design/material-symbols/code.svg?color=%236366f1" width="28" />
  pyxcore.language
</h2>

<p>
  <strong>Uma linguagem simples na entrada, organizada na base e honesta na evolução.</strong>
</p>

<br/>

<img src="https://img.shields.io/badge/made%20with-code-6366f1?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/built%20with-caf%C3%A9%20e%20persist%C3%AAncia-f97316?style=for-the-badge&labelColor=000000" />
<img src="https://img.shields.io/badge/project-pyxcore-22c55e?style=for-the-badge&labelColor=000000" />

</div>
