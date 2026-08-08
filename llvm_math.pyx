fn add(a: int, b: int): int {
    return a + b
}

fn mul(a: int, b: int): int {
    return a * b
}

fn main(): int {
    return mul(add(20, 1), 2)
}
