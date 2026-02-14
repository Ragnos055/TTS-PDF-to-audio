"""Point d'entrée CLI pour la conversion PDF → Audio."""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from config import CACHE_DIR, DEFAULT_ENGINE, VOICE_DEFAULTS
from cache_manager import CacheManager
from pdf_processor import extract_text_from_pdf
from tts_engines import create_tts_engine, list_edge_voices
from utils import get_cache_key, ensure_cache_dir


def create_argument_parser() -> argparse.ArgumentParser:
    """Crée et configure le parseur d'arguments CLI."""
    parser = argparse.ArgumentParser(
        description="PDF to Audio - Convertisseur PDF vers audio avec synthèse vocale IA",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    parser.add_argument("pdf", nargs="?", help="Chemin vers le fichier PDF")
    parser.add_argument(
        "--engine", "-e",
        choices=["vits", "openai", "elevenlabs", "edge"],
        default=DEFAULT_ENGINE,
        help=f"Moteur TTS (défaut: {DEFAULT_ENGINE})"
    )
    parser.add_argument("--voice", "-v", help="Voix spécifique (dépend du moteur)")
    parser.add_argument("--output", "-o", help="Chemin du fichier audio de sortie")
    parser.add_argument("--rate", "-r", default="+0%", help="Vitesse de lecture pour Edge TTS")
    parser.add_argument("--model", "-m", default="tts-1-hd", help="Modèle OpenAI")
    parser.add_argument("--speaker", type=int, default=0, help="Speaker pour moteurs supportés")
    parser.add_argument("--list-voices", metavar="LANG", help="Liste les voix disponibles")
    parser.add_argument("--clear-cache", action="store_true", help="Vide le cache")
    
    return parser


def get_output_path(pdf_path: str, output_arg: str = None) -> str:
    """Détermine le chemin du fichier de sortie."""
    if output_arg:
        return output_arg
    return str(Path(pdf_path).with_suffix(".mp3"))


def main():
    """Fonction principale du convertisseur PDF vers audio."""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # Gestion du mode liste des voix
    if args.list_voices:
        asyncio.run(list_edge_voices(args.list_voices))
        return
    
    # Validation du PDF
    if not args.pdf:
        parser.print_help()
        sys.exit("\n[ERROR] Spécifie un fichier PDF en argument.")
    
    if not os.path.isfile(args.pdf):
        sys.exit(f"ERREUR: Fichier introuvable : {args.pdf}")
    
    # Initialiser le cache
    cache_key = get_cache_key(args.pdf, args.engine, args.voice or VOICE_DEFAULTS[args.engine])
    cache_dir = ensure_cache_dir(cache_key)
    
    # Gestion du clear cache
    if args.clear_cache:
        CacheManager(cache_dir).clear()
        print("[OK] Cache supprimé. Relancement de la génération...\n")
    
    # Extraction du PDF
    text = extract_text_from_pdf(args.pdf)
    if not text:
        sys.exit("[ERROR] Aucun texte extractible trouvé dans le PDF.")
    
    print(f"\n[INFO] Texte extrait : {len(text)} caractères")
    
    # Déterminer la voix et le chemin de sortie
    voice = args.voice or VOICE_DEFAULTS[args.engine]
    output_path = get_output_path(args.pdf, args.output)
    
    # Créer et utiliser le moteur TTS
    options = {
        "voice": voice,
        "rate": args.rate if args.engine == "edge" else None,
        "model": args.model if args.engine == "openai" else None,
        "speaker": args.speaker,
    }
    options = {k: v for k, v in options.items() if v is not None}
    
    engine = create_tts_engine(args.engine, cache_dir, **options)
    engine.generate(text, output_path)
    
    print(f"\n[SUCCESS] Fichier audio généré : {output_path}")


if __name__ == "__main__":
    main()
