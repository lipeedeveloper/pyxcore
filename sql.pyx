fn main() {
    sql("CREATE TABLE items(id INTEGER PRIMARY KEY, name TEXT);")
    sql("INSERT INTO items(name) VALUES('A');")
    let rows = sql("SELECT * FROM items;")
    println(json_stringify(rows))
}
