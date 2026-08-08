fn main() {
    fs_write("tmp/hello.txt", "Arquivo criado pela PyxCore")
    println(fs_read("tmp/hello.txt"))
}
