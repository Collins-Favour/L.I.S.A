"""
LISA GUI - Modern PyQt5 interface for voice assistant
Provides visual feedback for voice commands and responses
"""
import sys
import os
import threading
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPushButton, QLabel, QScrollArea, QStatusBar, QMessageBox
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QFont, QColor, QTextCursor, QIcon, QPixmap
from PyQt5.QtCore import QSize

# Import core LISA modules
try:
    from NEW_main import get_lisa, LISA
except ImportError:
    from core.NEW_main import get_lisa, LISA


class LISASignals(QObject):
    """Signals for thread-safe GUI updates"""
    on_response = pyqtSignal(str, str)  # (response, status)
    on_command = pyqtSignal(str)  # (command)
    on_status = pyqtSignal(str)  # (status message)
    on_error = pyqtSignal(str)  # (error message)


class LISAGUIWindow(QMainWindow):
    """Main LISA GUI Window"""
    
    def __init__(self):
        super().__init__()
        self.signals = LISASignals()
        self.lisa = None
        self.is_running = False
        
        # Connect signals
        self.signals.on_response.connect(self._handle_response)
        self.signals.on_command.connect(self._handle_command)
        self.signals.on_status.connect(self._handle_status)
        self.signals.on_error.connect(self._handle_error)
        
        self.init_ui()
        self.startup_lisa()
    
    def init_ui(self):
        """Initialize UI components"""
        self.setWindowTitle("LISA - Voice Assistant")
        self.setGeometry(100, 100, 900, 700)
        self.setStyleSheet(self.get_stylesheet())
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Header
        header_label = QLabel("🎤 LISA - Intelligent Voice Assistant")
        header_font = QFont("Arial", 18, QFont.Weight.Bold)
        header_label.setFont(header_font)
        header_label.setStyleSheet("color: #2C3E50; margin-bottom: 10px;")
        main_layout.addWidget(header_label)
        
        # Command history area
        history_label = QLabel("📋 Command History & Responses:")
        history_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        main_layout.addWidget(history_label)
        
        # Scrollable text area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setFont(QFont("Courier", 10))
        self.output_text.setMinimumHeight(400)
        scroll.setWidget(self.output_text)
        main_layout.addWidget(scroll)
        
        # Status area
        self.status_label = QLabel("Status: Initializing...")
        self.status_label.setStyleSheet("color: #E67E22; font-weight: bold;")
        main_layout.addWidget(self.status_label)
        
        # Button area
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.start_btn = QPushButton("▶ Start Listening")
        self.start_btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.start_btn.setMinimumHeight(50)
        self.start_btn.setStyleSheet(self._button_stylesheet("#27AE60", "#1E8449"))
        self.start_btn.clicked.connect(self.start_listening)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("⏹ Stop")
        self.stop_btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        self.stop_btn.setMinimumHeight(50)
        self.stop_btn.setStyleSheet(self._button_stylesheet("#E74C3C", "#C0392B"))
        self.stop_btn.clicked.connect(self.stop_listening)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        self.clear_btn = QPushButton("🗑 Clear History")
        self.clear_btn.setFont(QFont("Arial", 11))
        self.clear_btn.setMinimumHeight(50)
        self.clear_btn.setStyleSheet(self._button_stylesheet("#95A5A6", "#7F8C8D"))
        self.clear_btn.clicked.connect(self.clear_history)
        button_layout.addWidget(self.clear_btn)
        
        main_layout.addLayout(button_layout)
        
        # Status bar
        self.statusBar().showMessage("Ready")
        self.statusBar().setStyleSheet("background-color: #ECF0F1; color: #2C3E50;")
        
        # Log startup
        self.log_message("LISA", "🚀 LISA Voice Assistant Started")
        self.log_message("INFO", "Listening for wake word: 'Lisa' or 'Hey Lisa'", "#3498DB")
    
    def get_stylesheet(self):
        """Get application stylesheet"""
        return """
        QMainWindow {
            background-color: #ECF0F1;
        }
        QTextEdit {
            background-color: white;
            color: #2C3E50;
            border: 2px solid #3498DB;
            border-radius: 5px;
            padding: 10px;
            font-family: Courier New;
        }
        QLabel {
            color: #2C3E50;
        }
        QPushButton {
            border-radius: 5px;
            border: none;
            color: white;
            font-weight: bold;
        }
        QPushButton:hover {
            opacity: 0.8;
        }
        QPushButton:pressed {
            opacity: 0.6;
        }
        """
    
    def _button_stylesheet(self, color, hover_color):
        """Generate button stylesheet"""
        return f"""
        QPushButton {{
            background-color: {color};
            border-radius: 5px;
            border: none;
            color: white;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: {hover_color};
        }}
        QPushButton:pressed {{
            background-color: #1A5276;
        }}
        QPushButton:disabled {{
            background-color: #BDC3C7;
        }}
        """
    
    def startup_lisa(self):
        """Initialize LISA in background"""
        def init():
            try:
                self.lisa = get_lisa()
                self.signals.on_status.emit("✅ LISA Ready - Say 'Lisa' to activate")
            except Exception as e:
                self.signals.on_error.emit(f"Startup error: {str(e)}")
        
        thread = threading.Thread(target=init, daemon=True)
        thread.start()
    
    def start_listening(self):
        """Start LISA listening"""
        if not self.lisa:
            QMessageBox.warning(self, "Warning", "LISA not initialized yet. Please wait...")
            return
        
        self.is_running = True
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.signals.on_status.emit("🎤 Listening for wake word...")
        
        def run_lisa():
            try:
                self.lisa.run()
            except Exception as e:
                self.signals.on_error.emit(f"Error: {str(e)}")
            finally:
                self.is_running = False
                self.start_btn.setEnabled(True)
                self.stop_btn.setEnabled(False)
                self.signals.on_status.emit("⏸ Paused - Click Start to resume")
        
        thread = threading.Thread(target=run_lisa, daemon=True)
        thread.start()
    
    def stop_listening(self):
        """Stop LISA listening"""
        self.is_running = False
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.signals.on_status.emit("⏸ Paused")
    
    def log_message(self, sender, message, color="#000000"):
        """Log message to output area"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        cursor = self.output_text.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.output_text.setTextCursor(cursor)
        
        # Format message
        html = f'<span style="color: #888; font-size: 9pt;">[{timestamp}]</span> '
        html += f'<span style="color: {color}; font-weight: bold;">{sender}:</span> '
        html += f'<span style="color: #2C3E50;">{message}</span><br>'
        
        self.output_text.insertHtml(html)
        self.output_text.verticalScrollBar().setValue(
            self.output_text.verticalScrollBar().maximum()
        )
    
    def _handle_command(self, command):
        """Handle command display"""
        self.log_message("🎙️ YOU", command, "#3498DB")
    
    def _handle_response(self, response, status):
        """Handle response display"""
        self.log_message("🤖 LISA", response, "#27AE60")
        self.signals.on_status.emit(status)
    
    def _handle_status(self, status):
        """Handle status update"""
        self.status_label.setText(f"Status: {status}")
        self.statusBar().showMessage(status)
    
    def _handle_error(self, error):
        """Handle error display"""
        self.log_message("❌ ERROR", error, "#E74C3C")
        QMessageBox.warning(self, "Error", error)
    
    def clear_history(self):
        """Clear message history"""
        self.output_text.clear()
        self.log_message("LISA", "🗑 History cleared")
    
    def closeEvent(self, event):
        """Handle window close"""
        reply = QMessageBox.question(
            self, 'Exit',
            'Are you sure you want to close LISA?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.is_running = False
            event.accept()
        else:
            event.ignore()


def run_gui():
    """Run LISA GUI"""
    app = QApplication(sys.argv)
    window = LISAGUIWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_gui()
