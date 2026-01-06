from sqlalchemy.orm import Session
from passlib.context import CryptContext
from datetime import datetime

from backend.app.database.db import sync_engine, Base, init_db
from backend.app.models.user import User
from backend.app.models.role import Role
from backend.app.models.activity import Activity


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def seed_database():
    """Initialize database with default roles and admin user"""
    init_db()

    with Session(sync_engine) as session:
        # Create roles
        roles = [
            Role(name="admin", description="Administrator with full access"),
            Role(name="analyst", description="Data analyst with read access"),
            Role(name="user", description="Regular user"),
        ]

        for role in roles:
            existing = session.query(Role).filter(Role.name == role.name).first()
            if not existing:
                session.add(role)

        session.commit()

        # Create admin user
        admin_exists = session.query(User).filter(User.username == "admin").first()
        if not admin_exists:
            hashed = pwd_context.hash("admin123")
            admin_user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=hashed,
                role_id=1,  # admin role
                is_active=True
            )
            session.add(admin_user)

        # Create sample analyst
        analyst_exists = session.query(User).filter(User.username == "analyst").first()
        if not analyst_exists:
            hashed = pwd_context.hash("analyst123")
            analyst_user = User(
                username="analyst",
                email="analyst@example.com",
                hashed_password=hashed,
                role_id=2,  # analyst role
                is_active=True
            )
            session.add(analyst_user)

        # Create sample user
        user_exists = session.query(User).filter(User.username == "user1").first()
        if not user_exists:
            hashed = pwd_context.hash("user123")
            regular_user = User(
                username="user1",
                email="user1@example.com",
                hashed_password=hashed,
                role_id=3,  # user role
                is_active=True
            )
            session.add(regular_user)

        session.commit()
        print("Database seeded successfully!")
        print("Default users: admin/admin123, analyst/analyst123, user1/user123")


if __name__ == "__main__":
    seed_database()
