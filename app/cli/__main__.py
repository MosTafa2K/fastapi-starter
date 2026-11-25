"""Entry point for ``python -m app.cli``."""

import argparse
import asyncio
import getpass
import sys

from pydantic import ValidationError


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.cli")
    commands = parser.add_subparsers(dest="command", required=True)

    create = commands.add_parser("create-superuser", help="Create an administrator user")
    create.add_argument("--email", help="Superuser email address")
    create.add_argument("--full-name", help="Superuser display name")
    create.add_argument("--password", help="Superuser password (prompted when omitted)")
    return parser


def _prompt(value: str | None, label: str) -> str:
    return value or input(f"{label}: ").strip()


async def create_superuser(args: argparse.Namespace) -> int:
    from app.db import session_factory
    from app.schemas.user import UserCreate
    from app.services.users import ConflictError, UserService

    email = _prompt(args.email, "Email")
    full_name = _prompt(args.full_name, "Full name")
    password = args.password or getpass.getpass("Password: ")
    try:
        data = UserCreate(email=email, full_name=full_name, password=password)
    except ValidationError as exc:
        print(exc, file=sys.stderr)
        return 2

    async with session_factory() as session:
        try:
            user = await UserService(session).create_superuser(data)
        except ConflictError as exc:
            print(str(exc), file=sys.stderr)
            return 1

    print(f"Superuser created: {user.email} ({user.id})")
    return 0


async def run(args: argparse.Namespace) -> int:
    if args.command == "create-superuser":
        return await create_superuser(args)
    return 2


def main() -> None:
    raise SystemExit(asyncio.run(run(build_parser().parse_args())))


if __name__ == "__main__":
    main()
