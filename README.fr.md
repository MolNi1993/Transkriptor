<p align="center">
  <img src="docs/icon.png" width="112" alt="Icône de Transkriptor">
</p>

<h1 align="center">Transkriptor</h1>

<p align="center">
  <b>Convertir l’audio et la vidéo en texte – en local sous Windows 11 et Linux, avec Whisper sur le CPU ou un GPU NVIDIA</b><br>
  horodatages · reconnaissance des locuteurs · TXT et PDF · luxembourgeois · 11 langues d’interface · télécommande Android · sans cloud
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence : MIT" src="https://img.shields.io/badge/License-MIT-blue"></a>
  <img alt="Windows 11 x64" src="https://img.shields.io/badge/Windows-11%20x64-0078D4">
  <img alt="Linux x86_64" src="https://img.shields.io/badge/Linux-x86__64-FCC624">
  <a href="../../releases/latest"><img alt="Version 3.0.0" src="https://img.shields.io/badge/Version-3.0.0-success"></a>
  <img alt="Internet : téléchargement des modèles uniquement" src="https://img.shields.io/badge/Internet-model%20download%20only-lightgrey">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <b>Français</b> ·
  <a href="README.de.md">Deutsch</a> ·
  <a href="README.ru.md">Русский</a> ·
  <a href="README.zh.md">中文</a> ·
  <a href="README.hi.md">हिन्दी</a>
</p>

---

Transkriptor transforme des enregistrements en texte : réunions, entretiens, cours, notes vocales, vidéos. Tout est calculé **sur votre propre
ordinateur**. Il n’y a ni cloud, ni compte, ni télémétrie. Internet ne sert qu’à télécharger une fois un modèle de reconnaissance.

Le résultat est un fichier TXT ou PDF, avec au choix des horodatages et des locuteurs séparés. La présentation simple du fichier TXT se prête bien
à un traitement ultérieur, par exemple avec un assistant IA.

**Téléchargement :** [programme d’installation pour Windows](../../releases/latest) · [Linux : AppImage et .deb](../../releases/tag/v3.0.0-linux). Nécessite
Windows 11 (64 bits) ou une distribution Linux 64 bits de 2022 ou plus récente ; un GPU NVIDIA est facultatif.

## Captures d’écran

![Fenêtre principale après un lot](docs/images/fr/main.png)

| Transcription en cours | Sortie PDF |
|---|---|
| ![Transcription en cours](docs/images/fr/running.png) | ![Sortie PDF](docs/images/fr/pdf.png) |

| Accès à distance depuis le téléphone | Choix de la langue au premier démarrage |
|---|---|
| ![Accès à distance depuis le téléphone](docs/images/fr/remote.png) | ![Choix de la langue au premier démarrage](docs/images/fr/first-start.png) |

| Paramètres | Paramètres : liste des langues |
|---|---|
| ![Paramètres](docs/images/fr/settings.png) | ![Paramètres : liste des langues](docs/images/fr/settings-languages.png) |

| Linux : fenêtre principale | Linux : accès à distance |
|---|---|
| ![Linux : fenêtre principale](docs/images/fr/linux.png) | ![Linux : accès à distance](docs/images/fr/linux-remote.png) |

