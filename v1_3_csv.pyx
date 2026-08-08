fn main() {
    let rows = [
        {name: "Lipe", lang: "PyxCore"},
        {name: "Core", lang: "PYX"}
    ]

    csv_write("tmp/users.csv", rows)
    let loaded = csv_read("tmp/users.csv")
    println(json_stringify(loaded))
}
