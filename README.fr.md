<p align="center">
  <img src="src/transkriptor/assets/icon-512.png" width="112" alt="Icône de Transkriptor">
</p>

<h1 align="center">Transkriptor (W01 V2)</h1>

<p align="center">
  Transformer des fichiers audio et vidéo en texte, localement – avec horodatages,<br>
  reconnaissance des locuteurs et sortie TXT ou PDF. Pour Windows 11 (64 bits), sans cloud.
</p>

<p align="center">
  <img alt="Windows 11" src="https://img.shields.io/badge/Windows%2011-64--bit-0078D4">
  <img alt="Version" src="https://img.shields.io/badge/Version-2.0.0-5b4bdb">
  <img alt="Licence" src="https://img.shields.io/badge/Licence-MIT-2ea44f">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB">
</p>

<p align="center"><a href="README.md">English</a> · <a href="README.de.md">Deutsch</a> · <b>Français</b> · <a href="README.ru.md">Русский</a> · <a href="README.zh.md">中文</a> · <a href="README.hi.md">हिन्दी</a></p>

![Fenêtre principale après une transcription](docs/images/fr/main.png)

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Langue de l’interface](#langue-de-linterface)
- [Langues parlées et modèles](#langues-parlées-et-modèles)
- [Sortie](#sortie)
- [Accélération GPU (NVIDIA)](#accélération-gpu-nvidia)
- [Confidentialité](#confidentialité)
- [Technique](#technique)
- [Lancer depuis le code source et compiler](#lancer-depuis-le-code-source-et-compiler)
- [Limites connues](#limites-connues)
- [Licence](#licence)

## Fonctionnalités

- **Formats :** mp3, aac, m4a, wav, flac, ogg, opus, wma ainsi que mp4, mkv, webm, mov, avi, m4v, ts – sans installation séparée de FFmpeg
- **Langues parlées :** allemand, français, anglais, luxembourgeois et détection automatique
- **Luxembourgeois avec un modèle dédié :** le modèle Whisper affiné par le *Zenter fir d'Lëtzebuerger Sprooch* (ZLS) est choisi automatiquement pour le luxembourgeois
- **Horodatages** `[HH:MM:SS]` par segment (désactivables)
- **Reconnaissance des locuteurs** (« Locuteur 1 », « Locuteur 2 » …) – hors ligne sur le CPU, sans compte ni jeton d’accès ; nombre de locuteurs automatique ou fixe (2 à 10)
- **Sortie TXT, PDF ou les deux** ; les fichiers existants ne sont jamais écrasés
- **Barre de progression**, état par fichier, journal, traitement par lots d’un nombre quelconque de fichiers, glisser-déposer (y compris des dossiers entiers)
- **11 langues d’interface**, allemand par défaut, modifiables dans les paramètres ; arabe et ourdou de droite à gauche
- **CPU ou GPU NVIDIA** (p. ex. RTX 3090) : paquet GPU en un clic, test automatique, repli sur le CPU
- **Robuste :** la transcription tourne dans un processus séparé ; « Annuler » agit immédiatement, un fichier défectueux n’interrompt jamais le lot
- **Hors ligne après le premier téléchargement d’un modèle**, sans télémétrie, sans fichiers journaux

## Installation

1. Télécharger `Transkriptor-W01-V2-Setup-2.0.0-x64.exe` dans les [**Releases**](https://github.com/MolNi1993/Transkriptor/releases).
2. Le lancer. L’installation se fait **pour l’utilisateur actuel, sans droits d’administrateur**, dans
   `%LOCALAPPDATA%\Programs\Transkriptor (W01 V2)` – avec raccourcis dans le menu Démarrer et sur le bureau.
3. Le programme d’installation n’est pas signé. Windows SmartScreen peut donc afficher
   « Windows a protégé votre ordinateur » au premier lancement → **Informations complémentaires → Exécuter quand même**.
   La somme de contrôle SHA-256 est publiée à côté du fichier.

Python, FFmpeg ou d’autres programmes ne sont **pas** nécessaires – tout est inclus dans le
programme d’installation (env. 110 Mo). Les modèles Whisper sont téléchargés automatiquement à la
première utilisation.

Désinstallation via *Paramètres → Applications* ou `Deinstallieren.exe`. Le programme demande si
les modèles, le paquet GPU et les paramètres doivent aussi être supprimés.

## Utilisation

1. Glisser des fichiers dans la fenêtre ou cliquer sur **Ajouter …** (Ctrl+O).
2. Choisir la **langue de l’enregistrement**, le **modèle**, le **processeur** et la **sortie** ;
   activer au besoin les **horodatages** et la **reconnaissance des locuteurs**.
3. Choisir éventuellement un **dossier de destination** (vide = à côté du fichier d’origine).
4. **Lancer la transcription.** La barre de progression et le journal montrent l’avancement, une coche marque les fichiers terminés.
5. **Ouvrir le dossier de destination** affiche les résultats.

Les dernières options choisies sont mémorisées.

## Langue de l’interface

Dans **Paramètres → Langue de l’interface**. Après l’installation, l’interface est en **allemand**.
La liste des langues disponibles est **repliée par défaut** et s’ouvre d’un clic sur son titre.
Le changement s’applique immédiatement – sans redémarrage – et est enregistré.

| repliée (par défaut) | dépliée |
|---|---|
| ![Paramètres, liste des langues repliée](docs/images/fr/settings.png) | ![Paramètres, liste des langues dépliée](docs/images/fr/settings-languages.png) |

Disponibles : **allemand** (par défaut), anglais, mandarin (chinois simplifié), hindi, espagnol,
français, arabe (standard), bengali, portugais, russe et ourdou. Chaque langue apparaît dans sa
propre écriture, suivie de son nom dans la langue actuellement choisie. En arabe et en ourdou,
toute la fenêtre est inversée (de droite à gauche) :

![Interface en arabe (de droite à gauche)](docs/images/shared/main-ar.png)

La langue de l’interface détermine aussi les libellés dans les fichiers TXT et PDF (« Locuteur 1 »,
« Speaker 1 », « Sprecher 1 » …). Le texte transcrit reste dans la langue de l’enregistrement.

## Langues parlées et modèles

| Modèle | Taille | Recommandé pour |
|---|---|---|
| `large-v3` | 3,1 Go | meilleure qualité – avec GPU |
| `large-v3-turbo` | 1,6 Go | très bon et nettement plus rapide |
| **Lëtzebuergesch · large-v3-turbo (ZLS)** | 1,6 Go | **luxembourgeois** |
| `medium` | 1,5 Go | équilibré |
| `small` | 485 Mo | rapide, bonne qualité – CPU seul |
| `base`, `tiny` | 145 / 75 Mo | très rapide, pour les tests |

Chaque modèle est téléchargé une seule fois à la première utilisation (progression en pourcentage)
puis conservé dans `%LOCALAPPDATA%\Transkriptor (W01 V2)\models`. Ensuite, tout fonctionne hors ligne.

**L’allemand, le français et l’anglais** sont très bien reconnus par Whisper ; avec « Détection
automatique », le programme détermine la langue de chaque fichier.

**Le luxembourgeois** est une « petite » langue pour Whisper standard : la détection automatique le
prend souvent pour de l’allemand et le résultat ressemble plutôt à une transcription phonétique.
C’est pourquoi le programme choisit automatiquement, pour « Luxembourgeois », le modèle du
[Zenter fir d'Lëtzebuerger Sprooch](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16)
(affiné sur environ 75 heures de luxembourgeois, licence MIT). Lors du test :

| Modèle | Résultat pour « Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert. » |
|---|---|
| `small` standard | « Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad. » |
| modèle ZLS | « Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert. » |

Le modèle ZLS « luxembourgise » toutefois aussi les passages en allemand – pour des enregistrements
majoritairement allemands ou français, utiliser `large-v3` avec la langue correspondante.

## Sortie

Nom du fichier = nom du fichier source (`Meeting.mp4` → `Meeting.txt` / `Meeting.pdf`).
Si le fichier existe déjà, `Meeting (2).txt` etc. est créé – rien n’est écrasé.

**TXT** (UTF-8) – idéal pour un traitement ultérieur, p. ex. avec une IA :

```text
Transcription : Meeting.mp4
Créé le : 2026-12-10 18:22
Langue : Allemand (de)
Modèle : small · CPU
Durée : 00:00:30
Locuteurs : 2

[00:00:00] Locuteur 1 : Guten Morgen, ich möchte heute kurz über den Zeitplan für das neue Projekt sprechen.

[00:00:05] Locuteur 2 : Gerne.
[00:00:06] Locuteur 2 : Wir haben noch nicht entschieden, ob die Präsentation am Dienstag oder am Donnerstag stattfindet.
```

Sans horodatages, le texte est regroupé en paragraphes par locuteur ou par pause.

**PDF** (A4) – avec polices intégrées pour toutes les écritures, numéros de page, locuteurs en gras,
horodatages en gris. Les ligatures sont désactivées afin que le texte copié reste exact.

<p align="center"><img src="docs/images/fr/pdf.png" width="560" alt="Extrait d’une sortie PDF"></p>

## Accélération GPU (NVIDIA)

Sans rien ajouter, tout fonctionne sur le CPU. Pour les cartes graphiques NVIDIA (p. ex. RTX 3090) :

1. **Paramètres → Accélération GPU → Télécharger le paquet GPU.** Le programme télécharge depuis PyPI
   les bibliothèques officielles NVIDIA cuBLAS 12 et cuDNN 9 (une seule fois, env. 1,3 Go), les
   vérifie par SHA-256 et n’extrait que les DLL nécessaires.
2. Il teste ensuite automatiquement le GPU dans un processus séparé (« État : prêt – NVIDIA GeForce RTX 3090 »).
3. **Processeur : Automatique** utilise alors le GPU (float16, inférence par lots de 16 segments).

Un pilote NVIDIA récent est nécessaire. Si le GPU échoue, le programme revient au CPU et le signale
dans le journal.

## Confidentialité

- Le traitement est **entièrement local**. L’audio, la vidéo et les textes ne quittent jamais l’ordinateur.
- L’accès au réseau sert uniquement à télécharger les modèles (`huggingface.co`) et – sur demande –
  le paquet GPU (`pypi.org`). La télémétrie est désactivée.
- **Aucun fichier journal** n’est écrit ; le journal n’existe que dans la fenêtre.
- Seuls les paramètres sont enregistrés (`%APPDATA%\Transkriptor (W01 V2)\settings.json` : langue de
  l’interface, dernières options choisies, dossier de destination, résultat du test GPU), ainsi que
  les modèles et le paquet GPU dans `%LOCALAPPDATA%\Transkriptor (W01 V2)`.
- Les métadonnées PDF contiennent le titre et le nom du programme, mais aucun nom d’utilisateur.

## Technique

```mermaid
flowchart LR
    A["Audio / vidéo<br/>mp3 · aac · mp4 · mkv · webm …"] --> B["PyAV (FFmpeg)<br/>16 kHz mono"]
    B --> C["Silero VAD<br/>segments de parole"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Reconnaissance des locuteurs<br/>segmentation pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Mot ↔ locuteur<br/>attribution et lissage"]
    E --> F
    F --> G["TXT"]
    F --> H["PDF (Qt)"]
```

| Composant | Réalisation |
|---|---|
| Interface | Qt 6 via PySide6 ; style natif Windows 11 ; changement en direct de 11 langues, RTL |
| Modèle de processus | l’interface lance un processus de travail par tâche ; messages en lignes JSON ; « Annuler » termine le processus |
| Audio | décodeur propre basé sur PyAV (avec FFmpeg intégré), les paquets défectueux sont ignorés |
| Reconnaissance vocale | faster-whisper 1.2 / CTranslate2 4.9 ; CPU int8, GPU float16 avec inférence par lots |
| Reconnaissance des locuteurs | sherpa-onnx 2.0 avec pyannote segmentation-3.0 et WeSpeaker ResNet34-LM ; attribution par mot |
| PDF | QTextDocument + QPdfWriter, polices intégrées |
| Programme d’installation | Python 3.12 intégré, petit lanceur en C (`Transkriptor.exe`), NSIS ; compilé sous Linux |

Description technique détaillée (déroulement, paramètres, protocole, compilation, tests – en allemand) :
**[docs/TECHNIK.md](docs/TECHNIK.md)**.

### Structure du projet

```text
src/transkriptor/        programme
  app.py                 interface (fenêtre principale, paramètres, GPU)
  worker.py              processus de travail (exécute une tâche, messages JSON)
  engine.py              lecture audio, Whisper, reconnaissance des locuteurs, lignes
  export.py              sortie TXT et PDF
  gpu.py                 paquet GPU (téléchargement, vérification), test GPU
  i18n.py                traductions des 11 langues d’interface
  settings.py, paths.py  paramètres et emplacements
installer/               compilation Windows : build_windows.sh, script NSIS, lanceur C
tools/                   fichiers de test, test de l’interface, contrôle du paquet, captures, icône
docs/                    technique, guide rapide, images
```

## Lancer depuis le code source et compiler

**Sous Windows depuis le code source** (Python 3.12, 64 bits) :

```bat
install.bat     :: crée .venv et installe requirements.txt
start.bat       :: lance le programme
```

**Compiler le programme d’installation** (sous Linux, p. ex. Ubuntu 24.04) :

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip
pip install huggingface-hub
bash installer/build_windows.sh        # -> dist/Transkriptor-W01-V2-Setup-2.0.0-x64.exe
pip install pefile && python tools/check_windows_bundle.py build/windows/stage
```

**Tests** (sous Linux, sans écran) :

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia          # voix synthétiques, mp3/aac/mp4/mkv/webm
python tools/gui_smoke_test.py testmedia tiny       # 72 contrôles dont une vraie transcription
```

## Limites connues

- **Le luxembourgeois** reste plus difficile que l’allemand, le français et l’anglais ; les
  enregistrements avec des changements de langue fréquents (LB/FR/DE) sont tirés vers le
  luxembourgeois par le modèle ZLS.
- **La reconnaissance des locuteurs** est une estimation : paroles qui se chevauchent, interjections
  très courtes ou voix similaires peuvent être mal attribuées. Un nombre fixe de locuteurs aide.
- Whisper invente parfois des formules dans le silence à la fin d’un enregistrement (p. ex. « Merci. »).
- Le programme d’installation **n’est pas signé** (avertissement SmartScreen au premier lancement).
- Les traductions en chinois, hindi, espagnol, arabe, bengali, portugais, russe et ourdou ont été
  réalisées avec l’aide de l’IA – les corrections sont bienvenues (`src/transkriptor/i18n.py`).
- Les captures d’écran ont été générées automatiquement sous Linux (style Qt « Fusion ») ; sous
  Windows 11, le programme utilise le style natif de Windows 11.

## Licence

Éditeur : [MolNi1993](https://github.com/MolNi1993) · [MIT](LICENSE). Les composants inclus et
téléchargés (modèles Whisper, Qt, FFmpeg, sherpa-onnx, pyannote, WeSpeaker, bibliothèques NVIDIA,
etc.) sont soumis à leurs propres licences – voir [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
Modifications : [CHANGELOG.md](CHANGELOG.md).
