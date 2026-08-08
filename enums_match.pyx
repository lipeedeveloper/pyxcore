enum Color {
    Red,
    Blue
}

fn main() {
    let color: Color = Color.Red
    match color {
        case Color.Red {
            println("red")
        }
        default {
            println("other")
        }
    }
}
