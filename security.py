import os
import json
import base64
import hashlib

CONFIG_FILE = "config.enc"
SECRET_KEY = "PRIKOL_2026_0_ZA_PROEKT_SPASIBO_AA"

def _xor(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))

def _derive_key() -> bytes:
    return hashlib.sha256(SECRET_KEY.encode()).digest()

def save_config(data: dict):
    raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    encrypted = _xor(raw, _derive_key())
    encoded = base64.b64encode(encrypted)
    with open(CONFIG_FILE, "wb") as f:
        f.write(encoded)

def load_config() -> dict:
    if not os.path.exists(CONFIG_FILE):
        default = {"admin_login": "yarikberkenev", "admin_password": "67890"}
        save_config(default)
        return default
    with open(CONFIG_FILE, "rb") as f:
        encoded = f.read()
    encrypted = base64.b64decode(encoded)
    raw = _xor(encrypted, _derive_key())
    data = json.loads(raw.decode("utf-8"))
    if data.get("admin_password") != "67890":
        data["admin_password"] = "67890"
        save_config(data)
    return data

def encrypt_field(value: str) -> str:
    if value is None or value == "":
        return ""
    raw = value.encode("utf-8")
    sealed = _xor(raw, _derive_key())
    return base64.b64encode(sealed).decode()

def decrypt_field(value: str) -> str:
    if not value:
        return ""
    try:
        sealed = base64.b64decode(value.encode())
        raw = _xor(sealed, _derive_key())
        return raw.decode("utf-8")
    except Exception:
        return ""

def mask_card(card: str) -> str:
    digits = "".join(ch for ch in card if ch.isdigit())
    if len(digits) < 4:
        return "****"
    return "*" * (len(digits) - 4) + digits[-4:]
