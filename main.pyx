import "src/users.pyx"
import "src/reports.pyx"

fn main() {
    sql("CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT, age INTEGER);")
    sql("INSERT INTO users(name, age) VALUES('Lipe', 18);")
    sql("INSERT INTO users(name, age) VALUES('PyxCore', 1);")

    let rows = sql("SELECT * FROM users;")
    save_report(rows)

    println("Usuários carregados: " + len(rows))
    println(json_stringify(rows))
}
