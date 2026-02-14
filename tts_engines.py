"""Moteurs de synthèse vocale (TTS)."""

import asyncio
import os
import sys
from pathlib import Path
from typing import List, Optional

from config import CHUNK_MAX_CHARS, TEMP_DIR
from cache_manager import CacheManager
from audio_merger import merge_audio_files
from pdf_processor import split_text


class TTSEngine:
    """Classe de base pour les moteurs TTS."""
    
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_manager = CacheManager(cache_dir)
    
    def generate(self, text: str, output_path: str, **kwargs) -> None:
        """Interface de génération à implémenter."""
        raise NotImplementedError


class EdgeTTSEngine(TTSEngine):
    """Moteur Edge TTS (Microsoft Azure)."""
    
    def __init__(self, cache_dir: Path, voice: str = "fr-FR-HenriNeural", rate: str = "+0%"):
        super().__init__(cache_dir)
        self.voice = voice
        self.rate = rate
    
    def generate(self, text: str, output_path: str) -> None:
        try:
            import edge_tts
        except ImportError:
            sys.exit("[ERROR] Installe edge-tts : pip install edge-tts")
        
        chunks = split_text(text, CHUNK_MAX_CHARS["edge"])
        audio_files = [None] * len(chunks)
        
        print(f"\n[INFO] Generation audio avec Edge TTS (voix: {self.voice})")
        print(f"       {len(chunks)} segment(s) a traiter")
        print(f"       Verification du cache...\n")
        
        # Chercher les chunks en cache
        matching = self.cache_manager.find_matching_chunks(chunks)
        for idx, path in matching.items():
            audio_files[idx] = path
        
        # Générer les chunks manquants
        chunks_to_generate = [i for i in range(len(chunks)) if audio_files[i] is None]
        
        if not chunks_to_generate:
            print(f"[OK] Tous les segments etaient en cache !\n")
            merge_audio_files(audio_files, output_path)
            return
        
        print(f"[INFO] Generation de {len(chunks_to_generate)} nouveau(x) segment(s)...\n")
        
        async def generate_all():
            for chunk_idx in chunks_to_generate:
                chunk_path = TEMP_DIR / f"_chunk_{chunk_idx:04d}.mp3"
                print(f"       Segment {chunk_idx + 1}/{len(chunks)}...", end=" ", flush=True)
                
                communicate = edge_tts.Communicate(chunks[chunk_idx], self.voice, rate=self.rate)
                await communicate.save(str(chunk_path))
                
                cached_path = self.cache_manager.save_chunk(chunk_idx, chunk_path, chunks[chunk_idx])
                audio_files[chunk_idx] = cached_path
                print("[OK]")
        
        asyncio.run(generate_all())
        merge_audio_files(audio_files, output_path)


class GoogleTTSEngine(TTSEngine):
    """Moteur Google TTS via gTTS."""
    
    def __init__(self, cache_dir: Path, language: str = "fr"):
        super().__init__(cache_dir)
        self.language = language
    
    def generate(self, text: str, output_path: str) -> None:
        try:
            from gtts import gTTS
        except ImportError:
            sys.exit("[ERROR] Installe gTTS : pip install gtts")
        
        chunks = split_text(text, CHUNK_MAX_CHARS["gtts"])
        audio_files = [None] * len(chunks)
        
        print(f"\n[INFO] Generation audio avec Google TTS (langue: {self.language})")
        print(f"       {len(chunks)} segment(s) a traiter")
        print(f"       Verification du cache...\n")
        
        # Chercher les chunks en cache
        matching = self.cache_manager.find_matching_chunks(chunks)
        for idx, path in matching.items():
            audio_files[idx] = path
        
        # Générer les chunks manquants
        chunks_to_generate = [i for i in range(len(chunks)) if audio_files[i] is None]
        
        if not chunks_to_generate:
            print(f"[OK] Tous les segments etaient en cache !\n")
            merge_audio_files(audio_files, output_path)
            return
        
        print(f"[INFO] Generation de {len(chunks_to_generate)} nouveau(x) segment(s)...\n")
        
        for chunk_idx in chunks_to_generate:
            chunk_path = TEMP_DIR / f"_chunk_{chunk_idx:04d}.mp3"
            print(f"       Segment {chunk_idx + 1}/{len(chunks)}...", end=" ", flush=True)
            
            try:
                tts = gTTS(text=chunks[chunk_idx], lang=self.language, slow=False)
                tts.save(str(chunk_path))
                
                cached_path = self.cache_manager.save_chunk(chunk_idx, chunk_path, chunks[chunk_idx])
                audio_files[chunk_idx] = cached_path
                print("[OK]")
            except Exception as e:
                print(f"[ERROR] Erreur: {e}")
                sys.exit(f"Impossible de generer le segment {chunk_idx + 1}")
        
        merge_audio_files(audio_files, output_path)


