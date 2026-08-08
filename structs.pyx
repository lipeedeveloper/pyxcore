struct User {
    name: str
    age: int
}

fn main() {
    let user = User("Lipe", 18)
    println(user.name + " tem " + user.age + " anos")
}
