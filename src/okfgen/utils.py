import hashlib
import re


def safe_name(name: str) -> str:
    return re.sub(r"[^\w\-]", "_", name)


def filename_for(name: str, hash_length: int = 8) -> str:
    safe = safe_name(name) or "_"

    digest = hashlib.sha256(name.encode("utf-8")).hexdigest()[:hash_length]

    return f"{safe}-{digest}"


def escape_md(text: object) -> str:
    return str(text).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")
