from argparse import ArgumentParser
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import cast

from src.const import DB_PATH
from src.reminder_store import Ban, ReminderStore


@dataclass(frozen=True)
class AdminArgs:
    command: str
    user: str
    reason: str | None


def format_ban(ban: Ban) -> str:
    banned_at = datetime.fromtimestamp(ban.banned_at, tz=UTC).isoformat()
    reason = ban.reason or "(none)"
    return f"banned at {banned_at}, reason: {reason}"


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(description="Admin tools for the reminder bot")
    sub = parser.add_subparsers(dest="command", required=True)

    user_parent = ArgumentParser(add_help=False)
    _ = user_parent.add_argument("user")

    ban = sub.add_parser("ban", parents=[user_parent])
    _ = ban.add_argument("--reason")

    _ = sub.add_parser("unban", parents=[user_parent])
    _ = sub.add_parser("status", parents=[user_parent])

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    a = AdminArgs(
        command=cast(str, args.command),
        user=cast(str, args.user),
        reason=cast(str | None, getattr(args, "reason", None)),
    )
    with ReminderStore(DB_PATH) as store:
        if a.command == "ban":
            existing = store.ban(a.user, a.reason)
            if existing is None:
                print("banned sucessfully")
                return 0
            else:
                print(f"already {format_ban(existing)}")
                return 1

        elif a.command == "unban":
            removed = store.unban(a.user)
            if removed is not None:
                print(f"unbanned sucessfully (was {format_ban(removed)})")
                return 0
            else:
                print("user was not banned")
                return 1

        elif a.command == "status":
            ban = store.is_banned(a.user)
            if ban is None:
                print("user is not banned")
                return 0
            else:
                print(f"user is {format_ban(ban)}")
                return 0
    return 0


if __name__ == "__main__":
    _ = main()
