"""Gestion du cache intelligent par chunk."""

import shutil
from pathlib import Path
from typing import Dict, List

from config import TEMP_DIR
from utils import get_text_hash, load_chunk_hashes, save_chunk_hash


class CacheManager:
    """Gère le cache de chunks avec vérification de hash."""
    
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.chunk_hashes = load_chunk_hashes(cache_dir)
    
    def find_matching_chunks(self, chunks_text: List[str]) -> Dict[int, Path]:
        """Identifie quels chunks existent déjà en cache avec le même texte."""
        matching = {}
        
        for i, chunk_text in enumerate(chunks_text):
            chunk_hash = get_text_hash(chunk_text)
            chunk_key = f"chunk_{i:04d}"
            cached_mp3 = self.cache_dir / f"{chunk_key}.mp3"
            
            if chunk_key in self.chunk_hashes and \
               self.chunk_hashes[chunk_key] == chunk_hash and \
               cached_mp3.exists():
                
                # Copier vers temp
                temp_path = TEMP_DIR / f"_cached_chunk_{i:04d}.mp3"
                shutil.copy2(cached_mp3, temp_path)
                matching[i] = temp_path
                print(f"       Chunk {i + 1} trouvé en cache (réutilisé)")
        
        return matching
    
    def save_chunk(self, chunk_index: int, temp_path: Path, chunk_text: str) -> Path:
        """Sauvegarde un chunk généré dans le cache avec son hash."""
        cached_path = self.cache_dir / f"chunk_{chunk_index:04d}.mp3"
        
        if temp_path.exists():
            shutil.copy2(temp_path, cached_path)
        
        text_hash = get_text_hash(chunk_text)
        save_chunk_hash(self.cache_dir, chunk_index, text_hash)
        
        return cached_path
    
    def clear(self) -> None:
        """Supprime complètement le cache."""
        if self.cache_dir.exists():
            shutil.rmtree(self.cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.chunk_hashes = {}
