"""Traitements de fichiers PDF."""

import re
import sys
import textwrap
from typing import List


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extrait le texte d'un fichier PDF."""
    try:
        import fitz
    except ImportError:
        sys.exit("[ERROR] Installe PyMuPDF : pip install pymupdf")

    doc = fitz.open(pdf_path)
    full_text = []

    print(f"[INFO] Lecture du PDF : {pdf_path}")
    print(f"       {len(doc)} page(s) détectée(s)")

    for i, page in enumerate(doc):
        text = page.get_text("text")
        if text.strip():
            full_text.append(text)
            print(f"       Page {i + 1} extraite ({len(text)} caractères)")

    doc.close()
    raw = "\n".join(full_text)
    return clean_text(raw)


def clean_text(text: str) -> str:
    """Nettoie le texte pour la synthèse vocale."""
    # Supprime les URLs
    text = re.sub(r'https?://[^\s]+', '', text)
    text = re.sub(r'ftp://[^\s]+', '', text)
    text = re.sub(r'www\.[^\s]+', '', text)
    
    # Supprime les adresses email
    text = re.sub(r'\S+@\S+\.\S+', '', text)
    
    # Supprime les numéros de téléphone
    text = re.sub(r'[\+]?[(]?[0-9]{1,4}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,9}', '', text)
    
    # Supprime les ISBNs et codes similaires
    text = re.sub(r'\bISBN[:\s-]*[\dX\-]+', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\b\d{4}-\d{4}-\d{4}-\d{1,2}\b', '', text)
    
    # Supprime les numéros de page
    text = re.sub(r'\n\s*\d+\s*\n', '\n', text)
    text = re.sub(r'^\s*\d+\s*\n', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n\s*\d+\s*$', '', text, flags=re.MULTILINE)
    
    # Supprime les références bibliographiques
    text = re.sub(r'\[\s*\d+\s*\]', '', text)
    text = re.sub(r'\(\s*\d+\s*\)', '', text)
    
    # Supprime les séparateurs de pages
    text = re.sub(r'\n\s*[–—-]\s*\n', '\n\n', text)
    
    # Corrige les tirets de césure
    text = re.sub(r'-\n(\w)', r'\1', text)
    
    # Normalise les sauts de ligne
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    
    # Supprime les caractères de contrôle
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)
    
    # Normalise les espaces
    text = re.sub(r' {2,}', ' ', text)
    text = re.sub(r'\t+', ' ', text)
    
    # Normalise les caractères problématiques
    text = text.replace('‑', '-').replace('–', '-').replace('—', '-')
    text = text.replace('"', '"').replace('"', '"')
    text = text.replace(''', "'").replace(''', "'")
    
    return text.strip()


def split_text(text: str, max_chars: int = 4000) -> List[str]:
    """Découpe le texte en chunks respectant les limites."""
    chunks = []
    sentences = re.split(r'(?<=[.!?])\s+', text)
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) + 1 <= max_chars:
            current_chunk += (" " if current_chunk else "") + sentence
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            if len(sentence) > max_chars:
                for sub in textwrap.wrap(sentence, max_chars):
                    chunks.append(sub)
            else:
                current_chunk = sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
