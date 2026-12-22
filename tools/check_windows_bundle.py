"""Statische Pruefung des Windows-Pakets (build/windows/stage).

Fuer jede .exe/.dll/.pyd wird geprueft, ob alle importierten DLLs im Paket oder als
Windows-Systembibliothek vorhanden sind. Ausserdem: Architektur (x64), ._pth-Datei,
Pflichtdateien und benoetigte Python-Module.

Aufruf:  python tools/check_windows_bundle.py build/windows/stage
Benoetigt: pip install pefile
"""

import os
import sys
import zipfile

import pefile

SYSTEM_DLLS = {
    "kernel32.dll", "user32.dll", "gdi32.dll", "advapi32.dll", "shell32.dll", "ole32.dll",
    "oleaut32.dll", "ws2_32.dll", "crypt32.dll", "bcrypt.dll", "dwmapi.dll", "uxtheme.dll",
    "imm32.dll", "winmm.dll", "version.dll", "setupapi.dll", "dbghelp.dll", "dxgi.dll",
    "d3d11.dll", "d3d12.dll", "d3d9.dll", "shcore.dll", "comdlg32.dll", "netapi32.dll",
    "userenv.dll", "wtsapi32.dll", "authz.dll", "mpr.dll", "ucrtbase.dll", "ntdll.dll",
    "shlwapi.dll", "dhcpcsvc.dll", "rpcrt4.dll", "secur32.dll", "iphlpapi.dll", "winhttp.dll", "wininet.dll",
    "dwrite.dll", "d2d1.dll", "comctl32.dll", "winspool.drv", "opengl32.dll", "msvcrt.dll",
    "mfplat.dll", "mf.dll", "mfreadwrite.dll", "mfuuid.dll", "strmiids.dll", "propsys.dll",
    "cfgmgr32.dll", "powrprof.dll", "wintrust.dll", "imagehlp.dll", "psapi.dll", "dnsapi.dll",
    "normaliz.dll", "msi.dll", "cabinet.dll", "wldap32.dll", "ncrypt.dll", "credui.dll",
    "dcomp.dll", "dxva2.dll", "evr.dll", "mscms.dll", "msimg32.dll", "usp10.dll", "uiautomationcore.dll",
    "hid.dll", "winusb.dll", "wsock32.dll", "dxcore.dll", "d3dcompiler_47.dll", "kernelbase.dll",
    # ebenfalls Teil von Windows 10/11 (System32)
    "bcryptprimitives.dll", "combase.dll", "pdh.dll", "avicap32.dll", "icuuc.dll", "icuin.dll", "icu.dll",
}
REQUIRED = ["Transkriptor.exe", "python/python.exe", "python/pythonw.exe", "python/python312.dll",
            "python/python312.zip", "python/python312._pth", "app/transkriptor/__main__.py",
            "models/diarization/segmentation.onnx", "models/diarization/embedding.onnx",
            "python/msvcp140.dll", "python/vcruntime140.dll", "python/vcruntime140_1.dll"]
PACKAGES = ["transkriptor", "faster_whisper", "ctranslate2", "av", "onnxruntime", "numpy",
            "huggingface_hub", "tokenizers", "sherpa_onnx", "PySide6", "shiboken6", "tqdm", "cryptography", "segno"]
STDLIB = ["json", "urllib/request.py", "hashlib.py", "zipfile/__init__.py", "tempfile.py",
          "subprocess.py", "ctypes/__init__.py", "ssl.py", "html/__init__.py", "dataclasses.py",
          "importlib/metadata/__init__.py", "sqlite3/__init__.py", "concurrent/futures/__init__.py"]


def main(stage: str) -> int:
    problems = []
    for rel in REQUIRED:
        if not os.path.exists(os.path.join(stage, rel)):
            problems.append(f"fehlt: {rel}")
    pth = open(os.path.join(stage, "python", "python312._pth"), encoding="utf-8").read().split()
    for entry in ("python312.zip", ".", "Lib\\site-packages", "..\\app", "site"):
        if entry not in pth:
            problems.append(f"._pth ohne Eintrag {entry}")

    site = os.path.join(stage, "python", "Lib", "site-packages")
    for pkg in PACKAGES:
        base = os.path.join(stage, "app") if pkg == "transkriptor" else site
        if not os.path.isfile(os.path.join(base, pkg, "__init__.py")):
            problems.append(f"Python-Paket fehlt: {pkg}")
    with zipfile.ZipFile(os.path.join(stage, "python", "python312.zip")) as z:
        names = set(z.namelist())
    for mod in STDLIB:
        cand = {mod, mod + ".pyc", mod.replace(".py", ".pyc"), mod + "/__init__.pyc"}
        if not any(c in names for c in cand):
            problems.append(f"Standardbibliothek ohne {mod}")

    # DLL-Suchorte: eigener Ordner, python-Ordner (App-Ordner/AddDllDirectory),
    # Installationsordner und die Ordner, die Pakete per os.add_dll_directory eintragen
    extra_dirs = [os.path.join(stage, "python"), stage,
                  os.path.join(site, "PySide6"), os.path.join(site, "shiboken6"),
                  os.path.join(site, "numpy.libs"), os.path.join(site, "av.libs"),
                  os.path.join(site, "ctranslate2"), os.path.join(site, "sherpa_onnx", "lib"),
                  os.path.join(site, "onnxruntime", "capi")]
    available = {}
    for d in extra_dirs:
        if os.path.isdir(d):
            for f in os.listdir(d):
                available.setdefault(f.lower(), d)
    pe_count, non_x64 = 0, []
    for root, _, files in os.walk(stage):
        local = {f.lower() for f in files}
        for f in files:
            if not f.lower().endswith((".exe", ".dll", ".pyd")):
                continue
            path = os.path.join(root, f)
            try:
                pe = pefile.PE(path, fast_load=True)
                pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_IMPORT"]])
            except pefile.PEFormatError:
                continue
            pe_count += 1
            if pe.FILE_HEADER.Machine != 0x8664:
                non_x64.append(os.path.relpath(path, stage))
            for entry in getattr(pe, "DIRECTORY_ENTRY_IMPORT", []):
                dll = entry.dll.decode("ascii", "replace").lower()
                if dll in local or dll in available or dll in SYSTEM_DLLS \
                        or dll.startswith(("api-ms-win-", "ext-ms-")):
                    continue
                if dll == "python3.dll" or dll == "python312.dll":
                    continue
                problems.append(f"{os.path.relpath(path, stage)} braucht {dll} (nicht gefunden)")
            pe.close()
    if non_x64:
        problems.append("keine x64-Dateien: " + ", ".join(non_x64[:5]))
    print(f"PE-Dateien geprueft: {pe_count}")
    if problems:
        print("PROBLEME:")
        for p in problems:
            print("  -", p)
        return 1
    print("OK: alle Abhaengigkeiten aufloesbar, alle Pflichtdateien vorhanden.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "build/windows/stage"))
