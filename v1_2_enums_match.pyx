enum Status {
    Online,
    Offline,
    Away
}

fn describe(status: Status): str {
    match status {
        case Status.Online {
            return "online"
        }
        case Status.Offline {
            return "offline"
        }
        default {
            return "away"
        }
    }
}

fn main() {
    let status: Status = Status.Online
    println(describe(status))
}
