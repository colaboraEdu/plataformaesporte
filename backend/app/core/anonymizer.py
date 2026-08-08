"""Data anonymization for dev/staging environments (LGPD §29)."""

import hashlib
import random
import re
from typing import Any


class DataAnonymizer:
    """Anonymize sensitive data for non-production environments."""

    @staticmethod
    def anonymize_email(email: str) -> str:
        """Anonymize email: user@domain.com → a1b2c3d4@example.com"""
        hash_val = hashlib.md5(email.encode()).hexdigest()[:8]
        return f"{hash_val}@example.com"

    @staticmethod
    def anonymize_name(name: str) -> str:
        """Anonymize name: João Silva → User A1B2"""
        hash_val = hashlib.md5(name.encode()).hexdigest()[:4].upper()
        return f"User {hash_val}"

    @staticmethod
    def anonymize_phone(phone: str) -> str:
        """Anonymize phone: +5511999999999 → +5511000000000"""
        digits = re.sub(r'\D', '', phone)
        if len(digits) >= 11:
            return f"+55{digits[2:4]}000000000"
        return "+550000000000"

    @staticmethod
    def anonymize_ip(ip: str) -> str:
        """Anonymize IP: 192.168.1.100 → 192.168.xxx.xxx"""
        parts = ip.split(".")
        if len(parts) == 4:
            return f"{parts[0]}.{parts[1]}.xxx.xxx"
        return "xxx.xxx.xxx.xxx"

    @staticmethod
    def anonymize_user_data(user_data: dict) -> dict:
        """Anonymize a user record for dev environments."""
        anonymized = dict(user_data)
        if "email" in anonymized:
            anonymized["email"] = DataAnonymizer.anonymize_email(anonymized["email"])
        if "full_name" in anonymized:
            anonymized["full_name"] = DataAnonymizer.anonymize_name(anonymized["full_name"])
        if "phone" in anonymized:
            anonymized["phone"] = DataAnonymizer.anonymize_phone(str(anonymized["phone"]))
        if "last_login_ip" in anonymized:
            anonymized["last_login_ip"] = DataAnonymizer.anonymize_ip(str(anonymized["last_login_ip"]))
        if "hashed_password" in anonymized:
            anonymized["hashed_password"] = "[REDACTED]"
        return anonymized

    @staticmethod
    def generate_mock_users(count: int = 10) -> list[dict]:
        """Generate mock user data for testing."""
        users = []
        for i in range(count):
            hash_val = hashlib.md5(str(i).encode()).hexdigest()[:6]
            users.append({
                "email": f"user_{hash_val}@example.com",
                "username": f"user_{hash_val}",
                "full_name": f"Test User {hash_val.upper()}",
                "hashed_password": "[REDACTED]",
                "is_active": True,
                "role": random.choice(["free", "premium"]),
            })
        return users
