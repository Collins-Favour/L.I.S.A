import os
import time

from PyQt6 import QtCore, QtWidgets

from LISA.actions import (
    close_app,
    get_weather,
    list_running_apps,
    open_app,
    open_maps,
    open_path,
    open_url,
    search_web,
    system_usage,
    type_text,
)
from LISA.brain import run_command
from LISA.memory import MemoryStore
from LISA.response_storage import ResponseStore
from LISA.voice import VoiceEngine


class LisaSignals(QtCore.QObject):
    status = QtCore.pyqtSignal(str)
    heard = QtCore.pyqtSignal(str)
    response = QtCore.pyqtSignal(str)
    error = QtCore.pyqtSignal(str)
    audio = QtCore.pyqtSignal(int)
    command = QtCore.pyqtSignal(str)


class VoiceThread(QtCore.QThread):
    def __init__(self, engine, memory, signals, execute_action_callback):
        super().__init__()
        self._engine = engine
        self._memory = memory
        self._signals = signals
        self._execute_action = execute_action_callback

    def run(self):
        self._engine.listen_loop(self._handle_command)

    def stop(self):
        self._engine.stop()

    def _handle_command(self, command):
        self._signals.status.emit("Executing command...")
        self._signals.command.emit(command)
        
        # Get responses from brain
        responses = run_command(command, self._memory)
        
        # Process each response
        for response in responses:
            speech = response.get("speech", "")
            action = response.get("action", {})
            
            # Only speak the response (don't emit response signal separately - engine.respond handles it)
            if speech:
                self._engine.respond(speech)
                time.sleep(0.1)  # Small delay to ensure TTS queue processes
            
            # Execute the action if present
            if action and action.get("type") != "none":
                self._execute_action(action)


class MicTestThread(QtCore.QThread):
    result = QtCore.pyqtSignal(str)
    error = QtCore.pyqtSignal(str)

    def __init__(self, engine):
        super().__init__()
        self._engine = engine

    def run(self):
        try:
            text = self._engine.test_listen()
            self.result.emit(text)
        except Exception as exc:
            self.error.emit(str(exc))


class LisaWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("L.I.S.A")
        self.resize(1100, 680)

        self._memory = MemoryStore()
        self._response_store = ResponseStore()
        self._signals = LisaSignals()

        self._signals.status.connect(self._on_status)
        self._signals.heard.connect(self._on_heard)
        self._signals.response.connect(self._on_response)
        self._signals.error.connect(self._on_error)
        self._signals.audio.connect(self._on_audio_level)
        self._signals.command.connect(self._on_command)

        self._voice_engine = None
        self._thread = None
        self._test_thread = None

        self._build_ui()
        self._connect_timers()

    def _build_ui(self):
        self.mode_label = QtWidgets.QLabel("Idle")
        self.time_label = QtWidgets.QLabel("--:--")
        self.title_label = QtWidgets.QLabel("L.I.S.A")
        self.title_label.setObjectName("titleLabel")

        top_bar = QtWidgets.QHBoxLayout()
        top_bar.addWidget(self.title_label)
        top_bar.addStretch(1)
        top_bar.addWidget(QtWidgets.QLabel("Mode:"))
        top_bar.addWidget(self.mode_label)
        top_bar.addSpacing(16)
        top_bar.addWidget(self.time_label)

        self.status_label = QtWidgets.QLabel("Idle")
        self.status_label.setObjectName("statusLabel")
        self.mic_indicator = QtWidgets.QLabel(" ")
        self.mic_indicator.setFixedSize(14, 14)
        self.mic_indicator.setObjectName("micIndicator")
        self.mic_combo = QtWidgets.QComboBox()
        self.mic_combo.addItem("Default microphone", None)
        for idx, name in enumerate(VoiceEngine.list_microphones()):
            self.mic_combo.addItem(f"{idx}: {name}", idx)

        self.mic_bars = []
        bars_layout = QtWidgets.QHBoxLayout()
        for _ in range(12):
            bar = QtWidgets.QFrame()
            bar.setFixedWidth(6)
            bar.setMinimumHeight(6)
            bar.setMaximumHeight(42)
            bar.setObjectName("micBar")
            bar.setProperty("active", False)
            bars_layout.addWidget(bar, alignment=QtCore.Qt.AlignmentFlag.AlignBottom)
            self.mic_bars.append(bar)

        left_panel = QtWidgets.QVBoxLayout()
        left_panel.addWidget(QtWidgets.QLabel("System Status"))
        left_panel.addWidget(self.status_label)
        left_panel.addSpacing(8)
        left_panel.addWidget(QtWidgets.QLabel("Microphone"))
        left_panel.addWidget(self.mic_combo)
        left_panel.addWidget(self.mic_indicator)
        left_panel.addLayout(bars_layout)
        left_panel.addStretch(1)

        self.transcript = QtWidgets.QTextEdit()
        self.transcript.setReadOnly(True)
        self.responses = QtWidgets.QTextEdit()
        self.responses.setReadOnly(True)

        center_split = QtWidgets.QSplitter(QtCore.Qt.Orientation.Vertical)
        center_split.addWidget(self._wrap_panel("Live Transcript", self.transcript))
        center_split.addWidget(self._wrap_panel("LISA Responses", self.responses))
        center_split.setSizes([300, 300])

        self.history = QtWidgets.QListWidget()
        self.cpu_label = QtWidgets.QLabel("CPU: --%")
        self.ram_label = QtWidgets.QLabel("RAM: --%")
        self.apps_list = QtWidgets.QListWidget()
        self.logs = QtWidgets.QTextEdit()
        self.logs.setReadOnly(True)
        self._log_path = os.path.join(os.getcwd(), "logs", "voice.log")

        sys_layout = QtWidgets.QVBoxLayout()
        sys_layout.addWidget(self.cpu_label)
        sys_layout.addWidget(self.ram_label)
        sys_layout.addWidget(QtWidgets.QLabel("Active Apps"))
        sys_layout.addWidget(self.apps_list, 1)
        sys_layout.addWidget(QtWidgets.QLabel("Logs"))
        sys_layout.addWidget(self.logs, 1)

        right_panel = QtWidgets.QVBoxLayout()
        right_panel.addWidget(self._wrap_panel("Command History", self.history))
        right_panel.addWidget(self._wrap_panel("System Info", self._wrap_widget(sys_layout)))

        self.start_button = QtWidgets.QPushButton("Start")
        self.stop_button = QtWidgets.QPushButton("Stop")
        self.stop_button.setEnabled(False)
        self.test_button = QtWidgets.QPushButton("Test Mic")
        self.view_logs_button = QtWidgets.QPushButton("View Logs")

        controls = QtWidgets.QHBoxLayout()
        controls.addWidget(self.test_button)
        controls.addWidget(self.view_logs_button)
        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        controls.addStretch(1)

        body = QtWidgets.QHBoxLayout()
        body.addLayout(left_panel, 1)
        body.addWidget(center_split, 3)
        body.addLayout(right_panel, 2)

        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(top_bar)
        layout.addLayout(body)
        layout.addLayout(controls)

        container = QtWidgets.QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(self.stop)
        self.test_button.clicked.connect(self.test_mic)
        self.view_logs_button.clicked.connect(self.open_logs)

        self._blink = False
        self._blink_timer = QtCore.QTimer(self)
        self._blink_timer.timeout.connect(self._blink_mic)
        self._blink_timer.start(500)

    def _wrap_panel(self, title, widget):
        group = QtWidgets.QGroupBox(title)
        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(widget)
        group.setLayout(layout)
        return group

    def _wrap_widget(self, layout):
        widget = QtWidgets.QWidget()
        widget.setLayout(layout)
        return widget

    def _connect_timers(self):
        self._time_timer = QtCore.QTimer(self)
        self._time_timer.timeout.connect(self._update_time)
        self._time_timer.start(1000)

        self._sys_timer = QtCore.QTimer(self)
        self._sys_timer.timeout.connect(self._update_system_info)
        self._sys_timer.start(2000)

        self._log_timer = QtCore.QTimer(self)
        self._log_timer.timeout.connect(self._refresh_logs)
        self._log_timer.start(1500)

    def _update_time(self):
        self.time_label.setText(QtCore.QTime.currentTime().toString("hh:mm"))

    def _update_system_info(self):
        usage = system_usage()
        self.cpu_label.setText(f"CPU: {usage['cpu_percent']}%")
        self.ram_label.setText(f"RAM: {usage['ram_percent']}%")

        self.apps_list.clear()
        for name in list_running_apps():
            self.apps_list.addItem(name)

        self._refresh_logs()

    def _refresh_logs(self):
        if not os.path.exists(self._log_path):
            return
        try:
            with open(self._log_path, "r", encoding="utf-8") as handle:
                lines = handle.readlines()[-200:]
            self.logs.setPlainText("".join(lines))
            self.logs.moveCursor(self.logs.textCursor().End)
        except Exception:
            pass

    def _blink_mic(self):
        status = self.status_label.text().lower()
        active = "listening" in status
        if active:
            self._blink = not self._blink
            self.mic_indicator.setProperty("active", self._blink)
        else:
            self.mic_indicator.setProperty("active", False)
        self.mic_indicator.style().unpolish(self.mic_indicator)
        self.mic_indicator.style().polish(self.mic_indicator)

    def _on_status(self, status):
        self.status_label.setText(status)
        self.mode_label.setText(status)

    def _on_heard(self, text):
        if text:
            self.transcript.append(text)

    def _on_response(self, text):
        if text:
            self.responses.append(f"LISA: {text}")
            # Store response for later retrieval
            self._response_store.store(text)

    def _on_audio_level(self, level):
        normalized = max(0, min(100, level))
        for index, bar in enumerate(self.mic_bars):
            threshold = (index + 1) / len(self.mic_bars) * 100
            active = normalized >= threshold
            bar.setProperty("active", active)
            height = 6 + int((normalized / 100) * ((index + 1) / len(self.mic_bars)) * 36)
            bar.setFixedHeight(max(6, min(42, height)))
            bar.style().unpolish(bar)
            bar.style().polish(bar)

    def _on_error(self, message):
        self.responses.append(f"Error: {message}")
        self._refresh_logs()

    def _on_command(self, command):
        self.history.addItem(command)

    def start(self):
        if self._thread and self._thread.isRunning():
            return
        if not self._voice_engine:
            self._voice_engine = self._create_engine()
        if self._voice_engine.model_missing and self._voice_engine.model_required:
            self.responses.append("Speech model not installed.")
            self.status_label.setText("Speech model missing")
            return
        self._thread = VoiceThread(self._voice_engine, self._memory, self._signals, self._execute_action)
        self._thread.start()
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("Listening...")

    def stop(self):
        if self._thread and self._thread.isRunning():
            self._thread.stop()
            self._thread.wait(2000)
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("Idle")

    def test_mic(self):
        if self._thread and self._thread.isRunning():
            self.responses.append("Stop listening before testing the mic.")
            return
        if self._test_thread and self._test_thread.isRunning():
            return

        if not self._voice_engine:
            self._voice_engine = self._create_engine()
        if self._voice_engine.model_missing and self._voice_engine.model_required:
            self.responses.append("Speech model not installed.")
            self.status_label.setText("Speech model missing")
            return

        self.status_label.setText("Listening...")
        self._test_thread = MicTestThread(self._voice_engine)
        self._test_thread.result.connect(self._on_mic_test)
        self._test_thread.error.connect(self._on_error)
        self._test_thread.start()

    def _on_mic_test(self, text):
        if text:
            self.transcript.append(f"(test) {text}")
            self.responses.append("Mic test captured speech.")
        else:
            self.responses.append("Mic test did not catch any speech.")
        self.status_label.setText("Idle")

    def open_logs(self):
        if os.path.exists(self._log_path):
            os.startfile(self._log_path)  # type: ignore[attr-defined]

    def _execute_action(self, action):
        """Execute an action from a response dict."""
        action_type = action.get("type", "none")
        value = action.get("value", "")
        
        try:
            if action_type == "open_app":
                open_app(value)
            elif action_type == "close_app":
                close_app(value)
            elif action_type == "open_url":
                open_url(value)
            elif action_type == "open_file":
                open_path(value)
            elif action_type == "maps":
                open_maps(value)
            elif action_type == "search":
                search_web(value)
            elif action_type == "type":
                type_text(value)
            elif action_type == "weather":
                success, message = get_weather(value)
                if success:
                    # Speak the weather (engine.respond will emit signal via callback)
                    if self._voice_engine:
                        self._voice_engine.respond(message)
                else:
                    self._signals.error.emit(message)
            elif action_type == "list_apps":
                apps = list_running_apps()
                message = "Running apps: " + ", ".join(apps)
                # Speak the app list
                if self._voice_engine:
                    self._voice_engine.respond(message)
        except Exception as exc:
            self._signals.error.emit(f"Action failed: {str(exc)}")

    def _create_engine(self):
        device_index = self.mic_combo.currentData()
        return VoiceEngine(
            wake_words=["hey lisa", "lisa"],
            on_status=self._signals.status.emit,
            on_heard=self._signals.heard.emit,
            on_response=self._signals.response.emit,
            on_audio_level=self._signals.audio.emit,
            on_error=self._signals.error.emit,
            require_offline=False,
            device_index=device_index,
        )

    def run(self):
        self.start()


class LisaApp:
    def __init__(self):
        self._app = QtWidgets.QApplication([])
        self._app.setStyleSheet(
            """
            QWidget { background-color: #0b0f14; color: #e0f7ff; font-size: 12pt; }
            QGroupBox { border: 1px solid #1d2b3a; margin-top: 10px; padding: 10px; }
            QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; padding: 0 6px; }
            QTextEdit, QListWidget { background-color: #0f1722; border: 1px solid #1d2b3a; }
            QPushButton { background-color: #122233; border: 1px solid #1d2b3a; padding: 6px 10px; }
            QPushButton:disabled { color: #5a6b7b; }
            #titleLabel { font-size: 18pt; letter-spacing: 2px; }
            #statusLabel { font-weight: bold; }
            #micIndicator { border-radius: 7px; background-color: #304050; }
            #micIndicator[active="true"] { background-color: #3cd6ff; }
            #micBar { background-color: #1b2d3d; }
            #micBar[active="true"] { background-color: #3cd6ff; }
            """
        )
        self._window = LisaWindow()

    def run(self):
        self._window.show()
        self._window.run()
        self._app.exec()
