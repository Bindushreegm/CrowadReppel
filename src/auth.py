"""Role-based authentication helpers for CrowdRipple (Ballari City).

Supports two distinct portals:
- `passenger`: Customer / Commuter account (strictly view-only Passenger Portal).
- `admin`: Government Transport Authority account (full analytics, live data editing,
  CSV upload/export, and operational intervention simulation).
"""
from __future__ import annotations

import hashlib
import streamlit as st

# Demo credential store (SHA-256 hashed passwords for academic demo)
def _hash(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


DEMO_ACCOUNTS: dict[str, dict[str, str]] = {
    "passenger": {
        "password_hash": _hash("pass123"),
        "role": "passenger",
        "display_name": "Ballari Commuter",
        "department": "Public Passenger (View-Only)",
    },
    "user": {
        "password_hash": _hash("user123"),
        "role": "passenger",
        "display_name": "Ballari Commuter",
        "department": "Public Passenger (View-Only)",
    },
    "admin": {
        "password_hash": _hash("ballari2026"),
        "role": "admin",
        "display_name": "Ballari Transport Officer",
        "department": "Government Transport Authority (Admin)",
    },
    "authority": {
        "password_hash": _hash("admin123"),
        "role": "admin",
        "display_name": "KKRTC Control Officer",
        "department": "Government Transport Authority (Admin)",
    },
}


def authenticate(username: str, password: str, required_role: str | None = None) -> dict[str, str] | None:
    """Validate credentials and optionally enforce role match."""
    key = username.strip().lower()
    account = DEMO_ACCOUNTS.get(key)
    if not account:
        return None
    if account["password_hash"] != _hash(password):
        return None
    if required_role and account["role"] != required_role:
        return None
    return {
        "username": key,
        "role": account["role"],
        "display_name": account["display_name"],
        "department": account["department"],
    }


def login_user(user_info: dict[str, str]) -> None:
    """Store authenticated user session."""
    st.session_state["auth_user"] = user_info


def logout_user() -> None:
    """Clear authenticated user session."""
    st.session_state.pop("auth_user", None)


def get_current_user() -> dict[str, str] | None:
    """Return current logged-in user dict or None."""
    return st.session_state.get("auth_user")


def get_current_role() -> str | None:
    """Return 'passenger', 'admin', or None."""
    user = get_current_user()
    return user["role"] if user else None


def is_admin() -> bool:
    return get_current_role() == "admin"


def is_authenticated() -> bool:
    return get_current_user() is not None
