fn main() {
    let nums: array<int> = [1, 2, 3]
    let first_num: int = nums[0]

    let user: map<str,str> = {
        name: "Lipe",
        lang: "PyxCore"
    }

    assert first_num == 1, "primeiro número deveria ser 1"
    println(get(user, "name") + " usa " + get(user, "lang"))
}
