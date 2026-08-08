fn main() {
    let user = {
        name: "Lipe",
        age: 18,
        project: "PyxCore"
    }

    println(get(user, "name"))
    put(user, "status", "online")
    println(json_stringify(user))
}
