# Garbage Collector

A PyxCore 3.1 adiciona um heap gerenciado experimental com mark-and-sweep.

Funções disponíveis na stdlib:

```pyx
gc_alloc(value)
gc_get(id)
gc_set(id, value)
gc_add_root(id)
gc_remove_root(id)
gc_add_ref(source, target)
gc_collect()
gc_stats()
```

Exemplo:

```pyx
fn main() {
    let obj = gc_alloc({name: "PyxCore"})
    gc_add_root(obj)
    println(json_stringify(gc_stats()))
    gc_collect()
}
```

Observação: Python ainda gerencia a memória do processo host. O GC da PyxCore gerencia objetos da camada runtime/VM.