> `tools/screenshots.py` crée ces images directement à partir de l’interface (sous Windows 11, les deux dernières sous Linux), avec des fichiers,
> chemins, heures et adresses inventés.

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Vitesse](#vitesse)
- [Installation](#installation)
- [Utilisation](#utilisation)
- [Langues parlées et modèles](#langues-parlées-et-modèles)
- [Sortie](#sortie)
- [Accélération GPU](#accélération-gpu)
- [Télécommande depuis le téléphone](#télécommande-depuis-le-téléphone)
- [Confidentialité](#confidentialité)
- [Technique](#technique)
- [Compiler depuis les sources](#compiler-depuis-les-sources)
- [Structure du projet](#structure-du-projet)
- [Licence et composants tiers](#licence-et-composants-tiers)
- [Limites connues](#limites-connues)

## Fonctionnalités

- **Entrée :** mp3, aac, m4a, wav, flac, ogg, opus, wma, amr et mp4, mkv, webm, mov, avi, m4v, ts, 3gp ; fichiers seuls, dossiers entiers, glisser-déposer
- **Langues parlées :** allemand, français, anglais, luxembourgeois et détection automatique
- **Luxembourgeois avec son propre modèle,** celui du *Zenter fir d'Lëtzebuerger Sprooch* (ZLS), choisi automatiquement
- **Horodatages** `[HH:MM:SS]` par segment, facultatifs
- **Reconnaissance des locuteurs** (« Locuteur 1 », « Locuteur 2 » …) sans compte ni jeton d’accès ; nombre de locuteurs automatique ou fixe (2 à 10)
- **Sortie** en TXT, PDF ou les deux ; les fichiers existants ne sont jamais écrasés
- **File d’attente :** un état par fichier, pause et reprise, annulation ; un fichier défectueux n’arrête pas les autres
- **CPU ou GPU NVIDIA :** paquet GPU en un clic, test automatique, repli sur le CPU
- **Télécommande :** envoyer des enregistrements depuis un téléphone Android et y lire les textes terminés
- **11 langues d’interface,** à choisir au premier démarrage ; arabe et ourdou de droite à gauche
- **Hors ligne** après le premier téléchargement d’un modèle, sans fichiers journaux

## Vitesse

Mesures avec le programme installé sous Windows 11 : un enregistrement de 10 minutes et 10 secondes, deux locuteurs, horodatages et reconnaissance
des locuteurs activés.

| Modèle et matériel | Durée totale | dont transcription |
|---|---|---|
| `large-v3` sur une NVIDIA GeForce RTX 3090 | 1 min 36 s | 44 s |
| `small` sur un processeur à 12 cœurs, sans GPU | 2 min 51 s | 2 min |

Le chargement du modèle ajoute quelques secondes par lancement. La reconnaissance des locuteurs est toujours calculée sur le CPU.

## Installation

### Windows

1. Télécharger **`Transkriptor-v3.0.0-Setup.exe`** sur la [page des versions](../../releases/latest) et le lancer.
2. L’installation se fait pour l’utilisateur actuel, sans droits d’administrateur, dans `%LOCALAPPDATA%\Programs\Transkriptor`, avec des
   raccourcis dans le menu Démarrer et sur le bureau. Le programme d’installation suit la langue de Windows (9 langues, sinon l’anglais).
3. Au premier démarrage, choisir la langue de l’interface.

Python, FFmpeg et tout le reste sont inclus. Le programme d’installation n’est pas signé : Windows SmartScreen peut donc afficher « Windows a
protégé votre ordinateur » : *Informations complémentaires → Exécuter quand même*. Les sommes de contrôle SHA-256 se trouvent dans
`SHA256SUMS.txt`, joint à la version.

**Mise à jour depuis la version 2 :** le programme d’installation supprime la version 2. Les paramètres, les modèles et le paquet GPU sont repris
au premier démarrage.

Désinstallation sous *Paramètres Windows → Applications*. Le programme demande si les modèles et les paramètres doivent aussi être supprimés.

### Linux

| Distribution | Fichier de la [version Linux](../../releases/tag/v3.0.0-linux) |
|---|---|
| Debian 12, Ubuntu 22.04, Linux Mint 21 ou plus récent | `transkriptor_3.0.0_amd64.deb` |
| Fedora, openSUSE, Arch et autres (glibc 2.34 ou plus récente) | `Transkriptor-v3.0.0-linux-x86_64.AppImage` |

**.deb :** installer avec `sudo apt install ./transkriptor_3.0.0_amd64.deb`, désinstaller avec `sudo apt remove transkriptor`.

**AppImage :** rendre le fichier exécutable et le lancer, sans installation :

```bash
chmod +x Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage
./Transkriptor-v3.0.0-linux-x86_64.AppImage --add-to-menu    # facultatif : entrée dans le menu des applications
```

Python, FFmpeg et des polices pour toutes les langues de l’interface sont inclus. Après la désinstallation, les modèles et les paramètres restent
dans `~/.local/share/transkriptor` et `~/.config/transkriptor` jusqu’à la suppression de ces dossiers.

## Utilisation

1. Glisser des fichiers dans la fenêtre ou cliquer sur **Ajouter …**.
2. Choisir la langue de l’enregistrement, le modèle et la sortie ; activer au besoin les horodatages et la reconnaissance des locuteurs.
3. Choisir un dossier de destination ou laisser le champ vide pour enregistrer à côté des fichiers d’origine.
4. Cliquer sur **Lancer la transcription**. La barre de progression et le journal montrent l’avancement ; une coche marque les fichiers terminés.

Les dernières options choisies sont mémorisées. La langue de l’interface se change à tout moment sous *Paramètres → Langue de l’interface*, avec
effet immédiat. Elle détermine aussi les libellés de la sortie (« Locuteur 1 », « Speaker 1 » …) ; le texte transcrit reste dans la langue de
l’enregistrement.

## Langues parlées et modèles

| Modèle | Taille | Adapté pour |
|---|---|---|
| `large-v3` | 3,1 Go | meilleure qualité, avec un GPU |
| `large-v3-turbo` | 1,6 Go | très bon et nettement plus rapide |
| Lëtzebuergesch · `large-v3-turbo` (ZLS) | 1,6 Go | luxembourgeois |
| `medium` | 1,5 Go | équilibré |
| `small` | 485 Mo | bonne qualité sans GPU |
| `base`, `tiny` | 145 / 75 Mo | essais |

Chaque modèle est téléchargé une seule fois, à la première utilisation, dans `%LOCALAPPDATA%\Transkriptor\models` (Windows) ou
`~/.local/share/transkriptor/models` (Linux). Les modèles qu’un autre programme a déjà téléchargés via Hugging Face sont réutilisés.

Whisper standard maîtrise mal le **luxembourgeois** : il le prend souvent pour de l’allemand et l’écrit phonétiquement. Dès que « Luxembourgeois »
est choisi, Transkriptor utilise donc le modèle affiné par le [ZLS](https://huggingface.co/ZLSCompLing/Whisper-Large-V3-Turbo-Luxembourgish-fp16) :

| Modèle | Résultat pour « Moien, dëst ass en Test op Lëtzebuergesch. Mir kucken, ob d'Transkriptioun funktionéiert. » |
|---|---|
| `small` standard | « Mujun dost asen testob lütsebojish, mei koken ob transcriptja unfunktioneyad. » |
| ZLS | « Moien, dëst ass en Test op Lëtzebuergesch. Mir koken, ob d'Transkriptioun fonctionéiert. » |

Pour des enregistrements principalement en allemand ou en français, mieux vaut utiliser `large-v3` avec la langue correspondante.

## Sortie

`Réunion.mp4` devient `Réunion.txt` et/ou `Réunion.pdf`. Si le fichier existe déjà, le nouveau s’appelle `Réunion (2).txt`.

```text
Transcription : Réunion.mp4
Créé le : 2026-12-22 14:30
Langue : Français (fr)
Modèle : large-v3 · GPU
Durée : 00:00:40
Locuteurs : 2

[00:00:00] Locuteur 1 : Bonjour, je voudrais parler rapidement du calendrier du nouveau projet.

[00:00:05] Locuteur 2 : Volontiers. Nous n’avons pas encore décidé si la présentation aura lieu mardi ou jeudi.
```

Les fichiers TXT sont en UTF-8. Les fichiers PDF sont au format A4, avec polices incorporées pour toutes les écritures et numéros de page ; les
ligatures sont désactivées pour que le texte copié reste exact.

## Accélération GPU

Sans rien faire, tout est calculé sur le CPU. Pour une carte NVIDIA :

1. *Paramètres → Accélération GPU → Télécharger le paquet GPU*. Transkriptor télécharge cuBLAS 12 et cuDNN 9 de NVIDIA depuis PyPI (une seule fois,
   environ 1,3 Go ; sous Linux seulement cuBLAS, environ 0,6 Go) et les vérifie par SHA-256.
2. Il teste ensuite le GPU dans un processus séparé et affiche « État : prêt – … ».
3. Avec *Processeur : Automatique*, le GPU est utilisé à partir de là.

Un pilote NVIDIA récent est nécessaire. Si le GPU fait défaut, le CPU prend le relais et le journal l’indique.

## Télécommande depuis le téléphone

L’application Android [Transkriptor Remote](https://github.com/MolNi1993/Transkriptor-Remote) envoie au PC des enregistrements du dictaphone, de la
galerie ou de WhatsApp, pilote la transcription et affiche les textes terminés. À la maison, la connexion passe directement par le Wi-Fi, en
déplacement par Tailscale, sans ouvrir de port.

1. Sur le PC, ouvrir *Paramètres → Accès à distance (Android)* et cocher *Activer l’accès à distance*.
2. Cliquer sur *Autoriser dans le pare-feu Windows* et confirmer la demande de Windows. Sous Linux, le bouton s’appelle *Autoriser dans le
   pare-feu* et apparaît lorsque ufw ou firewalld est actif.
3. Cliquer sur *Afficher le code QR* et scanner le code dans l’application.

L’accès à distance est désactivé par défaut, chiffré et réservé aux appareils associés. Détails : [docs/REMOTE-ACCESS.md](docs/REMOTE-ACCESS.md) (en anglais).

## Confidentialité

- L’audio, les vidéos et les textes sont traités uniquement sur votre ordinateur.
- Transkriptor ne se connecte à Internet que pour télécharger des modèles (`huggingface.co`) et, sur demande, le paquet GPU (`pypi.org`). La
  télémétrie des bibliothèques est désactivée.
- Aucun fichier journal n’est écrit ; le journal n’existe que dans la fenêtre.
- Sont enregistrés les paramètres (`%APPDATA%\Transkriptor`, sous Linux `~/.config/transkriptor`) et, dans `%LOCALAPPDATA%\Transkriptor` ou
  `~/.local/share/transkriptor`, les modèles, le paquet GPU et les données de l’accès à distance.
- Les métadonnées des PDF contiennent le titre et le nom du programme, mais aucun nom d’utilisateur.

## Technique

```mermaid
flowchart LR
    A["Audio / vidéo"] --> B["PyAV + FFmpeg<br/>16 kHz mono"]
    B --> C["Silero VAD<br/>passages parlés"]
    C --> D["Whisper<br/>faster-whisper / CTranslate2<br/>CPU int8 · GPU float16"]
    B --> E["Locuteurs<br/>pyannote + WeSpeaker<br/>sherpa-onnx"]
    D --> F["Attribution<br/>mot ↔ locuteur"]
    E --> F
    F --> G["TXT · PDF"]
```

| Partie | Réalisation |
|---|---|
| Interface | Qt 6 (PySide6), style natif de Windows 11, X11 et Wayland sous Linux, changement de langue sans redémarrage |
| Processus | la transcription tourne dans un processus séparé ; messages en lignes JSON ; la pause suspend le processus, l’annulation le termine |
| Lecture audio | PyAV avec une version allégée de FFmpeg compilée pour le projet ; les paquets défectueux sont ignorés |
| Reconnaissance vocale | faster-whisper 1.2 / CTranslate2 4.9, calcul par lots sur le GPU |
| Reconnaissance des locuteurs | sherpa-onnx 2.0 avec pyannote segmentation-3.0 et WeSpeaker ResNet34-LM, attribution mot par mot |
| Accès à distance | serveur HTTPS basé sur la bibliothèque standard de Python, certificat épinglé, association par code QR |
| Installation sous Windows | Python 3.12 embarqué, petit lanceur en C, NSIS ; compilation croisée sous Linux |
| Paquets Linux | Python 3.12 autonome, AppImage et .deb à partir des mêmes fichiers, construits dans un conteneur avec glibc 2.34 |

En détail (en allemand) : [docs/TECHNIK.md](docs/TECHNIK.md).

## Compiler depuis les sources

**Lancer sous Windows** (Python 3.12, 64 bits) :

```bat
install.bat     :: crée .venv et installe requirements.txt
start.bat       :: lance le programme
```

**Lancer sous Linux** (Python 3.12 ou plus récent) :

```bash
./install.sh    # crée .venv et installe requirements.txt
./start.sh      # lance le programme
```

**Construire le programme d’installation Windows** sous Linux, par exemple Ubuntu 24.04 :

```bash
sudo apt install nsis gcc-mingw-w64-x86-64 binutils-mingw-w64-x86-64 curl unzip git make nasm
pip install huggingface-hub pefile
installer/build_windows.sh       # -> dist/Transkriptor-v3.0.0-Setup.exe
python tools/check_windows_bundle.py build/windows/stage
```

**Construire les paquets Linux** (nécessite seulement Docker ou Podman) :

```bash
installer/build_linux.sh         # -> dist/*.AppImage et dist/*.deb
```

La première fois, FFmpeg est à chaque fois compilé lui aussi (environ 10 minutes avec deux cœurs).

**Tests** sous Linux, sans écran :

```bash
pip install -r requirements-dev.txt
python tools/make_test_media.py testmedia        # voix synthétiques en mp3, aac, mp4, mkv, webm
python tools/gui_smoke_test.py testmedia tiny    # interface avec une vraie transcription
python tools/remote_test.py                      # accès à distance vu de l’extérieur
python tools/linux_test.py transkriptor testmedia  # paquet Linux installé
```

## Structure du projet

```text
src/transkriptor/        programme
  app.py                 fenêtre principale, paramètres, premier démarrage
  runner.py              file d’attente, démarrage, pause et arrêt du processus de travail
  worker.py              processus de travail
  engine.py              lecture audio, Whisper, reconnaissance des locuteurs
  export.py              TXT et PDF
  gpu.py                 paquet GPU et test du GPU
  i18n.py                textes en 11 langues
  linux.py               Linux : démarrage, polices, menu des applications
  remote/                accès à distance : serveur HTTPS, association, réception, réglages Windows et Linux
installer/               compilation Windows et FFmpeg, script NSIS, lanceur
  linux/                 compilation Linux : conteneur, AppImage, .deb
tools/                   tests, captures d’écran, enregistrements de test
docs/                    description technique, accès à distance, images
licenses/                textes des licences des bibliothèques fournies
```

## Licence et composants tiers

Transkriptor est un logiciel libre sous [licence MIT](LICENSE). Les modèles, Qt, FFmpeg, les bibliothèques NVIDIA et les autres composants gardent
leurs propres licences, voir [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Le FFmpeg fourni est compilé sous LGPL, sans éléments GPL ; son code
source est joint à la version. Modifications : [CHANGELOG.md](CHANGELOG.md).

## Limites connues

- Le luxembourgeois reste plus difficile que l’allemand, le français et l’anglais. Quand un enregistrement change de langue, le modèle ZLS tire le
  texte vers le luxembourgeois.
- La reconnaissance des locuteurs est une estimation. Des paroles simultanées, de brèves interjections ou des voix proches peuvent être mal
  attribuées ; fixer le nombre de locuteurs aide.
- Dans le silence à la fin d’un enregistrement, Whisper invente parfois une phrase (« Merci. »).
- Les traductions de l’interface ont été créées avec une IA. Les corrections sont bienvenues (`src/transkriptor/i18n.py`).
- Non testé sous Windows 10.
- Linux : l’accélération GPU n’a pas encore été essayée avec une carte NVIDIA. Le test GPU intégré décide ; s’il échoue, le CPU fait le calcul.
- Linux : GNOME n’affiche l’icône dans la zone de notification qu’avec l’extension *AppIndicator* (fournie avec Ubuntu).
