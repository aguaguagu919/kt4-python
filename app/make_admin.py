import argparse
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.auth.models import User
from app.db import engine


def main():
    parser = argparse.ArgumentParser(description="Назначить администратора по зарегистрированному email")
    parser.add_argument("email")
    args = parser.parse_args()
    with Session(engine) as db:
        user = db.scalar(select(User).where(User.email == args.email.casefold()))
        if user is None:
            parser.error("Сначала зарегистрируйте этот email")
        user.role = "admin"
        db.commit()


if __name__ == "__main__":
    main()
