#!/usr/bin/env python3
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import sys
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT_FILES = [
    "secure_monitor_server.py",
    "blockchain_demo.py",
    "e2ee_blockchain_server.py",
    "e2ee_client.py",
    "README.md",
    "requirements.txt",
    ".env.example",
]
LOG_FILE = os.path.join("logs", "security_audit.jsonl")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def create_backup(backup_dir: str = "backups") -> tuple[str, str]:
    os.makedirs(backup_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    archive_path = os.path.join(backup_dir, f"backup_full_{ts}.zip")
    hash_path = archive_path + ".sha256"

    with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in PROJECT_FILES:
            if os.path.exists(item):
                zf.write(item)
        if os.path.exists(LOG_FILE):
            zf.write(LOG_FILE)

    digest = sha256_file(archive_path)
    with open(hash_path, "w", encoding="utf-8") as hf:
        hf.write(f"{digest}  {os.path.basename(archive_path)}\n")

    return archive_path, digest


def verify_and_restore(archive_path: str, expected_sha256: str, target_dir: str = ".") -> bool:
    actual_sha256 = sha256_file(archive_path)
    if actual_sha256 != expected_sha256:
        print(f"[ERROR] Порушення цілісності копії! Очікувався {expected_sha256}, отримано {actual_sha256}")
        return False

    print(f"[OK] Цілісність резервної копії підтверджено (SHA-256: {actual_sha256[:16]}...)")
    with zipfile.ZipFile(archive_path, "r") as zf:
        zf.extractall(target_dir)
    print(f"[OK] Дані успішно відновлено у директорію '{os.path.abspath(target_dir)}'")
    return True


def build_release(version: str = "v1.0.0", dist_dir: str = "dist") -> tuple[str, str]:
    os.makedirs(dist_dir, exist_ok=True)
    release_zip = os.path.join(dist_dir, f"program-security-{version}.zip")
    manifest_path = os.path.join(dist_dir, f"release-{version}-manifest.json")

    release_items = [
        "secure_monitor_server.py",
        "e2ee_blockchain_server.py",
        "e2ee_client.py",
        "blockchain_demo.py",
        "README.md",
        "requirements.txt",
        ".env.example",
    ]
    with zipfile.ZipFile(release_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for item in release_items:
            if os.path.exists(item):
                zf.write(item)

    digest = sha256_file(release_zip)
    manifest = {
        "project": "program-security-lab",
        "version": version,
        "released_at_utc": datetime.now(timezone.utc).isoformat(),
        "artifact": os.path.basename(release_zip),
        "sha256": digest,
        "python_min": "3.11",
        "dependencies_file": "requirements.txt",
    }
    with open(manifest_path, "w", encoding="utf-8") as mf:
        json.dump(manifest, mf, ensure_ascii=False, indent=2)

    return release_zip, digest


def main():
    print("=== 1. СТВОРЕННЯ ПОВНОЇ РЕЗЕРВНОЇ КОПІЇ ===")
    archive, digest = create_backup()
    print(f"Створено архів: {archive}")
    print(f"SHA-256 копії:  {digest}\n")

    print("=== 2. МОДЕЛЮВАННЯ ВТРАТИ РОБОЧОГО ФАЙЛУ ТА ВІДНОВЛЕННЯ ===")
    victim = "blockchain_demo.py"
    if os.path.exists(victim):
        os.remove(victim)
        print(f"[ІНЦИДЕНТ] Файл '{victim}' видалено з робочої директорії! Існує зараз: {os.path.exists(victim)}")

    verify_and_restore(archive, digest, ".")
    print(f"[ПЕРЕВІРКА] Файл '{victim}' після відновлення існує: {os.path.exists(victim)}\n")

    print("=== 3. ФОРМУВАННЯ РЕЛІЗНОГО АРТЕФАКТУ v1.0.0 ===")
    rel_zip, rel_sha = build_release("v1.0.0")
    print(f"Релізний артефакт: {rel_zip}")
    print(f"SHA-256 релізу:    {rel_sha}")


if __name__ == "__main__":
    main()
    