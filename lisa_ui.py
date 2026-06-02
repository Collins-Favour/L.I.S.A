import threading
import time

from PyQt6 import QtCore, QtWidgets
import speech_recognition as sr

from LISA.lisa import LisaAssistant, load_config


class ListenerThread(QtCore.QThread):
    user_text = QtCore.pyqtSignal(str)
    lisa_text = QtCore.pyqtSignal(str)
    status = QtCore.pyqtSignal(str)
    error = QtCore.pyqtSignal(str)

    def __init__(self, cfg_path, device_index=None):
        super().__init__()
        self.cfg_path = cfg_path
        self.device_index = device_index
        self._stop_event = threading.Event()

    def stop(self):
        self._stop_event.set()

    def _notify(self, speaker, text):
        if speaker.lower() == "lisa":
            self.lisa_text.emit(text)
        else:
            self.user_text.emit(text)

    def run(self):
        try:
            cfg = load_config(self.cfg_path)
            assistant = LisaAssistant(
                cfg,
                notify=self._notify,
                on_user_text=self.user_text.emit,
                on_heard_text=lambda text: self.user_text.emit(f"(heard) {text}"),
                device_index=self.device_index,
            )
            if cfg.get("speech", {}).get("vosk_model_path") and assistant.vosk_model is None:
                self.status.emit("Vosk model not found. Using online speech recognition.")
            else:
                self.status.emit(f"Listening (wake word: {assistant.wake_word})")
            assistant.say("Lisa is ready. Say my name to begin.")

            while not self._stop_event.is_set():
                text = assistant.listen_once()
                if text:
                    assistant.process_text(text)
                time.sleep(0.1)
        except Exception as exc:
            self.error.emit(str(exc))
            self.status.emit("Stopped")


class LisaWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lisa Assistant")
        self.resize(720, 500)

        self._thread = None

        self.device_combo = QtWidgets.QComboBox()
        self.device_combo.addItem("Default microphone", None)
        for idx, name in enumerate(sr.Microphone.list_microphone_names()):
            self.device_combo.addItem(f"{idx}: {name}", idx)

        self.status_label = QtWidgets.QLabel("Starting...")
        self.transcript = QtWidgets.QTextEdit()
        self.transcript.setReadOnly(True)

        self.toggle_button = QtWidgets.QPushButton("Stop Listening")
        self.toggle_button.clicked.connect(self.toggle_listening)

        self.clear_button = QtWidgets.QPushButton("Clear Log")
        self.clear_button.clicked.connect(self.transcript.clear)

        buttons = QtWidgets.QHBoxLayout()
        buttons.addWidget(QtWidgets.QLabel("Microphone:"))
        buttons.addWidget(self.device_combo)
        buttons.addWidget(self.toggle_button)
        buttons.addWidget(self.clear_button)
        buttons.addStretch(1)

        layout = QtWidgets.QVBoxLayout()
        layout.addWidget(self.status_label)
        layout.addWidget(self.transcript, 1)
        layout.addLayout(buttons)

        container = QtWidgets.QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        QtCore.QTimer.singleShot(0, self.start_listening)

    def append_line(self, prefix, text):
        self.transcript.append(f"{prefix}: {text}")

    def start_listening(self):
        if self._thread and self._thread.isRunning():
            return
        device_index = self.device_combo.currentData()
        self._thread = ListenerThread("config.json", device_index=device_index)
        self._thread.user_text.connect(lambda text: self.append_line("You", text))
        self._thread.lisa_text.connect(lambda text: self.append_line("Lisa", text))
        self._thread.status.connect(self.status_label.setText)
        self._thread.error.connect(lambda text: self.append_line("Error", text))
        self._thread.start()
        self.toggle_button.setText("Stop Listening")

    def stop_listening(self):
        if self._thread and self._thread.isRunning():
            self._thread.stop()
            self._thread.wait(2000)
        self.status_label.setText("Stopped")
        self.toggle_button.setText("Start Listening")

    def toggle_listening(self):
        if self._thread and self._thread.isRunning():
            self.stop_listening()
        else:
            self.start_listening()

    def closeEvent(self, event):
        self.stop_listening()
        super().closeEvent(event)


def main():
    app = QtWidgets.QApplication([])
    window = LisaWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
