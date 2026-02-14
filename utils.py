"""Utilitaires généraux du projet."""

import hashlib
import json
import os
from pathlib import Path
from typing import Dict, Optional
from config import CACHE_DIR, HASHES_FILENAME


def get_text_hash(text: str) -> str:
    """Calcule le hash MD5 d'un texte."""
    return hashlib.md5(text.encode()).hexdigest()


def get_cache_key(pdf_path: str, engine: str, voice: str, rate: str = "+0%") -> str:
    """Génère une clé cache stable basée sur le chemin absolu du PDF."""
    abs_path = os.path.abspath(pdf_path)
    key_data = f"{abs_path}|{engine}|{voice}|{rate}"
    return hashlib.md5(key_data.encode()).hexdigest()


def ensure_cache_dir(cache_subdir: str) -> Path:
    """Crée et retourne le répertoire de cache."""
    cache_path = CACHE_DIR / cache_subdir
    cache_path.mkdir(parents=True, exist_ok=True)
    return cache_path


def load_chunk_hashes(cache_dir: Path) -> Dict[str, str]:
    """Charge les hashes de chunks depuis le JSON."""
    hashes_file = cache_dir / HASHES_FILENAME
    if hashes_file.exists():
        try:
            with open(hashes_file, "r") as f:
                data = json.load(f)
                return {k: v.get("text_hash") for k, v in data.items()}
        except Exception:
            return {}
    return {}


def save_chunk_hash(cache_dir: Path, chunk_index: int, text_hash: str) -> None:
    """Sauvegarde le hash d'un chunk en JSON."""
    hashes_file = cache_dir / HASHES_FILENAME
    hashes = {}
    
    if hashes_file.exists():
        with open(hashes_file, "r") as f:
            hashes = json.load(f)
    
    chunk_key = f"chunk_{chunk_index:04d}"
    hashes[chunk_key] = {
        "text_hash": text_hash,
        "created_at": str(__import__('datetime').datetime.now())
    }
    
    with open(hashes_file, "w") as f:
        json.dump(hashes, f, indent=2)


def print_section(title: str) -> None:
    """Affiche un titre de section formaté."""
    print(f"\n[TTS] {title}")


def print_progress(current: int, total: int, status: str = "") -> None:
    """Affiche la progression."""
    print(f"   [PROGRESS] Segment {current}/{total}...", end=" ", flush=True)


def print_success(message: str) -> None:
    """Affiche un message de succès."""
    print(f"[OK] {message}")


def print_error(message: str) -> None:
    """Affiche un message d'erreur."""
    print(f"[ERREUR] {message}")


def print_info(message: str) -> None:
    """Affiche un message informatif."""
    print(f"   {message}")