class OpenAITTSEngine(TTSEngine):
    """Moteur OpenAI TTS."""
    
    def __init__(self, cache_dir: Path, voice: str = "nova", model: str = "tts-1-hd"):
        super().__init__(cache_dir)
        self.voice = voice
        self.model = model
    
    def generate(self, text: str, output_path: str) -> None:
        try:
            from openai import OpenAI
        except ImportError:
            sys.exit("[ERROR] Installe openai : pip install openai")
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            sys.exit("[ERROR] Definis OPENAI_API_KEY dans tes variables d'environnement")
        
        client = OpenAI(api_key=api_key)
        chunks = split_text(text, CHUNK_MAX_CHARS["openai"])
        audio_files = [None] * len(chunks)
        
        print(f"\n[INFO] Generation audio avec OpenAI TTS (voix: {self.voice})")
        print(f"       {len(chunks)} segment(s) a traiter\n")
        
        chunks_to_generate = [i for i in range(len(chunks)) if audio_files[i] is None]
        
        for chunk_idx in chunks_to_generate:
            chunk_path = TEMP_DIR / f"_chunk_{chunk_idx:04d}.mp3"
            print(f"       Segment {chunk_idx + 1}/{len(chunks)}...", end=" ", flush=True)
            
            response = client.audio.speech.create(
                model=self.model,
                voice=self.voice,
                input=chunks[chunk_idx],
                response_format="mp3",
            )
            response.stream_to_file(str(chunk_path))
            
            cached_path = self.cache_manager.save_chunk(chunk_idx, chunk_path, chunks[chunk_idx])
            audio_files[chunk_idx] = cached_path
            print("[OK]")
        
        merge_audio_files(audio_files, output_path)


class ElevenLabsTTSEngine(TTSEngine):
    """Moteur ElevenLabs TTS."""
    
    def __init__(self, cache_dir: Path, voice: str = "Rachel"):
        super().__init__(cache_dir)
        self.voice = voice
    
    def generate(self, text: str, output_path: str) -> None:
        try:
            from elevenlabs import ElevenLabs
        except ImportError:
            sys.exit("[ERROR] Installe elevenlabs : pip install elevenlabs")
        
        api_key = os.environ.get("ELEVENLABS_API_KEY")
        if not api_key:
            sys.exit("[ERROR] Definis ELEVENLABS_API_KEY dans tes variables d'environnement")
        
        client = ElevenLabs(api_key=api_key)
        chunks = split_text(text, CHUNK_MAX_CHARS["elevenlabs"])
        audio_files = [None] * len(chunks)
        
        print(f"\n[INFO] Generation audio avec ElevenLabs TTS (voix: {self.voice})")
        print(f"       {len(chunks)} segment(s) a traiter\n")
        
        chunks_to_generate = [i for i in range(len(chunks)) if audio_files[i] is None]
        
        for chunk_idx in chunks_to_generate:
            chunk_path = TEMP_DIR / f"_chunk_{chunk_idx:04d}.mp3"
            print(f"       Segment {chunk_idx + 1}/{len(chunks)}...", end=" ", flush=True)
            
            audio_generator = client.text_to_speech.convert(
                text=chunks[chunk_idx],
                voice_id=self.voice,
                model_id="eleven_multilingual_v2",
                output_format="mp3_44100_128",
            )
            
            with open(chunk_path, "wb") as f:
                for audio_chunk in audio_generator:
                    f.write(audio_chunk)
            
            cached_path = self.cache_manager.save_chunk(chunk_idx, chunk_path, chunks[chunk_idx])
            audio_files[chunk_idx] = cached_path
            print("[OK]")
        
        merge_audio_files(audio_files, output_path)


def create_tts_engine(engine_name: str, cache_dir: Path, **options) -> TTSEngine:
    """Crée une instance du moteur TTS demandé."""
    engines = {
        "edge": lambda cd: EdgeTTSEngine(cd, options.get("voice"), options.get("rate", "+0%")),
        "vits": lambda cd: GoogleTTSEngine(cd, options.get("voice", "fr")),
        "openai": lambda cd: OpenAITTSEngine(cd, options.get("voice", "nova"), options.get("model")),
        "elevenlabs": lambda cd: ElevenLabsTTSEngine(cd, options.get("voice", "Rachel")),
    }
    
    if engine_name not in engines:
        raise ValueError(f"Moteur TTS inconnu : {engine_name}")
    
    return engines[engine_name](cache_dir)


async def list_edge_voices(language: str = "fr") -> None:
    """Affiche les voix Edge TTS disponibles."""
    try:
        import edge_tts
    except ImportError:
        sys.exit("[ERROR] Installe edge-tts : pip install edge-tts")
    
    voices = await edge_tts.list_voices()
    filtered = [v for v in voices if v["Locale"].startswith(language)]
    
    print(f"\n[INFO] Voix Edge TTS disponibles ({language}) :\n")
    for voice in filtered:
        gender = "[F]" if voice["Gender"] == "Female" else "[M]"
        print(f"       {gender} {voice['ShortName']:30s}  ({voice['Locale']})")
    
    if not filtered:
        print(f"   Aucune voix trouvee pour '{language}'")
        print("   Essaie : fr, en, es, de, it, pt, ja, zh...")
