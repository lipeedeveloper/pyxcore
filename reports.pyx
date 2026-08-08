fn save_report(rows) {
    fs_write("examples/full_app/report.json", json_stringify(rows))
    println("Relatório salvo em examples/full_app/report.json")
}
