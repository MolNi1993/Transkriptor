"""Benutzeroberflaeche (PySide6): Hauptfenster, Einstellungen, Steuerung des Arbeitsprozesses."""

import json
import os
import sys
import time

from PySide6.QtCore import QEvent, QObject, QProcess, QProcessEnvironment, Qt, QThread, QUrl, Signal
from PySide6.QtGui import QAction, QDesktopServices, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QCheckBox, QComboBox, QDialog, QFileDialog,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QRadioButton, QStyle,
    QToolButton, QVBoxLayout, QWidget,
)

from . import APP_DISPLAY_NAME, APP_USER_MODEL_ID, __version__, engine, gpu, i18n, paths
from . import settings as settings_store
from .i18n import tr

REC_LANGUAGES = ["auto", "de", "fr", "en", "lb"]
DEVICES = ["auto", "cuda", "cpu"]
FORMATS = ["txt", "pdf", "both"]
SPEAKER_CHOICES = [0, 2, 3, 4, 5, 6, 7, 8, 9, 10]
MODEL_HINT_KEYS = {"tiny": "model_tiny", "base": "model_base", "small": "model_small",
                   "medium": "model_medium", "large-v3": "model_large_v3",
                   "large-v3-turbo": "model_large_v3_turbo", "lb-zls": "model_lb_zls"}


def resolve(key, args=None):
    """Uebersetzt eine Meldung des Arbeitsprozesses (verschachtelte Schluessel erlaubt)."""
    def conv(value):
        if isinstance(value, dict) and "key" in value:
            return resolve(value["key"], value.get("args"))
        if isinstance(value, float):
            return i18n.fmt_number(value, 1)
        return value
    return tr(key, **{k: conv(v) for k, v in (args or {}).items()})


def fmt_size(mb: int) -> str:
    if mb >= 1000:
        return f"{i18n.fmt_number(mb / 1000, 1)} GB"
    return f"{mb} MB"


def app_icon() -> QIcon:
    for name in ("icon.ico", "icon.png"):
        path = os.path.join(paths.assets_dir(), name)
        if os.path.exists(path):
            return QIcon(path)
    return QIcon()


def message(parent, kind, title, text, buttons=("ok",)):
    """Meldungsfenster mit uebersetzten Schaltflaechen. Gibt den Schluessel der Antwort zurueck."""
    box = QMessageBox(parent)
    box.setIcon(kind)
    box.setWindowTitle(title)
    box.setText(text)
    mapping = {}
    roles = {"ok": QMessageBox.ButtonRole.AcceptRole, "yes": QMessageBox.ButtonRole.YesRole,
             "no": QMessageBox.ButtonRole.NoRole, "close": QMessageBox.ButtonRole.RejectRole}
    for key in buttons:
        btn = box.addButton(tr("btn_" + key), roles[key])
        mapping[btn] = key
    box.exec()
    return mapping.get(box.clickedButton(), buttons[-1])


def gpu_ready(cfg) -> bool:
    probe = cfg.get("gpu_probe") or {}
    return bool(probe.get("ok")) and probe.get("key") == gpu.probe_key()


def subprocess_environment() -> QProcessEnvironment:
    env = QProcessEnvironment.systemEnvironment()
    env.insert("PYTHONUTF8", "1")
    env.insert("PYTHONIOENCODING", "utf-8")
    src = paths.source_root_for_pythonpath()
    old = env.value("PYTHONPATH", "")
    env.insert("PYTHONPATH", src + (os.pathsep + old if old else ""))
    return env


class JsonLineProcess(QObject):
    """QProcess-Huelle: liest '@@{json}'-Zeilen von stdout, sammelt stderr fuer Fehlerberichte."""

    message = Signal(dict)
    finished = Signal(int, bool)  # exit_code, crashed

    def __init__(self, parent=None):
        super().__init__(parent)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.ProcessChannelMode.SeparateChannels)
        self.proc.setProcessEnvironment(subprocess_environment())
        self.proc.readyReadStandardOutput.connect(self._stdout)
        self.proc.readyReadStandardError.connect(self._stderr)
        self.proc.finished.connect(self._finished)
        self.proc.errorOccurred.connect(self._error)
        self._buf = b""
        self.err_tail = b""
        self._done = False

    def start(self, args):
        self.proc.start(paths.python_for_subprocess(), ["-X", "utf8", "-m", "transkriptor"] + args)

    def running(self) -> bool:
        return self.proc.state() != QProcess.ProcessState.NotRunning

    def kill(self):
        if self.running():
            self.proc.kill()

    def _stdout(self):
        self._buf += bytes(self.proc.readAllStandardOutput())
        while b"\n" in self._buf:
            line, _, self._buf = self._buf.partition(b"\n")
            line = line.strip()
            if line.startswith(b"@@"):
                try:
                    self.message.emit(json.loads(line[2:].decode("utf-8", "replace")))
                except ValueError:
                    pass

    def _stderr(self):
        self.err_tail = (self.err_tail + bytes(self.proc.readAllStandardError()))[-20000:]

    def _finished(self, code, status):
        if self._done:
            return
        self._done = True
        self._stdout()
        self.finished.emit(int(code), status == QProcess.ExitStatus.CrashExit)

    def _error(self, err):
        if err == QProcess.ProcessError.FailedToStart and not self._done:
            self._done = True
            self.err_tail += f"failed to start: {paths.python_for_subprocess()}".encode()
            self.finished.emit(-1, True)

    def stderr_lines(self, n=12):
        text = self.err_tail.decode("utf-8", "replace")
        lines = [ln for ln in text.splitlines() if ln.strip() and "unauthenticated requests" not in ln]
        return lines[-n:]


