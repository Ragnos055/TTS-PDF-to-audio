# PDF to Audio - Convertisseur PDF vers Audio avec voix IA

Un convertisseur Python performant qui transforme vos fichiers PDF en fichiers audio MP3 avec synthèse vocale naturelle.

## Caractéristiques principales

- **Plusieurs moteurs TTS** - Piper, Edge TTS, OpenAI, ElevenLabs
- **Cache intelligent par chunk** - Réutilise automatiquement les segments inchangés
- **Hachage de chunks** - Détecte intelligemment les modifications
- **Récupération après interruption** - Aucune perte de travail en cas d'interruption
- **Nettoyage de texte avancé** - Supprime automatiquement codes, URLs et références
- **Gestion cache sophistiquée** - Validation MD5 avec stockage JSON

## Table des matières

- [Installation](#installation)
- [Usage](#usage)
- [Moteurs Supportés](#moteurs-supportés)
- [Commandes Disponibles](#commandes-disponibles)
- [Options](#options)
- [Exemples Pratiques](#exemples-pratiques)
- [Gestion du Cache](#gestion-du-cache)
- [Variables d'Environnement](#variables-denvironnement)
- [Dépannage](#dépannage)
- [Structure du Projet](#structure-du-projet)

---

## Installation

### 1. Créer l'environnement virtuel

```bash
python -m venv venv
```

### 2. Activer l'environnement

**Windows (PowerShell)** :
```powershell
.\venv\Scripts\activate
```

**Linux/Mac** :
```bash
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

Optionnel (pour APIs payantes) :
```bash
pip install openai          # Pour OpenAI TTS
pip install elevenlabs      # Pour ElevenLabs
```

---

## Usage

### Commande de base

```bash
python main.py "mon_document.pdf" [options]
```

---

## Moteurs Supportés

| Moteur | Qualité | Voix Naturelle | Hors-ligne | Remarques |
|--------|---------|---|---|---|
| **Piper (VITS)** | Excellent | Très naturelle | Oui | Recommandé pour production |
| **Edge TTS** | Bon | Naturelle | Non (cloud) | Rate-limit possible |
| **OpenAI** | Excellent | Très naturelle | Non (API) | Payant (~$15/1M chars) |
| **ElevenLabs** | Excellent | Ultra-réaliste | Non (API) | Payant (offre gratuite) |

### Recommandations

- **Meilleure qualité gratuite** : `--engine piper` (voix très naturelle, hors-ligne)
- **Sans installation supplémentaire** : `--engine edge` (gratuit, API cloud)
- **Production professionnelle** : `--engine openai` ou `elevenlabs` (payant)

---

## Commandes Disponibles

### 1. Conversion PDF vers Audio (défaut: Edge TTS)

```bash
python main.py "mon_fichier.pdf"
```

Génère : `mon_fichier.mp3`

### 2. Utiliser Piper TTS (recommandé)

```bash
python main.py "mon_fichier.pdf" --engine piper
```

Avantages :
- Voix très naturelle et expressive
- Hors-ligne (pas de limite API)
- Gratuit

### 3. Utiliser Edge TTS

```bash
python main.py "mon_fichier.pdf" --engine edge --voice fr-FR-DeniseNeural
```

Voix françaises disponibles :
- `fr-FR-HenriNeural` - Homme (défaut)
- `fr-FR-DeniseNeural` - Femme
- `fr-FR-EloiseNeural` - Femme, douce
- `fr-CA-SylvieNeural` - Femme, Québec
- `fr-CA-AntoineNeural` - Homme, Québec
- `fr-BE-CharlineNeural` - Femme, Belgique

### 4. Lister les voix disponibles

```bash
python main.py --list-voices fr
```

---

## Options

### `--engine` / `-e`
Moteur TTS à utiliser
- **Valeurs** : `piper`, `edge`, `openai`, `elevenlabs`
- **Défaut** : `edge`
- **Exemple** : `--engine piper`

### `--voice` / `-v`
Voix spécifique (dépend du moteur)
- **Edge FR** : `fr-FR-HenriNeural`, `fr-FR-DeniseNeural`, etc.
- **OpenAI** : `nova`, `echo`, `alloy`, `fable`, `onyx`, `shimmer`
- **ElevenLabs** : `Rachel`, `Adam`, `Domi`, `Bella`, etc.
- **Piper** : `fr_FR-upmc`, `fr_FR-siwis`
- **Défaut** : Défaut du moteur
- **Exemple** : `--voice fr-FR-DeniseNeural`

### `--output` / `-o`
Chemin du fichier audio de sortie
- **Défaut** : `nom_du_pdf.mp3` (même dossier que le PDF)
- **Exemple** : `--output "C:\Audio\mon_audio.mp3"`

### `--rate` / `-r`
Vitesse de lecture (Edge TTS uniquement)
- **Valeurs** : `-50%` à `+50%`
- **Défaut** : `+0%`
- **Exemple** : `--rate "+10%"`

### `--model` / `-m`
Modèle OpenAI TTS
- **Valeurs** : `tts-1` (rapide), `tts-1-hd` (haute qualité)
- **Défaut** : `tts-1-hd`

### `--speaker` / `-s`
Numéro du speaker/voix (Piper TTS)
- **Valeurs** : `0` (défaut), `1`, `2`, etc.
- **Défaut** : `0`

### `--clear-cache`
Vide le cache local et force la régénération
- **Utilisation** : `--clear-cache`
- **Cas d'usage** : Forcer une nouvelle génération complète

---

## Exemples Pratiques

### Exemple 1 : Voix masculine française (défaut)
```bash
python main.py "mon_livre.pdf"
```

### Exemple 2 : Meilleure qualité (Piper, hors-ligne)
```bash
python main.py "mon_livre.pdf" --engine piper
```

### Exemple 3 : Voix féminine
```bash
python main.py "mon_document.pdf" --engine edge --voice fr-FR-DeniseNeural
```

### Exemple 4 : Vitesse augmentée
```bash
python main.py "mon_document.pdf" --engine edge --rate "+10%"
```

### Exemple 5 : OpenAI haute qualité (payant)
```bash
python main.py "mon_document.pdf" --engine openai --voice nova
```

### Exemple 6 : Spécifier le dossier de sortie
```bash
python main.py "mon_document.pdf" --output "D:\Mes_Audios\mon_fichier.mp3"
```

### Exemple 7 : Forcer une nouvelle génération
```bash
python main.py "mon_document.pdf" --clear-cache
```

---

## Gestion du Cache

### Où sont les fichiers en cache ?

Dossier : `.tts_cache/` (dans le répertoire du script)

```
.tts_cache/
├── [hash_conversion_1]/
│   ├── chunk_0000.mp3
│   ├── chunk_0001.mp3
│   └── chunk_hashes.json
└── [hash_conversion_2]/
    └── ...
```

### Comment fonctionne le cache intelligent ?

Le système utilise un cache **par chunk avec vérification par hash MD5** :

**Première exécution** : Tous les chunks sont générés et hashés

**Deuxième exécution** : Les chunks en cache avec hash identique sont réutilisés (instantané)

**Modification partielle du PDF** : Seuls les chunks modifiés sont régénérés

Exemple : Pour un document de 332 segments :
- Jour 1 : Génération complète (~30-60 minutes)
- Jour 2 : Réutilisation complète (~2 secondes)
- Jour 3 : 5 paragraphes modifiés → Régénération de seulement 5 segments (~30 secondes)

### Nettoyer le cache

```bash
# Vider le cache pour un PDF
python main.py "mon_document.pdf" --clear-cache

# Vider tout le cache
rm -r .tts_cache        # Linux/Mac
rmdir /s .tts_cache     # Windows CMD
```

---

## Variables d'Environnement

### OpenAI

```powershell
$env:OPENAI_API_KEY = "sk-..."
```

```bash
export OPENAI_API_KEY="sk-..."
```

### ElevenLabs

```powershell
$env:ELEVENLABS_API_KEY = "..."
```

```bash
export ELEVENLABS_API_KEY="..."
```

---

## Dépannage

### Erreur : "Fichier PDF introuvable"
Vérifier le chemin complet du PDF :
```bash
python main.py "C:\Dossier\mon_fichier.pdf"
```

### Erreur : "Aucun texte extractible"
- PDF peut être un scan d'image (OCR nécessaire)
- PDF vide ou protégé
- Encodage de texte incompatible

### Erreur : "Rate limite dépassée" (Edge TTS)
- Attendre 30 minutes
- Relancer la commande (continuera à partir du cache)
- Utiliser `--engine piper` (pas de limite)

### Erreur : "Clé API invalide"
```powershell
$env:OPENAI_API_KEY = "votre_clé_api"
```

### Vérifier que tout fonctionne

```bash
python main.py --list-voices fr
```

---

## Format d'Entrée/Sortie

### Entrée Acceptée
- Fichiers PDF (texte ou texte + images)
- Chemin absolu ou relatif

### Sortie Générée
- Fichier MP3 (par défaut)
- WAV possible (selon le moteur)
- Cache JSON (`chunk_hashes.json`) pour tracabilité

### Nettoyage Automatique du Texte
- Suppression des numéros de page
- Suppression des URLs
- Suppression des adresses email
- Suppression des parenthèses et références [1], [2], etc.
- Normalisation des caractères spéciaux

---

## Structure du Projet

```
TTS/
├── main.py                 # Point d'entrée CLI
├── config.py               # Configuration centralisée
├── utils.py                # Utilitaires généraux
├── pdf_processor.py        # Extraction et nettoyage PDF
├── cache_manager.py        # Gestion du cache intelligent
├── audio_merger.py         # Fusion d'audio
├── tts_engines.py          # Moteurs TTS
├── requirements.txt        # Dépendances
├── README.md               # Documentation
├── .gitignore              # Fichiers git ignorés
└── .tts_cache/             # Cache (généré automatiquement)
```

### Modules et responsabilités

| Module | Responsabilité |
|--------|---|
| **main.py** | Parseur CLI et orchestration |
| **config.py** | Constantes et paramètres globaux |
| **utils.py** | Fonctions utilitaires (hashing, etc.) |
| **pdf_processor.py** | Extraction PDF et nettoyage de texte |
| **cache_manager.py** | Validation et récupération des chunks en cache |
| **audio_merger.py** | Fusion de fichiers MP3 |
| **tts_engines.py** | Implémentations des moteurs TTS |

---

## Cas d'Usage Recommandés

### Piper TTS (Recommandé)
- Production locale
- Audiobooks et podcasts
- Aucune limite d'utilisation
- Qualité convenable

### Edge TTS
- Tests rapides
- Petits documents
- Démonstrations
- Connexion Internet requise

### OpenAI TTS
- Production professionnelle
- Haute qualité requise
- Budget disponible

### ElevenLabs
- Voix commerciales
- Storytelling
- Contenu premium

---

## Prérequis

- Python 3.8+
- Bibliothèque PyMuPDF pour extraction PDF
- PyDub pour fusion audio
- Connexion Internet (pour APIs cloud)

---

## Licence

Ce script est fourni à titre d'exemple. Respectez les conditions d'utilisation des API tierces.

---

**Dernière mise à jour** : 14 Février 2026
