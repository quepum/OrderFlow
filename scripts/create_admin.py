"""Create an admin user from the command line.

Usage:
    python -m scripts.create_admin --email admin@example.com
    ADMIN_PASSWORD=... python -m scripts.create_admin --email admin@example.com

The password is read from ADMIN_PASSWORD, --password, or an interactive prompt.
The script is idempotent: an existing user with the same email is not recreated.
"""

import argparse
import asyncio
import getpass
import os

from app.core.security import hash_password
from app.db import SessionLocal
from app.repositories import user as user_repo
from app.schemas.enums import UserRole


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for admin creation."""
    parser = argparse.ArgumentParser(description="Create an OrderFlow admin user.")
    parser.add_argument("--email", required=True, help="Admin email")
    parser.add_argument(
        "--password",
        help="Password. Prefer ADMIN_PASSWORD or the interactive prompt: "
        "command-line arguments are visible in shell history.",
    )
    return parser.parse_args()


def resolve_password(args: argparse.Namespace) -> str:
    """Resolve the admin password from arguments, env, or a prompt."""
    password = args.password or os.getenv("ADMIN_PASSWORD")

    if not password:
        password = getpass.getpass("Admin password: ")
        confirmation = getpass.getpass("Repeat password: ")
        if password != confirmation:
            raise SystemExit("Passwords do not match")

    if len(password) < 8:
        raise SystemExit("Password must be at least 8 characters")

    return password


async def create_admin(email: str, password: str) -> None:
    """Create an admin user if the email is not registered yet."""
    async with SessionLocal() as session:
        existing = await user_repo.get_by_email(session, email)
        if existing is not None:
            print(
                f"User with email {email!r} already exists "
                f"(role: {existing.role}, id: {existing.id})."
            )
            return

        user = await user_repo.create(
            session,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.admin.value,
        )
        await session.commit()
        await session.refresh(user)

    print(f"Admin created: id={user.id}, email={user.email}, role={user.role}")


def main() -> None:
    """Run the admin bootstrap command."""
    args = parse_args()
    password = resolve_password(args)
    asyncio.run(create_admin(args.email, password))


if __name__ == "__main__":
    main()
