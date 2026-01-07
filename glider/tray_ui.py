# tray_ui.py
"""System tray icon and settings window for Glaido Windows app."""

import sys
from PyQt5.QtWidgets import (
    QSystemTrayIcon,
    QMenu,
    QAction,
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QComboBox,
    QLineEdit,
    QCheckBox,
    QPushButton,
    QMessageBox,
)
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtCore import Qt

from config import load_config, set_config
from autostart import enable_autostart, disable_autostart


class SettingsWindow(QDialog):
    """Simple settings window to edit core options."""

    def __init__(self, parent=None, app_ref=None):
        super().__init__(parent)
        self.app_ref = app_ref
        self.setWindowTitle("Glaido Settings")
        self.setWindowFlag(Qt.WindowStaysOnTopHint, True)

        self.config = load_config()

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Hotkey
        self.hotkey_edit = QLineEdit(self.config.get("hotkey", "f12"))
        form.addRow("Hotkey (e.g. f12):", self.hotkey_edit)

        # Whisper model
        self.whisper_combo = QComboBox()
        for m in ["tiny", "base", "small", "medium", "large"]:
            self.whisper_combo.addItem(m)
        current_whisper = self.config.get("whisper_model", "base")
        idx = self.whisper_combo.findText(current_whisper)
        if idx >= 0:
            self.whisper_combo.setCurrentIndex(idx)
        form.addRow("Whisper model:", self.whisper_combo)

        # Use LLM
        self.use_llm_check = QCheckBox("Use LLM for polishing")
        self.use_llm_check.setChecked(self.config.get("use_llm", False))
        form.addRow("Text polishing:", self.use_llm_check)

        # LLM provider
        self.provider_combo = QComboBox()
        for p in ["none", "ollama", "lmstudio", "anthropic"]:
            self.provider_combo.addItem(p)
        current_provider = self.config.get("llm_provider", "ollama")
        idx = self.provider_combo.findText(current_provider)
        if idx >= 0:
            self.provider_combo.setCurrentIndex(idx)
        form.addRow("LLM provider:", self.provider_combo)

        # LLM model
        self.llm_model_edit = QLineEdit(self.config.get("llm_model", "phi3:mini"))
        form.addRow("LLM model:", self.llm_model_edit)

        # LLM endpoint
        self.llm_endpoint_edit = QLineEdit(
            self.config.get("llm_endpoint", "http://localhost:1234/v1/chat/completions")
        )
        form.addRow("LLM endpoint:", self.llm_endpoint_edit)

        # Autostart
        self.autostart_check = QCheckBox("Start Glaido on Windows login")
        self.autostart_check.setChecked(self.config.get("auto_start", False))
        form.addRow("Autostart:", self.autostart_check)

        layout.addLayout(form)

        # Buttons
        btn_layout = QVBoxLayout()
        self.save_btn = QPushButton("Save & Close")
        self.save_btn.clicked.connect(self.save_and_close)
        btn_layout.addWidget(self.save_btn)

        layout.addLayout(btn_layout)

    def save_and_close(self):
        # Basic validation
        hotkey = self.hotkey_edit.text().strip().lower() or "f12"
        whisper_model = self.whisper_combo.currentText()
        use_llm = self.use_llm_check.isChecked()
        provider = self.provider_combo.currentText()
        llm_model = self.llm_model_edit.text().strip() or "phi3:mini"
        llm_endpoint = self.llm_endpoint_edit.text().strip() or "http://localhost:1234/v1/chat/completions"
        autostart = self.autostart_check.isChecked()

        set_config("hotkey", hotkey)
        set_config("whisper_model", whisper_model)
        set_config("use_llm", use_llm)
        set_config("llm_provider", provider)
        set_config("llm_model", llm_model)
        set_config("llm_endpoint", llm_endpoint)
        set_config("auto_start", autostart)

        # Apply autostart preference via registry
        if autostart:
            enable_autostart()
        else:
            disable_autostart()

        # Update running app if provided
        if self.app_ref is not None:
            self.app_ref.update_from_settings(
                hotkey=hotkey,
                whisper_model=whisper_model,
                use_llm=use_llm,
            )

        QMessageBox.information(self, "Settings", "Settings saved.")
        self.accept()


class TrayApp(QSystemTrayIcon):
    """System tray icon managing the app lifecycle and settings."""

    def __init__(self, app_icon: QIcon, app_ref, parent=None):
        super().__init__(app_icon, parent)
        self.app_ref = app_ref

        # Context menu
        menu = QMenu(parent)

        self.start_action = QAction("Start listening", self)
        self.start_action.triggered.connect(self.start_listening)
        menu.addAction(self.start_action)

        self.stop_action = QAction("Stop listening", self)
        self.stop_action.triggered.connect(self.stop_listening)
        menu.addAction(self.stop_action)

        menu.addSeparator()

        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        menu.addAction(quit_action)

        self.setContextMenu(menu)
        self.setToolTip("Glaido Voice-to-Text")

        self.activated.connect(self._on_activated)

    def _on_activated(self, reason):
        # Left-click: open settings
        if reason == QSystemTrayIcon.Trigger:
            self.open_settings()

    def start_listening(self):
        if self.app_ref is not None:
            self.app_ref.start_hotkey_listener()

    def stop_listening(self):
        if self.app_ref is not None:
            self.app_ref.stop_hotkey_listener()

    def open_settings(self):
        dlg = SettingsWindow(app_ref=self.app_ref)
        dlg.exec_()

    def quit_app(self):
        if self.app_ref is not None:
            self.app_ref.shutdown()
        self.hide()


def create_default_icon() -> QIcon:
    """Create a simple in-memory icon so we don't depend on icon files."""
    pixmap = QPixmap(16, 16)
    pixmap.fill(Qt.transparent)
    # Small blue dot
    from PyQt5.QtGui import QPainter, QColor

    painter = QPainter(pixmap)
    painter.setBrush(QColor(52, 152, 219))
    painter.setPen(Qt.NoPen)
    painter.drawEllipse(3, 3, 10, 10)
    painter.end()

    return QIcon(pixmap)
