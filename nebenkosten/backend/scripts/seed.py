#!/usr/bin/env python3
"""Seed script: creates admin user and 4 apartments (EG/OG/DG/DU)."""
import os
import secrets
import sys
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.security import get_password_hash, verify_password
from app.models.user import User, UserRole
from app.models.apartment import Apartment
from app.core.database import Base


# Bis v1.3.7 wurde jede Neuinstallation mit diesem festen Passwort angelegt.
LEGACY_DEFAULT_PASSWORD = "Admin@Nebenkosten2024!"


def _warn_if_legacy_default_password(session: Session) -> None:
    """Warnt im Addon-Log, solange ein Admin noch das alte Standardpasswort nutzt."""
    admins = session.execute(select(User).where(User.role == UserRole.ADMIN)).scalars().all()
    for admin in admins:
        try:
            if verify_password(LEGACY_DEFAULT_PASSWORD, admin.password_hash):
                print("!" * 64)
                print(f"!! SICHERHEITSWARNUNG: {admin.email} nutzt noch das öffentlich")
                print("!! bekannte Standardpasswort. Bitte sofort unter 'Profil' ändern!")
                print("!" * 64)
        except Exception:
            pass


def seed():
    engine = create_engine(settings.DATABASE_URL_SYNC)

    with Session(engine) as session:
        # Check if already seeded
        # .first() statt scalar_one_or_none(): mit mehreren Admins brach das Skript
        # sonst ab und der nachfolgende Admin-Reset wurde nie ausgeführt.
        existing_admin = session.execute(
            select(User).where(User.role == UserRole.ADMIN)
        ).scalars().first()

        if existing_admin:
            print("Database already seeded. Skipping.")
            _warn_if_legacy_default_password(session)
            return

        # Create admin user – ohne Vorgabe wird ein zufälliges Passwort erzeugt
        admin_password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(12)
        admin = User(
            id=str(uuid.uuid4()),
            email=os.getenv("ADMIN_EMAIL", "admin@nebenkosten.de"),
            name="Administrator",
            password_hash=get_password_hash(admin_password),
            role=UserRole.ADMIN,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        session.add(admin)

        # Create 4 apartments
        apartments = [
            {
                "code": "EG",
                "name": "Erdgeschoss",
                "description": "Wohnung im Erdgeschoss",
                "floor": 0,
                "has_washer_meter": True,
                "has_zenner_meter": True,
                "is_owner_occupied": False,
                "heating_share_factor": 1.0,
                "tax_share_factor": 1.0,
            },
            {
                "code": "OG",
                "name": "Obergeschoss",
                "description": "Wohnung im Obergeschoss",
                "floor": 1,
                "has_washer_meter": True,
                "has_zenner_meter": True,
                "is_owner_occupied": False,
                "heating_share_factor": 1.0,
                "tax_share_factor": 1.0,
            },
            {
                "code": "DG",
                "name": "Dachgeschoss",
                "description": "Wohnung im Dachgeschoss",
                "floor": 2,
                "has_washer_meter": True,
                "has_zenner_meter": True,
                "is_owner_occupied": False,
                "heating_share_factor": 1.0,
                "tax_share_factor": 1.0,
            },
            {
                "code": "DU",
                "name": "Eigentümereinheit",
                "description": "Eigentumswohnung (Eigennutzung)",
                "floor": 1,
                "has_washer_meter": False,
                "has_zenner_meter": False,
                "is_owner_occupied": True,
                "heating_share_factor": 0.0,  # no heating costs via Zenner
                "tax_share_factor": 2.0,  # 2 shares for property tax
            },
        ]

        for apt_data in apartments:
            apt = Apartment(
                id=str(uuid.uuid4()),
                created_at=datetime.now(timezone.utc),
                **apt_data
            )
            session.add(apt)

        session.commit()
        print("=" * 64)
        print(f"✓ Admin-Zugang angelegt: {admin.email}")
        print(f"  Einmal-Passwort: {admin_password}")
        print("  WICHTIG: Passwort nach dem ersten Login unter 'Profil' ändern!")
        print("=" * 64)
        print("✓ Apartments created: EG, OG, DG, DU")


if __name__ == "__main__":
    seed()