# =========================================================================== GPU-Paket
class GpuInstaller(QObject):
    progress = Signal(str, str, int, int)   # text_key, name, done_mb, total_mb
    done = Signal(bool, str)                # ok, error_kind_or_text

    def __init__(self):
        super().__init__()
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            gpu.install(lambda k, n, d, t: self.progress.emit(k, n, d >> 20, t >> 20),
                        lambda: self._cancel)
            self.done.emit(True, "")
        except gpu.Cancelled:
            self.done.emit(False, "cancelled")
        except gpu.HashMismatch:
            self.done.emit(False, "hash")
        except Exception as exc:
            self.done.emit(False, f"{type(exc).__name__}: {exc}"[:300])


# =========================================================================== Einstellungen
class SettingsDialog(QDialog):
    def __init__(self, main):
        super().__init__(main)
        self.main = main
        self.setWindowIcon(app_icon())
        self.setMinimumWidth(560)
        self._thread = None
        self._installer = None
        self._probe = None

        layout = QVBoxLayout(self)

        # --- Sprache der Benutzeroberflaeche (standardmaessig eingeklappt)
        self.grp_lang = QGroupBox()
        lang_layout = QVBoxLayout(self.grp_lang)
        self.lang_toggle = QToolButton()
        self.lang_toggle.setCheckable(True)
        self.lang_toggle.setChecked(False)
        self.lang_toggle.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        self.lang_toggle.setAutoRaise(True)
        self.lang_toggle.setStyleSheet("QToolButton { font-weight: 600; padding: 4px; }")
        self.lang_toggle.toggled.connect(self._toggle_languages)
        lang_layout.addWidget(self.lang_toggle)
        self.lang_body = QWidget()
        body = QVBoxLayout(self.lang_body)
        body.setContentsMargins(24, 0, 0, 0)
        self.lang_group = QButtonGroup(self)
        self.lang_buttons = {}
        for code in i18n.available_codes():
            rb = QRadioButton()
            rb.setProperty("lang", code)
            self.lang_group.addButton(rb)
            self.lang_buttons[code] = rb
            body.addWidget(rb)
        self.lang_group.buttonClicked.connect(self._language_clicked)
        self.lang_hint = QLabel()
        self.lang_hint.setWordWrap(True)
        body.addWidget(self.lang_hint)
        self.lang_body.setVisible(False)
        lang_layout.addWidget(self.lang_body)
        layout.addWidget(self.grp_lang)

        # --- GPU
        self.grp_gpu = QGroupBox()
        g = QVBoxLayout(self.grp_gpu)
        self.gpu_info = QLabel()
        self.gpu_info.setWordWrap(True)
        self.gpu_status = QLabel()
        self.gpu_status.setWordWrap(True)
        g.addWidget(self.gpu_info)
        g.addWidget(self.gpu_status)
        row = QHBoxLayout()
        self.btn_gpu_install = QPushButton()
        self.btn_gpu_test = QPushButton()
        self.btn_gpu_remove = QPushButton()
        self.btn_gpu_cancel = QPushButton()
        for b in (self.btn_gpu_install, self.btn_gpu_test, self.btn_gpu_remove, self.btn_gpu_cancel):
            row.addWidget(b)
        row.addStretch(1)
        g.addLayout(row)
        self.gpu_progress = QProgressBar()
        self.gpu_progress.setVisible(False)
        self.gpu_progress_label = QLabel()
        self.gpu_progress_label.setVisible(False)
        g.addWidget(self.gpu_progress)
        g.addWidget(self.gpu_progress_label)
        self.btn_gpu_install.clicked.connect(self._gpu_install)
        self.btn_gpu_test.clicked.connect(self._gpu_test)
        self.btn_gpu_remove.clicked.connect(self._gpu_remove)
        self.btn_gpu_cancel.clicked.connect(self._gpu_cancel)
        self.btn_gpu_cancel.setVisible(False)
        if not paths.IS_WINDOWS:  # das GPU-Paket gibt es nur fuer Windows
            self.btn_gpu_install.setVisible(False)
            self.btn_gpu_remove.setVisible(False)
        layout.addWidget(self.grp_gpu)

        # --- Speicherort
        self.grp_storage = QGroupBox()
        s = QVBoxLayout(self.grp_storage)
        self.storage_hint = QLabel()
        self.storage_hint.setWordWrap(True)
        self.storage_path = QLabel(paths.models_dir())
        self.storage_path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.storage_path.setWordWrap(True)
        self.btn_open_models = QPushButton()
        self.btn_open_models.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(paths.models_dir())))
        s.addWidget(self.storage_hint)
        s.addWidget(self.storage_path)
        r2 = QHBoxLayout()
        r2.addWidget(self.btn_open_models)
        r2.addStretch(1)
        s.addLayout(r2)
        layout.addWidget(self.grp_storage)

        bottom = QHBoxLayout()
        bottom.addStretch(1)
        self.btn_close = QPushButton()
        self.btn_close.clicked.connect(self.close)
        bottom.addWidget(self.btn_close)
        layout.addLayout(bottom)

        self.retranslate()

    # ---- Sprache
    def _toggle_languages(self, expanded):
        self.lang_body.setVisible(expanded)
        self._update_arrow()
        self._fit()

    def _fit(self):
        """Passt die Hoehe an umbrochene Texte an (sonst werden lange Uebersetzungen abgeschnitten)."""
        lay = self.layout()
        lay.activate()
        width = max(self.width(), self.minimumWidth())
        height = lay.totalHeightForWidth(width) if lay.hasHeightForWidth() else lay.totalSizeHint().height()
        height = max(height, lay.totalMinimumSize().height())
        self.setMinimumHeight(height)
        self.resize(width, height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        lay = self.layout()
        if lay is not None and lay.hasHeightForWidth():
            needed = lay.totalHeightForWidth(event.size().width())
            if needed != self.minimumHeight():
                self.setMinimumHeight(needed)

    def _update_arrow(self):
        if self.lang_toggle.isChecked():
            self.lang_toggle.setArrowType(Qt.ArrowType.DownArrow)
        else:
            rtl = QApplication.layoutDirection() == Qt.LayoutDirection.RightToLeft
            self.lang_toggle.setArrowType(Qt.ArrowType.LeftArrow if rtl else Qt.ArrowType.RightArrow)

    def _language_clicked(self, button):
        self.main.change_language(button.property("lang"))

    def retranslate(self):
        cur = i18n.get_language()
        self.setWindowTitle(f"{tr('settings_title')} – {APP_DISPLAY_NAME}")
        self.grp_lang.setTitle(tr("set_ui_lang"))
        self.lang_toggle.setText(tr("set_ui_lang_current", lang=i18n.native_name(cur)))
        for code, rb in self.lang_buttons.items():
            rb.setText(i18n.picker_label(code))
            rb.setChecked(code == cur)
        self.lang_hint.setText(tr("set_ui_lang_hint"))
        self._update_arrow()
        self.grp_gpu.setTitle(tr("set_gpu"))
        self.gpu_info.setText(tr("set_gpu_info"))
        self.btn_gpu_install.setText(tr("btn_gpu_install"))
        self.btn_gpu_test.setText(tr("btn_gpu_test"))
        self.btn_gpu_remove.setText(tr("btn_gpu_remove"))
        self.btn_gpu_cancel.setText(tr("btn_cancel"))
        self.grp_storage.setTitle(tr("set_storage"))
        self.storage_hint.setText(tr("set_storage_hint"))
        self.btn_open_models.setText(tr("btn_open_folder"))
        self.btn_close.setText(tr("btn_close"))
        self._refresh_gpu()
        self._fit()

    # ---- GPU
    def _busy(self) -> bool:
        return self._thread is not None or self._probe is not None

    def _refresh_gpu(self):
        cfg = self.main.cfg
        probe = cfg.get("gpu_probe") or {}
        if gpu_ready(cfg):
            text = tr("gpu_state_ready", name=probe.get("name", "GPU"))
        elif probe.get("key") == gpu.probe_key() and probe.get("error"):
            text = tr("gpu_state_failed", error=probe.get("error"))
        elif gpu.pack_installed():
            text = tr("gpu_state_untested")
        else:
            text = tr("gpu_state_none")
        self.gpu_status.setText(text)
        busy = self._busy()
        self.btn_gpu_install.setEnabled(not busy and not gpu.pack_installed())
        self.btn_gpu_remove.setEnabled(not busy and gpu.pack_installed())
        self.btn_gpu_test.setEnabled(not busy and not self.main.is_running())

    def _gpu_install(self):
        self.gpu_progress.setVisible(True)
        self.gpu_progress_label.setVisible(True)
        self.gpu_progress.setRange(0, 0)
        self.btn_gpu_cancel.setVisible(True)
        self._thread = QThread(self)
        self._installer = GpuInstaller()
        self._installer.moveToThread(self._thread)
        self._thread.started.connect(self._installer.run)
        self._installer.progress.connect(self._gpu_progress)
        self._installer.done.connect(self._gpu_installed)
        self._thread.start()
        self._refresh_gpu()

    def _gpu_progress(self, key, name, done, total):
        if key == "gpu_downloading" and total:
            self.gpu_progress.setRange(0, total)
            self.gpu_progress.setValue(done)
            self.gpu_progress_label.setText(tr(key, name=name, done=done, total=total))
        else:
            self.gpu_progress.setRange(0, 0)
            self.gpu_progress_label.setText(tr(key, name=name))

    def _gpu_cancel(self):
        if self._installer:
            self._installer.cancel()

    def _gpu_installed(self, ok, err):
        self._thread.quit()
        self._thread.wait()
        self._thread = None
        self._installer = None
        self.btn_gpu_cancel.setVisible(False)
        self.gpu_progress.setVisible(False)
        if ok:
            self.gpu_progress_label.setText(tr("gpu_install_done"))
            self.main.cfg["gpu_probe"] = {}
            settings_store.save(self.main.cfg)
            self._refresh_gpu()
            self._gpu_test()
            return
        self.gpu_progress_label.setText(
            tr("gpu_cancelled") if err == "cancelled" else tr("gpu_bad_hash") if err == "hash" else err)
        self._refresh_gpu()

    def _gpu_remove(self):
        gpu.remove()
        self.main.cfg["gpu_probe"] = {}
        settings_store.save(self.main.cfg)
        self.gpu_progress_label.setVisible(False)
        self._refresh_gpu()

    def _gpu_test(self):
        if self._probe is not None:
            return
        self.gpu_progress.setVisible(True)
        self.gpu_progress.setRange(0, 0)
        self.gpu_progress_label.setVisible(True)
        self.gpu_progress_label.setText(tr("gpu_testing"))
        self._probe_result = None
        self._probe = JsonLineProcess(self)
        self._probe.message.connect(lambda m: setattr(self, "_probe_result", m))
        self._probe.finished.connect(self._gpu_tested)
        self._probe.start(["--gpu-probe"])
        self._refresh_gpu()

    def _gpu_tested(self, code, crashed):
        result = self._probe_result or {}
        if not result:
            tail = " | ".join(self._probe.stderr_lines(3)) or f"exit code {code}"
            result = {"ok": False, "error": tail[:300], "key": gpu.probe_key()}
        self._probe = None
        self.main.cfg["gpu_probe"] = {k: result.get(k) for k in ("ok", "name", "error", "key")}
        settings_store.save(self.main.cfg)
        self.gpu_progress.setVisible(False)
        self.gpu_progress_label.setVisible(False)
        self._refresh_gpu()

    def shutdown(self):
        """Beim Beenden des Programms: laufenden Download abbrechen, GPU-Pruefung beenden."""
        if self._installer is not None:
            self._installer.cancel()
        if self._thread is not None:
            self._thread.quit()
            self._thread.wait(15000)
        if self._probe is not None:
            self._probe.kill()
            self._probe.proc.waitForFinished(3000)


# =========================================================================== Hauptfenster
class MainWindow(QMainWindow):
    def __init__(self, cfg):
        super().__init__()
        self.cfg = cfg
        self.worker = None
        self.settings_dialog = None
        self._status = ("status_ready", {})
        self._outputs = []
        self._failed = 0
        self._cancelled = False
        self._got_done = False
        self._device = "cpu"
        self._fatal = ""
        self._job_path = ""
        self.setWindowIcon(app_icon())
        self.setAcceptDrops(True)
        self.setMinimumSize(780, 720)
        self._build()
        self._apply_cfg()
        self.retranslate()
        geo = cfg.get("window_geometry")
        if geo:
            try:
                self.restoreGeometry(bytes.fromhex(geo))
            except ValueError:
                pass

    # ---------------------------------------------------------------- Aufbau
    def _build(self):
        central = QWidget()
        root = QVBoxLayout(central)

        # 1. Dateien
        self.grp_files = QGroupBox()
        f = QVBoxLayout(self.grp_files)
        self.lbl_hint = QLabel()
        self.lbl_hint.setWordWrap(True)
        f.addWidget(self.lbl_hint)
        self.lst = QListWidget()
        self.lst.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.lst.setMinimumHeight(90)
        self.lst.setMaximumHeight(170)
        f.addWidget(self.lst)
        row = QHBoxLayout()
        self.btn_add = QPushButton()
        self.btn_remove = QPushButton()
        self.btn_clear = QPushButton()
        self.lbl_count = QLabel()
        for w in (self.btn_add, self.btn_remove, self.btn_clear):
            row.addWidget(w)
        row.addStretch(1)
        row.addWidget(self.lbl_count)
        f.addLayout(row)
        self.btn_add.clicked.connect(self.choose_files)
        self.btn_remove.clicked.connect(self.remove_selected)
        self.btn_clear.clicked.connect(self.clear_files)
        root.addWidget(self.grp_files, 2)

        # 2. Optionen
        self.grp_options = QGroupBox()
        grid = QGridLayout(self.grp_options)
        self.lbl_rec_lang, self.cmb_lang = QLabel(), QComboBox()
        self.lbl_device, self.cmb_device = QLabel(), QComboBox()
        self.lbl_model, self.cmb_model = QLabel(), QComboBox()
        self.lbl_format, self.cmb_format = QLabel(), QComboBox()
        self.lbl_speakers, self.cmb_speakers = QLabel(), QComboBox()
        self.chk_ts, self.chk_diar = QCheckBox(), QCheckBox()
        grid.addWidget(self.lbl_rec_lang, 0, 0)
        grid.addWidget(self.cmb_lang, 0, 1)
        grid.addWidget(self.lbl_device, 0, 2)
        grid.addWidget(self.cmb_device, 0, 3)
        grid.addWidget(self.lbl_model, 1, 0)
        grid.addWidget(self.cmb_model, 1, 1, 1, 3)
        grid.addWidget(self.lbl_format, 2, 0)
        grid.addWidget(self.cmb_format, 2, 1)
        grid.addWidget(self.lbl_speakers, 2, 2)
        grid.addWidget(self.cmb_speakers, 2, 3)
        grid.addWidget(self.chk_ts, 3, 1)
        grid.addWidget(self.chk_diar, 3, 2, 1, 2)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(3, 1)
        self.chk_diar.toggled.connect(lambda on: self.cmb_speakers.setEnabled(on))
        self.cmb_lang.currentIndexChanged.connect(self._rec_language_changed)
        self.cmb_model.currentIndexChanged.connect(self._model_changed)
        root.addWidget(self.grp_options)

        # 3. Zielordner
        self.grp_output = QGroupBox()
        o = QHBoxLayout(self.grp_output)
        self.ed_out = QLineEdit()
        self.btn_browse = QPushButton()
        self.btn_browse.clicked.connect(self.choose_output)
        o.addWidget(self.ed_out, 1)
        o.addWidget(self.btn_browse)
        root.addWidget(self.grp_output)

        # Steuerung
        ctl = QHBoxLayout()
        self.btn_start = QPushButton()
        self.btn_start.setDefault(True)
        self.btn_start.setStyleSheet("QPushButton { font-weight: 600; padding: 6px 16px; }")
        self.btn_cancel = QPushButton()
        self.btn_cancel.setEnabled(False)
        self.btn_open = QPushButton()
        self.btn_open.setEnabled(False)
        self.btn_start.clicked.connect(self.start)
        self.btn_cancel.clicked.connect(self.cancel)
        self.btn_open.clicked.connect(self.open_output)
        ctl.addWidget(self.btn_start)
        ctl.addWidget(self.btn_cancel)
        ctl.addStretch(1)
        ctl.addWidget(self.btn_open)
        root.addLayout(ctl)
        self.progress = QProgressBar()
        self.progress.setRange(0, 1000)
        self.progress.setTextVisible(False)
        root.addWidget(self.progress)
        self.lbl_status = QLabel()
        root.addWidget(self.lbl_status)

        # Protokoll
        self.grp_log = QGroupBox()
        lg = QVBoxLayout(self.grp_log)
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(5000)
        self.log_view.setMinimumHeight(140)
        lg.addWidget(self.log_view)
        root.addWidget(self.grp_log, 3)
        self.setCentralWidget(central)

        # Menues
        mb = self.menuBar()
        self.menu_file = mb.addMenu("")
        self.act_add = QAction(self)
        self.act_add.setShortcut(QKeySequence.StandardKey.Open)
        self.act_add.triggered.connect(self.choose_files)
        self.act_quit = QAction(self)
        self.act_quit.setShortcut(QKeySequence.StandardKey.Quit)
        self.act_quit.triggered.connect(self.close)
        self.menu_file.addAction(self.act_add)
        self.menu_file.addSeparator()
        self.menu_file.addAction(self.act_quit)
        self.menu_settings = mb.addMenu("")
        self.act_settings = QAction(self)
        self.act_settings.setShortcut(QKeySequence("Ctrl+,"))
        self.act_settings.triggered.connect(self.open_settings)
        self.menu_settings.addAction(self.act_settings)
        self.menu_help = mb.addMenu("")
        self.act_about = QAction(self)
        self.act_about.triggered.connect(self.about)
        self.menu_help.addAction(self.act_about)
        self.lst.installEventFilter(self)

    def eventFilter(self, obj, event):
        if obj is self.lst and event.type() == QEvent.Type.KeyPress and event.key() == Qt.Key.Key_Delete:
            self.remove_selected()
            return True
        return super().eventFilter(obj, event)

    # ---------------------------------------------------------------- Texte
    @staticmethod
    def _fill(combo, items, current):
        combo.blockSignals(True)
        combo.clear()
        for data, text in items:
            combo.addItem(text, data)
        idx = combo.findData(current)
        combo.setCurrentIndex(idx if idx >= 0 else 0)
        combo.blockSignals(False)

    def retranslate(self):
        self.setWindowTitle(APP_DISPLAY_NAME)
        self.menu_file.setTitle(tr("menu_file"))
        self.act_add.setText(tr("menu_add_files"))
        self.act_quit.setText(tr("menu_quit"))
        self.menu_settings.setTitle(tr("menu_settings"))
        self.act_settings.setText(tr("menu_open_settings"))
        self.menu_help.setTitle(tr("menu_help"))
        self.act_about.setText(tr("menu_about"))
        self.grp_files.setTitle(tr("grp_files"))
        self.lbl_hint.setText(tr("files_hint"))
        self.btn_add.setText(tr("btn_add"))
        self.btn_remove.setText(tr("btn_remove"))
        self.btn_clear.setText(tr("btn_clear"))
        self.grp_options.setTitle(tr("grp_options"))
        self.lbl_rec_lang.setText(tr("lbl_rec_lang"))
        self.lbl_model.setText(tr("lbl_model"))
        self.lbl_device.setText(tr("lbl_device"))
        self.lbl_format.setText(tr("lbl_format"))
        self.lbl_speakers.setText(tr("lbl_num_speakers"))
        self.chk_ts.setText(tr("lbl_timestamps"))
        self.chk_diar.setText(tr("lbl_diarize"))
        self._fill(self.cmb_lang, [(c, tr("lang_" + c)) for c in REC_LANGUAGES], self.cmb_lang.currentData() or self.cfg["rec_language"])
        models = [(m, f"{engine.model_label(m)} – {tr(MODEL_HINT_KEYS[m])} · {fmt_size(engine.MODEL_SIZES_MB[m])}")
                  for m in engine.MODEL_ORDER]
        self._fill(self.cmb_model, models, self.cmb_model.currentData() or self.cfg["model"])
        self._fill(self.cmb_device, [("auto", tr("dev_auto")), ("cuda", tr("dev_gpu")), ("cpu", tr("dev_cpu"))],
                   self.cmb_device.currentData() or self.cfg["device"])
        self._fill(self.cmb_format, [("txt", tr("fmt_txt")), ("pdf", tr("fmt_pdf")), ("both", tr("fmt_both"))],
                   self.cmb_format.currentData() or self.cfg["out_format"])
        current_spk = self.cmb_speakers.currentData()
        self._fill(self.cmb_speakers, [(n, tr("opt_auto") if n == 0 else str(n)) for n in SPEAKER_CHOICES],
                   current_spk if current_spk is not None else self.cfg["num_speakers"])
        self.grp_output.setTitle(tr("grp_output"))
        self.ed_out.setPlaceholderText(tr("out_placeholder"))
        self.btn_browse.setText(tr("btn_browse"))
        self.btn_start.setText(tr("btn_start"))
        self.btn_cancel.setText(tr("btn_cancel"))
        self.btn_open.setText(tr("btn_open_output"))
        self.grp_log.setTitle(tr("grp_log"))
        self._update_count()
        self.lbl_status.setText(resolve(*self._status))
        if self.settings_dialog is not None:
            self.settings_dialog.retranslate()

    def _apply_cfg(self):
        c = self.cfg
        self.chk_ts.setChecked(bool(c["timestamps"]))
        self.chk_diar.setChecked(bool(c["diarize"]))
        self.cmb_speakers.setEnabled(bool(c["diarize"]))
        self.ed_out.setText(c.get("out_dir") or "")

    def change_language(self, code):
        code = i18n.set_language(code)
        QApplication.setLayoutDirection(
            Qt.LayoutDirection.RightToLeft if i18n.is_rtl(code) else Qt.LayoutDirection.LeftToRight)
        self.cfg["ui_language"] = code
        settings_store.save(self.cfg)
        self.retranslate()

    # ---------------------------------------------------------------- Modell/Sprache koppeln
    def _rec_language_changed(self, _):
        lang, model = self.cmb_lang.currentData(), self.cmb_model.currentData()
        if lang == "lb" and model != "lb-zls":
            self._select(self.cmb_model, "lb-zls")
        elif lang != "lb" and model == "lb-zls":
            self._select(self.cmb_model, "large-v3")

    def _model_changed(self, _):
        if self.cmb_model.currentData() == "lb-zls" and self.cmb_lang.currentData() != "lb":
            self._select(self.cmb_lang, "lb")

    @staticmethod
    def _select(combo, data):
        idx = combo.findData(data)
        if idx >= 0:
            combo.blockSignals(True)
            combo.setCurrentIndex(idx)
            combo.blockSignals(False)

    # ---------------------------------------------------------------- Dateien
    def _update_count(self):
        self.lbl_count.setText(tr("files_count", n=self.lst.count()))

    def file_paths(self):
        return [self.lst.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.lst.count())]

    def add_paths(self, items):
        existing = set(self.file_paths())
        expanded = []
        for p in items:
            if os.path.isdir(p):
                for base, _, names in os.walk(p):
                    expanded += [os.path.join(base, n) for n in sorted(names)]
            else:
                expanded.append(p)
        for p in expanded:
            p = os.path.abspath(p)
            if os.path.splitext(p)[1].lower() not in engine.SUPPORTED_EXTS:
                self.log(tr("files_skipped", name=os.path.basename(p)))
                continue
            if p in existing:
                continue
            existing.add(p)
            item = QListWidgetItem(os.path.basename(p))
            item.setToolTip(p)
            item.setData(Qt.ItemDataRole.UserRole, p)
            self.lst.addItem(item)
        self._update_count()

    def choose_files(self):
        exts = " ".join("*" + e for e in sorted(engine.SUPPORTED_EXTS))
        files, _ = QFileDialog.getOpenFileNames(
            self, tr("dlg_choose_files"), "", f"{tr('filter_media')} ({exts});;{tr('filter_all')} (*.*)")
        self.add_paths(files)

    def remove_selected(self):
        if self.is_running():
            return
        for item in self.lst.selectedItems():
            self.lst.takeItem(self.lst.row(item))
        self._update_count()

    def clear_files(self):
        if self.is_running():
            return
        self.lst.clear()
        self._update_count()

    def choose_output(self):
        d = QFileDialog.getExistingDirectory(self, tr("dlg_choose_folder"), self.ed_out.text())
        if d:
            self.ed_out.setText(d)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        if self.is_running():
            return
        self.add_paths([u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()])

    # ---------------------------------------------------------------- Ablauf
    def is_running(self) -> bool:
        return self.worker is not None and self.worker.running()

    def log(self, text):
        self.log_view.appendPlainText(f"{time.strftime('%H:%M:%S')}  {text}")

    def set_status(self, key, args=None):
        self._status = (key, args or {})
        self.lbl_status.setText(resolve(key, args))

    def _collect_cfg(self):
        c = self.cfg
        c["rec_language"] = self.cmb_lang.currentData()
        c["model"] = self.cmb_model.currentData()
        c["device"] = self.cmb_device.currentData()
        c["out_format"] = self.cmb_format.currentData()
        c["timestamps"] = self.chk_ts.isChecked()
        c["diarize"] = self.chk_diar.isChecked()
        c["num_speakers"] = self.cmb_speakers.currentData() or 0
        c["out_dir"] = self.ed_out.text().strip()

    def start(self):
        if self.is_running():
            return
        files = self.file_paths()
        if not files:
            message(self, QMessageBox.Icon.Information, APP_DISPLAY_NAME, tr("msg_no_files"))
            return
        self._collect_cfg()
        settings_store.save(self.cfg)
        c = self.cfg
        requested = c["device"]
        ready = gpu_ready(c)
        device = "cuda" if (requested in ("auto", "cuda") and ready) else "cpu"
        if requested == "cuda" and not ready:
            self.log(tr("log_gpu_not_ready"))
        self._device = device
        job = {
            "files": files,
            "language": None if c["rec_language"] == "auto" else c["rec_language"],
            "model": c["model"], "device": device,
            "gpu_name": (c.get("gpu_probe") or {}).get("name") or "",
            "ui_lang": i18n.get_language(), "timestamps": c["timestamps"],
            "diarize": c["diarize"], "num_speakers": c["num_speakers"],
            "formats": ["txt", "pdf"] if c["out_format"] == "both" else [c["out_format"]],
            "out_dir": c["out_dir"],
        }
        self._job_path = os.path.join(paths.jobs_dir(), f"job-{int(time.time() * 1000)}.json")
        with open(self._job_path, "w", encoding="utf-8") as fh:
            json.dump(job, fh, ensure_ascii=False)
        for i in range(self.lst.count()):
            self.lst.item(i).setIcon(QIcon())
        self._outputs, self._failed = [], 0
        self._cancelled, self._got_done = False, False
        self._fatal = ""
        self.progress.setValue(0)
        self._set_running(True)
        self.set_status("st_preparing")
        self.worker = JsonLineProcess(self)
        self.worker.message.connect(self._on_message)
        self.worker.finished.connect(self._on_finished)
        self.worker.start(["--worker", self._job_path])

    def _set_running(self, running):
        for w in (self.btn_start, self.btn_add, self.btn_remove, self.btn_clear, self.grp_options,
                  self.grp_output, self.act_add):
            w.setEnabled(not running)
        self.btn_cancel.setEnabled(running)
        if running:
            self.btn_open.setEnabled(False)

    def cancel(self):
        if self.is_running():
            self._cancelled = True
            self.worker.kill()

    def _on_message(self, m):
        t = m.get("t")
        if t == "log":
            self.log(resolve(m.get("key", ""), m.get("args")))
        elif t == "status":
            self.set_status(m.get("key", ""), m.get("args"))
        elif t == "progress":
            self.progress.setValue(int(float(m.get("overall", 0)) * 1000))
        elif t == "file_done":
            self._outputs += m.get("outputs", [])
            self._mark(m.get("index"), QStyle.StandardPixmap.SP_DialogApplyButton)
        elif t == "file_error":
            self._failed += 1
            self._mark(m.get("index"), QStyle.StandardPixmap.SP_MessageBoxWarning)
        elif t == "done":
            self._got_done = True
            self.set_status("st_done", {"ok": m.get("ok", 0), "n": m.get("total", 0)})
        elif t == "fatal":
            self._got_done = True
            self._fatal = m.get("error", "")
            self.log(m.get("error", ""))
            self.set_status("st_failed")

    def _mark(self, index, pixmap):
        if index is not None and 0 <= index < self.lst.count():
            self.lst.item(index).setIcon(self.style().standardIcon(pixmap))

    def _on_finished(self, code, crashed):
        worker, self.worker = self.worker, None
        try:
            os.remove(self._job_path)
        except OSError:
            pass
        self._set_running(False)
        self.btn_open.setEnabled(bool(self._outputs))
        if self._cancelled:
            self.log(tr("log_cancelled"))
            self.set_status("st_cancelled")
            return
        if not self._got_done:
            self.log(tr("log_crash", code=code))
            for line in worker.stderr_lines():
                self.log("    " + line)
            if self._device == "cuda":
                self.cfg["gpu_probe"] = {}
                settings_store.save(self.cfg)
                self.log(tr("log_crash_gpu"))
            self.set_status("st_failed")
            message(self, QMessageBox.Icon.Critical, APP_DISPLAY_NAME, tr("st_failed"))
            return
        if self._status[0] == "st_failed":
            message(self, QMessageBox.Icon.Critical, APP_DISPLAY_NAME,
                    tr("st_failed") + "\n\n" + self._fatal)
            return
        self.progress.setValue(1000)
        if self._failed:
            message(self, QMessageBox.Icon.Warning, APP_DISPLAY_NAME,
                    tr("msg_finished_errors", failed=self._failed))
        else:
            message(self, QMessageBox.Icon.Information, APP_DISPLAY_NAME, tr("msg_finished"))

    def open_output(self):
        folder = os.path.dirname(self._outputs[-1]) if self._outputs else (self.ed_out.text() or "")
        if folder and os.path.isdir(folder):
            QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    # ---------------------------------------------------------------- Dialoge
    def open_settings(self):
        if self.settings_dialog is None:
            self.settings_dialog = SettingsDialog(self)
        self.settings_dialog.retranslate()
        self.settings_dialog.show()
        self.settings_dialog.raise_()
        self.settings_dialog.activateWindow()

    def about(self):
        box = QMessageBox(self)
        box.setWindowTitle(tr("about_title"))
        box.setIconPixmap(app_icon().pixmap(64, 64))
        box.setText(f"<b>{APP_DISPLAY_NAME}</b>")
        box.setInformativeText(tr("about_text", version=__version__))
        box.addButton(tr("btn_ok"), QMessageBox.ButtonRole.AcceptRole)
        box.exec()

    def closeEvent(self, event):
        if self.is_running():
            answer = message(self, QMessageBox.Icon.Question, APP_DISPLAY_NAME,
                             tr("msg_quit_running"), ("yes", "no"))
            if answer != "yes":
                event.ignore()
                return
            self._cancelled = True
            self.worker.kill()
            self.worker.proc.waitForFinished(3000)
        self._collect_cfg()
        self.cfg["window_geometry"] = bytes(self.saveGeometry()).hex()
        settings_store.save(self.cfg)
        if self.settings_dialog is not None:
            self.settings_dialog.shutdown()
            self.settings_dialog.close()
        super().closeEvent(event)


def main(argv=None) -> int:
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName(APP_DISPLAY_NAME)
    app.setApplicationDisplayName(APP_DISPLAY_NAME)
    app.setWindowIcon(app_icon())
    cfg = settings_store.load()
    lang = i18n.set_language(cfg.get("ui_language") or i18n.DEFAULT_LANGUAGE)
    if i18n.is_rtl(lang):
        app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    win = MainWindow(cfg)
    win.show()
    if argv:
        win.add_paths([a for a in argv if not a.startswith("-")])
    return app.exec()
