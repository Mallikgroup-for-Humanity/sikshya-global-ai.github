import os


def load_mallik_group_key() -> str:
    key = os.getenv("MALLIK_GROUP_KEY", "").strip()
    if not key:
        raise RuntimeError("Missing MALLIK_GROUP_KEY in backend environment variables.")
    return key
