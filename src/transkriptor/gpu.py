"""GPU-Unterstuetzung (NVIDIA CUDA) fuer CTranslate2 unter Windows und Linux.

CTranslate2 4.9 (CUDA 12.8) laedt unter Windows cuBLAS 12 und cuDNN 9 zur
Laufzeit (~1,3 GB Download), unter Linux nur cuBLAS 12 (~0,6 GB; die
Linux-Pakete von CTranslate2 sind ohne cuDNN gebaut). Die Bibliotheken werden
deshalb nicht mitgeliefert, sondern auf Wunsch aus den offiziellen
NVIDIA-Paketen auf PyPI geladen, per SHA-256 geprueft und in den Datenordner
entpackt.

Ob die GPU wirklich funktioniert, prueft ein eigener Prozess (--gpu-probe),
damit ein Absturz in nativen Bibliotheken nie das Hauptfenster trifft.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

from . import paths

PACK_VERSION = "cublas-12.9.2.10+cudnn-9.29.0.40" if paths.IS_WINDOWS else "cublas-12.9.2.10"

WINDOWS_PACKAGES = [
    {
        "name": "cuBLAS 12.9",
        "url": "https://files.pythonhosted.org/packages/20/e2/fc9a0e985249d873150276d5afb02e39a66817fedbf1a385724393e505ed/nvidia_cublas_cu12-12.9.2.10-py3-none-win_amd64.whl",
        "sha256": "623f43027d40d44ceadf0043f002bd25cf353e8f13ce90b9a87057019f560661",
        "prefix": "nvidia/cublas/bin/",
        "skip": ("nvblas",),
    },
    {
        "name": "cuDNN 9.29",
        "url": "https://files.pythonhosted.org/packages/3e/fe/ed733d2337cdde5af83f6520778c90d5fe6bd5e5cbca16e368e8392ae5f8/nvidia_cudnn_cu12-9.29.0.40-py3-none-win_amd64.whl",
        "sha256": "69e3b98a4307d9981cdb9503e252a9c7d1d760ded838b5728db98b714ba97088",
        "prefix": "nvidia/cudnn/bin/",
        "skip": (),
    },
]

LINUX_PACKAGES = [
    {
        "name": "cuBLAS 12.9",
        "url": "https://files.pythonhosted.org/packages/cb/c0/0a517bfe63ccd3b92eb254d264e28fca3c7cab75d07daea315250fb1bf73/nvidia_cublas_cu12-12.9.2.10-py3-none-manylinux_2_27_x86_64.whl",
        "sha256": "e4f53a8ca8c5d6e8c492d0d0a3d565ecb59a751b19cfdaa4f6da0ab2104c1702",
        "prefix": "nvidia/cublas/lib/",
        "skip": ("libnvblas",),
    },
]
# libcublas braucht libcublasLt, deshalb steht diese vorn
LINUX_LIBS = ("libcublasLt.so.12", "libcublas.so.12")

PACKAGES = WINDOWS_PACKAGES if paths.IS_WINDOWS else LINUX_PACKAGES
REQUIRED_DLLS = ("cublas64_12.dll", "cublasLt64_12.dll", "cudnn_ops64_9.dll", "cudnn_cnn64_9.dll") if paths.IS_WINDOWS else LINUX_LIBS


def _is_library(name: str) -> bool:
    return name.lower().endswith(".dll") if paths.IS_WINDOWS else ".so." in name


class Cancelled(Exception):
    pass


class HashMismatch(Exception):
    pass


def pack_dir() -> str:
    return paths.gpu_dir()


def pack_installed() -> bool:
    d = pack_dir()
    marker = os.path.join(d, "pack.json")
    if not os.path.isfile(marker):
        return False
    return all(os.path.isfile(os.path.join(d, name)) for name in REQUIRED_DLLS)


def probe_key() -> str:
    """Schluessel, der eine gespeicherte GPU-Pruefung ungueltig macht, sobald sich etwas aendert."""
    try:
        from importlib.metadata import version
        ct2 = version("ctranslate2")
    except Exception:
        ct2 = "?"
    return f"{ct2}|{PACK_VERSION if pack_installed() else 'system'}"


def setup_dll_path() -> None:
    """Macht die GPU-Bibliotheken fuer CTranslate2 auffindbar (vor dem Import aufrufen)."""
    if not pack_installed():
        return
    d = pack_dir()
    if not paths.IS_WINDOWS:
        import ctypes
        for name in LINUX_LIBS:  # CTranslate2 findet eine schon geladene Bibliothek ueber ihren Namen
            try:
                ctypes.CDLL(os.path.join(d, name), mode=ctypes.RTLD_GLOBAL)
            except OSError as exc:
                sys.stderr.write(f"{name}: {exc}\n")
        return
    os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
    try:
        os.add_dll_directory(d)
    except (AttributeError, OSError):
        pass


def install(progress, cancelled) -> None:
    """Laedt und entpackt das GPU-Paket.

    progress(text_key, name, done_bytes, total_bytes) meldet den Fortschritt,
    cancelled() -> bool erlaubt den Abbruch.
    """
    target = pack_dir()
    staging = target + ".new"
    shutil.rmtree(staging, ignore_errors=True)
    os.makedirs(staging, exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="transkriptor-gpu-", dir=paths.data_dir())
    try:
        for pkg in PACKAGES:
            wheel = os.path.join(tmp_dir, os.path.basename(pkg["url"]))
            _download(pkg, wheel, progress, cancelled)
            progress("gpu_extracting", pkg["name"], 0, 0)
            with zipfile.ZipFile(wheel) as zf:
                for info in zf.infolist():
                    name = info.filename
                    if not (name.startswith(pkg["prefix"]) and _is_library(name)):
                        continue
                    base = os.path.basename(name)
                    if any(base.lower().startswith(s) for s in pkg["skip"]):
                        continue
                    if cancelled():
                        raise Cancelled()
                    with zf.open(info) as src, open(os.path.join(staging, base), "wb") as dst:
                        shutil.copyfileobj(src, dst, 1 << 20)
            os.remove(wheel)
        with open(os.path.join(staging, "pack.json"), "w", encoding="utf-8") as fh:
            json.dump({"version": PACK_VERSION}, fh)
        shutil.rmtree(target, ignore_errors=True)
        os.replace(staging, target)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        shutil.rmtree(staging, ignore_errors=True)


def _download(pkg, dest, progress, cancelled) -> None:
    req = urllib.request.Request(pkg["url"], headers={"User-Agent": "Transkriptor"})
    digest = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as out:
        total = int(resp.headers.get("Content-Length") or 0)
        done = 0
        while True:
            if cancelled():
                raise Cancelled()
            chunk = resp.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)
            digest.update(chunk)
            done += len(chunk)
            progress("gpu_downloading", pkg["name"], done, total)
    if digest.hexdigest() != pkg["sha256"]:
        raise HashMismatch(pkg["name"])


def remove() -> None:
    shutil.rmtree(pack_dir(), ignore_errors=True)


def gpu_name() -> str:
    """Name der NVIDIA-Grafikkarte (ueber nvidia-smi, falls vorhanden)."""
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        out = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                             capture_output=True, text=True, timeout=10, creationflags=flags)
        name = out.stdout.strip().splitlines()[0].strip() if out.stdout.strip() else ""
        return name or "NVIDIA GPU"
    except Exception:
        return "NVIDIA GPU"


def probe_main() -> int:
    """Prueft in einem eigenen Prozess, ob Whisper auf der GPU laeuft. Ausgabe: eine JSON-Zeile."""
    def emit(**data):
        sys.stdout.write("@@" + json.dumps(data, ensure_ascii=False) + "\n")
        sys.stdout.flush()

    try:
        setup_dll_path()
        import numpy as np
        import ctranslate2
        if ctranslate2.get_cuda_device_count() < 1:
            emit(ok=False, error="no CUDA device")
            return 0
        from .engine import ensure_model, load_whisper
        model_path = ensure_model("tiny", paths.models_dir(), lambda f: None)
        model = load_whisper(model_path, "cuda", "float16", 0)
        rng = np.random.default_rng(0)
        audio = (rng.standard_normal(16000 * 3) * 0.01).astype("float32")
        segments, _ = model.transcribe(audio, language="en", beam_size=1, vad_filter=False)
        list(segments)  # erzwingt Encoder (Windows: cuDNN) und Decoder (cuBLAS)
        emit(ok=True, name=gpu_name(), key=probe_key())
        return 0
    except Exception as exc:  # pragma: no cover - haengt von Hardware ab
        emit(ok=False, error=f"{type(exc).__name__}: {exc}"[:300], key=probe_key())
        return 0
