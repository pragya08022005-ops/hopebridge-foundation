"""Create a staff account. Usage: python -m scripts.create_admin"""
from getpass import getpass

from pydantic import EmailStr, TypeAdapter
from sqlalchemy import select

from app import models
from app.database import SessionLocal
from app.security import password_hasher


def main() -> None:
    email = TypeAdapter(EmailStr).validate_python(input("Email: ").strip()).lower()
    role = input("Role (admin/editor) [admin]: ").strip() or "admin"
    password = getpass("Password (12+ characters, hidden as you type): ")
    if role not in ("admin", "editor") or len(password) < 12 or password != getpass("Repeat password: "):
        raise SystemExit("Not created: check the role, password length and that both passwords match.")
    with SessionLocal() as db:
        if db.scalar(select(models.User).where(models.User.email == email)):
            raise SystemExit("That email already has an account.")
        db.add(models.User(email=email, role=role, password_hash=password_hasher.hash(password)))
        db.commit()
    print(f"Created {role} {email}")


if __name__ == "__main__":
    main()
