"""Dialog „Fernzugriff“: Zugriffswege, Kopplung per QR-Code, Geräte, Einstellungen des Systems."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QLocale, QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QDesktopServices, QGuiApplication, QImage, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QSystemTrayIcon,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from . import APP_DISPLAY_NAME, EDITION
from . import settings as settings_store
from .flow import fit_wrapped_labels, flow_widget
from .i18n import get_language, tr
from .remote import netinfo
from .remote.system import system

QR_SIZE = 280


def qr_pixmap(text: str, size: int = QR_SIZE, ratio: float = 1.0) -> QPixmap:
    """QR-Code immer dunkel auf weiß (auch im dunklen Design), sonst lesen ihn manche Kameras nicht."""
    import segno

    rows = [list(r) for r in segno.make(text, error="l", micro=False).matrix]
    n = len(rows)
    quiet = 4
    total = n + 2 * quiet
    scale = max(1, int(size * ratio) // total)
    side = total * scale
    img = QImage(side, side, QImage.Format_RGB32)
    img.fill(QColor("white"))
    p = QPainter(img)
    for y, row in enumerate(rows):
        for x, dark in enumerate(row):
            if dark:
                p.fillRect((x + quiet) * scale, (y + quiet) * scale, scale, scale, QColor("black"))
    p.end()
    pm = QPixmap.fromImage(img)
    pm.setDevicePixelRatio(ratio)
    return pm


class RemoteDialog(QDialog):
    def __init__(self, main):
        super().__init__(main)
        self.main = main
        self.s = settings = main.cfg
        self.bridge = bridge = main.remote
        self._link = ""
        self.setWindowTitle(f"{tr('rem_title')} – {APP_DISPLAY_NAME}")
        self.resize(940, 800)
        v = QVBoxLayout(self)

        info = QLabel(tr("rem_intro", remote=EDITION["remote_app"]))
        info.setWordWrap(True)
        v.addWidget(info)
        self.chk_on = QCheckBox(tr("rem_enable"))
        self.chk_on.setChecked(settings["remote_enabled"])
        v.addWidget(self.chk_on)
        self.lbl_state = QLabel()
        self.lbl_state.setWordWrap(True)
        self.lbl_state.setStyleSheet("font-weight: 600;")
        v.addWidget(self.lbl_state)

        # verschiebbar, damit auf niedrigen Bildschirmen nichts zusammengedrückt wird
        body = QWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(body)
        cols = QHBoxLayout(body)
        cols.setContentsMargins(0, 0, 4, 0)
        v.addWidget(scroll, 1)
        left, right = QVBoxLayout(), QVBoxLayout()
        cols.addLayout(left, 3)
        cols.addLayout(right, 2)

        # --- Wege
        g = QGroupBox(tr("rem_routes"))
        gl = QGridLayout(g)
        self.chk_lan = QCheckBox(tr("rem_lan"))
        self.chk_lan.setChecked(settings["remote_lan"])
        self.lbl_lan = self._hint()
        self.chk_ts = QCheckBox(tr("rem_ts"))
        self.chk_ts.setChecked(settings["remote_tailscale"])
        self.lbl_ts = self._hint()
        self.btn_ts = QPushButton(tr("rem_ts_get"))
        self.spn_port = QSpinBox()
        self.spn_port.setLocale(QLocale.c())  # Portnummer in jeder Sprache gleich schreiben
        self.spn_port.setRange(1024, 65535)
        self.spn_port.setValue(settings["remote_port"])
        self.spn_port.setKeyboardTracking(False)
        gl.addWidget(self.chk_lan, 0, 0, 1, 2)
        gl.addWidget(self.lbl_lan, 1, 0, 1, 2)
        gl.addWidget(self.chk_ts, 2, 0, 1, 2)
        gl.addWidget(self.lbl_ts, 3, 0, 1, 2)
        gl.addWidget(self.btn_ts, 4, 0, 1, 2, Qt.AlignLeading)
        gl.addWidget(QLabel(tr("rem_port")), 5, 0)
        gl.addWidget(self.spn_port, 5, 1, Qt.AlignLeading)
        gl.setColumnStretch(1, 1)
        left.addWidget(g)

        # --- Windows bzw. Linux
        g = QGroupBox(system.GROUP_TITLE)
        wl = QVBoxLayout(g)
        self.lbl_fw = self._hint()
        self.btn_fw = QPushButton(tr("rem_fw"))
        wl.addWidget(self.lbl_fw)
        wl.addWidget(self.btn_fw, 0, Qt.AlignLeading)
        self.chk_auto = QCheckBox(tr("rem_autostart"))
        self.chk_auto.setChecked(system.autostart_enabled())
        self.chk_auto.setEnabled(system.AUTOSTART)
        self.chk_close = QCheckBox(tr("rem_tray"))
        self.chk_close.setChecked(settings["tray_on_close"])
        self.chk_close.setEnabled(QSystemTrayIcon.isSystemTrayAvailable())  # GNOME hat ohne Erweiterung keinen Infobereich
        self.chk_awake = QCheckBox(tr("rem_awake"))
        self.chk_awake.setChecked(settings["remote_keep_awake"])
        for c in (self.chk_auto, self.chk_close, self.chk_awake):
            wl.addWidget(c)
        left.addWidget(g)

        # --- Geräte
        g = QGroupBox(tr("rem_devices"))
        dl = QVBoxLayout(g)
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels([tr("rem_col_device"), tr("rem_col_seen"), tr("rem_col_route")])
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.Interactive)   # Breite: _refresh_devices
        hh.setSectionResizeMode(2, QHeaderView.Interactive)
        self.table.setMinimumHeight(110)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Ignored)
        dl.addWidget(self.table)
        self.btn_remove = QPushButton(tr("rem_remove"))
        dl.addWidget(self.btn_remove, 0, Qt.AlignLeading)
        left.addWidget(g, 1)

        # --- Kopplung
        g = QGroupBox(tr("rem_pair"))
        pl = QVBoxLayout(g)
        self.lbl_qr = QLabel()
        self.lbl_qr.setAlignment(Qt.AlignCenter)
        self.lbl_qr.setMinimumSize(QSize(QR_SIZE, QR_SIZE))
        self.lbl_pair = QLabel()
        self.lbl_pair.setWordWrap(True)
        self.lbl_pair.setAlignment(Qt.AlignHCenter | Qt.AlignTop)
        self.btn_pair = QPushButton(tr("rem_qr"))
        self.btn_pair.setStyleSheet("QPushButton { font-weight: 600; padding: 6px 16px; }")
        self.btn_copy = QPushButton(tr("rem_copy"))
        self.btn_copy.setToolTip(tr("rem_copy_tip"))
        pl.addWidget(self.lbl_qr)
        pl.addWidget(self.lbl_pair)
        self.btn_app = QPushButton(tr("rem_app_get"))
        self.btn_app.setVisible(bool(EDITION["remote_app_url"]))
        pl.addWidget(flow_widget(self.btn_pair, self.btn_copy, self.btn_app))
        pl.addStretch(1)
        right.addWidget(g, 1)

        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Close).setText(tr("btn_close"))
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

        self.chk_on.toggled.connect(self._apply)
        self.chk_lan.toggled.connect(self._apply)
        self.chk_ts.toggled.connect(self._apply)
        self.spn_port.valueChanged.connect(self._apply)
        self.chk_awake.toggled.connect(self._apply)
        self.chk_close.toggled.connect(self._apply)
        self.chk_auto.toggled.connect(self._autostart)
        self.btn_ts.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(system.TAILSCALE_URL)))
        self.btn_app.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(EDITION["remote_app_url"])))
        self.btn_fw.clicked.connect(self._firewall)
        self.btn_pair.clicked.connect(self._start_pairing)
        self.btn_copy.clicked.connect(self._copy)
        self.btn_remove.clicked.connect(self._remove)
        self.table.itemSelectionChanged.connect(lambda: self.btn_remove.setEnabled(bool(self.table.selectedItems())))
        bridge.paired.connect(self._paired)

        self._message = ""
        self._fw_waiting = False
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._tick)
        self.timer.start()
        self._ticks = 0
        self._refresh_all()

    @staticmethod
    def _hint() -> QLabel:
        lab = QLabel()
        lab.setForegroundRole(QPalette.ColorRole.PlaceholderText)
        lab.setWordWrap(True)
        lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
        lab.setContentsMargins(24, 0, 0, 4)
        return lab

    # ------------------------------------------------------------ Anzeige
    def showEvent(self, e) -> None:
        super().showEvent(e)
        QTimer.singleShot(0, self, lambda: fit_wrapped_labels(self))

    def resizeEvent(self, e) -> None:
        super().resizeEvent(e)
        QTimer.singleShot(0, self, lambda: fit_wrapped_labels(self))

    def _refresh_all(self) -> None:
        self._refresh_state()
        self._refresh_firewall()
        self._refresh_devices()
        self._refresh_pairing()

    def _refresh_state(self) -> None:
        r = self.bridge.runner
        if r.running:
            txt = tr("rem_active", port=str(r.port))
        elif self.bridge.error == "port":
            txt = tr("rem_port_busy",
                     port=str(self.s["remote_port"]))
        elif self.bridge.error:
            txt = tr("rem_start_failed")
        elif self.s["remote_enabled"]:
            txt = tr("rem_no_route")
        else:
            txt = tr("rem_off")
        self.lbl_state.setText(txt)
        a = netinfo.addresses()
        self.lbl_lan.setText(tr("rem_address", address=", ".join(a["lan"])) if a["lan"]
                             else tr("rem_no_lan"))
        if a["tailscale"]:
            self.lbl_ts.setText(tr("rem_ts_on", address=", ".join(a["tailscale"])))
        else:
            self.lbl_ts.setText(tr("rem_ts_off"))
        self.btn_ts.setVisible(not a["tailscale"])
        for w in (self.chk_lan, self.chk_ts, self.spn_port):
            w.setEnabled(self.s["remote_enabled"])

    def _refresh_firewall(self) -> None:
        name = system.firewall_name()
        ok = system.firewall_rule_present(self.s["remote_port"]) if name else True
        self.lbl_fw.setText(tr("rem_fw_ok" if ok else "rem_fw_hint", name=name) if name else tr("rem_fw_none"))
        self.btn_fw.setVisible(not ok)
        self.btn_fw.setEnabled(system.can_open_firewall() and not self._fw_waiting)

    def _refresh_devices(self) -> None:
        devs = self.bridge.store.devices()
        rows = [(d.id, d.name, self._when(d.last_seen), {"lan": tr("rem_wifi"), "tailscale": "Tailscale"}.get(d.last_route, "–")) for d in devs]
        if rows == getattr(self, "_rows", None):
            return
        self._rows = rows
        fm = self.table.fontMetrics()   # ResizeToContents rechnet im Windows-11-Stil zu knapp
        for col in (1, 2):
            texts = [self.table.horizontalHeaderItem(col).text()] + [r[col + 1] for r in rows]
            self.table.setColumnWidth(col, max(map(fm.horizontalAdvance, texts)) + 28)
        sel = self._selected_id()
        self.table.setRowCount(len(rows))
        for r, (did, *cells) in enumerate(rows):
            for c, txt in enumerate(cells):
                it = QTableWidgetItem(txt)
                it.setData(Qt.UserRole, did)
                self.table.setItem(r, c, it)
            if did == sel:
                self.table.selectRow(r)
        self.btn_remove.setEnabled(bool(self.table.selectedItems()))

    @staticmethod
    def _when(ts: float) -> str:
        if not ts:
            return "–"
        dt = datetime.fromtimestamp(ts)
        return QLocale(get_language()).toString(dt, QLocale.ShortFormat)

    def _refresh_pairing(self) -> None:
        running = self.bridge.runner.running
        left = self.bridge.store.pairing_seconds_left() if self._link else 0
        if self._link and left <= 0:
            self._link = ""
            self._message = self._message or tr("rem_expired")
        self.btn_pair.setEnabled(running)
        self.btn_pair.setText(tr("rem_qr_new") if self._link else tr("rem_qr"))
        self.btn_copy.setVisible(bool(self._link))
        self.btn_app.setVisible(not self._link and bool(EDITION["remote_app_url"]))
        if self._link:
            self.lbl_pair.setText(tr("rem_scan",
                                     time=f"{left // 60}:{left % 60:02d}"))
        else:
            self.lbl_qr.clear()
            self.lbl_pair.setText(self._message or (
                tr("rem_pair_hint") if running
                else tr("rem_pair_off")))

    def _tick(self) -> None:
        self._refresh_pairing()
        if self._fw_waiting and not system.firewall_pending():  # Linux: Passwortabfrage ist beantwortet
            self._fw_waiting = False
            self._refresh_firewall()
        self._ticks += 1
        if self._ticks % 3 == 0:
            self._refresh_devices()
        if self._ticks % 5 == 0:
            self._refresh_state()

    # ------------------------------------------------------------ Aktionen
    def _apply(self, *_a) -> None:
        s = self.s
        before = (s["remote_enabled"], s["remote_lan"], s["remote_tailscale"], s["remote_port"])
        s["remote_enabled"] = self.chk_on.isChecked()
        s["remote_lan"] = self.chk_lan.isChecked()
        s["remote_tailscale"] = self.chk_ts.isChecked()
        s["remote_port"] = self.spn_port.value()
        s["remote_keep_awake"] = self.chk_awake.isChecked()
        s["tray_on_close"] = self.chk_close.isChecked()
        settings_store.save(s)
        self.bridge.apply_settings()
        if before != (s["remote_enabled"], s["remote_lan"], s["remote_tailscale"], s["remote_port"]):
            self._end_pairing()  # Adressen im QR-Code stimmen nicht mehr
        self._message = ""
        self._refresh_all()
        fit_wrapped_labels(self)

    def _autostart(self, on: bool) -> None:
        try:
            system.set_autostart(on)
        except OSError as e:
            QMessageBox.warning(self, APP_DISPLAY_NAME, str(e.strerror or e))

    def _firewall(self) -> None:
        if system.open_firewall(self.s["remote_port"]):
            self._fw_waiting = system.firewall_pending()
            self._refresh_firewall()
            for ms in (2000, 5000, 9000):
                QTimer.singleShot(ms, self, self._refresh_firewall)

    def _start_pairing(self) -> None:
        self._message = ""
        self._link = self.bridge.pairing_link()
        self.lbl_qr.setPixmap(qr_pixmap(self._link, ratio=self.devicePixelRatioF()))
        self._refresh_pairing()
        fit_wrapped_labels(self)

    def _end_pairing(self) -> None:
        self._link = ""
        self.bridge.store.close_pairing()

    def _copy(self) -> None:
        if self._link:
            QGuiApplication.clipboard().setText(self._link)
            self.btn_copy.setText(tr("rem_copied"))
            QTimer.singleShot(2000, self, lambda: self.btn_copy.setText(tr("rem_copy")))

    def _paired(self, name: str) -> None:
        self._link = ""
        self._message = tr("rem_paired", name=name)
        self._refresh_pairing()
        self._refresh_devices()

    def _selected_id(self) -> str:
        items = self.table.selectedItems()
        return items[0].data(Qt.UserRole) if items else ""

    def _remove(self) -> None:
        did = self._selected_id()
        if did:
            self.bridge.store.remove(did)
            self._refresh_devices()

    def done(self, code: int) -> None:
        self._end_pairing()
        self.timer.stop()
        try:
            self.bridge.paired.disconnect(self._paired)
        except (RuntimeError, TypeError):
            pass
        super().done(code)
        self.deleteLater()

    def retranslate(self) -> None:
        """Sprache wurde umgestellt: Das Fenster wird beim nächsten Öffnen neu aufgebaut."""
        self.close()

    def shutdown(self) -> None:
        self.timer.stop()
