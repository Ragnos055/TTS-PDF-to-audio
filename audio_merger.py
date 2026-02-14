"""Fusion de fichiers audio MP3."""

import os
from pathlib import Path
from typing import List, Optional

from config import AUDIO_BITRATE, AUDIO_FORMAT, AUDIO_PAUSE_MS


def merge_audio_files(audio_paths: List[Optional[Path]], output_path: str) -> None:
    """Fusionne plusieurs fichiers audio MP3 en un seul."""
    audio_files = [f for f in audio_paths if f is not None]
    
    if not audio_files:
        print("[WARNING] Aucun fichier audio à fusionner.")
        return
    
    output_path = Path(output_path)
    
    if len(audio_files) == 1:
        _copy_or_move_file(audio_files[0], output_path)
    else:
        _merge_multiple_files(audio_files, output_path)
    
    _cleanup_temp_files(audio_files)
    _print_output_info(output_path)


def _copy_or_move_file(source: Path, dest: Path) -> None:
    """Copie ou déplace un fichier."""
    import shutil
    if ".tts_cache" in str(source):
        shutil.copy2(source, dest)
    else:
        source.rename(dest)


def _merge_multiple_files(audio_files: List[Path], output_path: Path) -> None:
    """Fusionne plusieurs fichiers audio."""
    try:
        from pydub import AudioSegment
        
        print(f"\n[INFO] Fusion de {len(audio_files)} segments...")
        combined = AudioSegment.empty()
        pause = AudioSegment.silent(duration=AUDIO_PAUSE_MS)
        
        for audio_file in audio_files:
            segment = AudioSegment.from_mp3(audio_file)
            combined += segment + pause
        
        combined.export(output_path, format=AUDIO_FORMAT, bitrate=AUDIO_BITRATE)
    
    except ImportError:
        _merge_binary_fallback(audio_files, output_path)


def _merge_binary_fallback(audio_files: List[Path], output_path: Path) -> None:
    """Fusion binaire simple sans pydub."""
    print(f"\n[INFO] Fusion simple de {len(audio_files)} segments (mode compatible)...")
    
    with open(output_path, "wb") as outfile:
        for audio_file in audio_files:
            with open(audio_file, "rb") as infile:
                outfile.write(infile.read())


def _cleanup_temp_files(audio_files: List[Path]) -> None:
    """Nettoie les fichiers temporaires du cache."""
    for audio_file in audio_files:
        if audio_file.exists() and "_cached_chunk_" in audio_file.name:
            try:
                audio_file.unlink()
            except Exception:
                pass


def _print_output_info(output_path: Path) -> None:
    """Affiche les informations du fichier de sortie."""
    if output_path.exists():
        size_mb = output_path.stat().st_size / (1024 * 1024)
        print(f"\n[SUCCESS] Audio généré avec succès !")
        print(f"   File: {output_path}")
        print(f"   Size: {size_mb:.1f} MB")
