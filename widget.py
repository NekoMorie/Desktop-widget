import sys
import os
import json
import ctypes
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QPushButton, QLineEdit,
                             QSystemTrayIcon, QMenu, QFrame, QCheckBox)
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QBrush, QColor, QFont, QPen, QMouseEvent
from PyQt6.QtNetwork import QTcpServer, QHostAddress

# Import our custom modular widgets from the package
from widgets import (ClockWidget, SystemMonitorWidget, WeatherWidget,
                     AppLauncherWidget, QuickAccessWidget, TodoWidget, MusicWidget)

def get_app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(get_app_dir(), "widget_config.json")

class WidgetManager(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Window)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        self.active_widgets = {}
        self.checkboxes = {}
        
        # Debounced saving timer
        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(self.real_save_config)
        
        # Connect to aboutToQuit to ensure we save on exit
        QApplication.instance().aboutToQuit.connect(lambda: self.save_config(immediate=True))
        
        # Load global configuration
        self.load_config()
        
        self.init_ui()
        self.setup_tray()
        
        # Start active widgets
        for widget_id in ["clock", "system", "weather", "launcher", "quick_access", "todo", "music"]:
            w_config = self.config.get('widgets', {}).get(widget_id, {})
            is_active = w_config.get('active', True) if widget_id in ("clock", "system", "weather", "launcher") else w_config.get('active', False)
            if is_active:
                self.toggle_widget(widget_id, True)
                if widget_id in self.checkboxes:
                    self.checkboxes[widget_id].setChecked(True)
                    
        # Apply global lock state
        self.set_global_lock_state(self.is_pinned)
        
        # Start TCP server for single instance control
        self.setup_single_instance_server()
        
    def load_config(self):
        self.config = {}
        self.apps_list = []
        self.tasks_list = []
        self.weather_city = "Bogor"
        self.is_pinned = False
        
        bak_file = CONFIG_FILE + ".bak"
        candidates = [CONFIG_FILE, bak_file]
        loaded = False
        
        for filepath in candidates:
            if os.path.exists(filepath):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        self.config = json.load(f)
                        self.apps_list = self.config.get('apps', [])
                        self.tasks_list = self.config.get('tasks', [])
                        self.weather_city = self.config.get('city', 'Bogor')
                        self.is_pinned = self.config.get('pinned', False)
                        loaded = True
                        print(f"Successfully loaded config from {filepath}")
                        break
                except Exception as e:
                    print(f"Error reading config from {filepath}: {e}")
                    # If the primary CONFIG_FILE exists but is corrupted, back it up so user doesn't lose it
                    if filepath == CONFIG_FILE:
                        try:
                            import time
                            corrupted_backup = CONFIG_FILE + f".corrupted_{int(time.time())}"
                            os.replace(CONFIG_FILE, corrupted_backup)
                            print(f"Corrupted config moved to {corrupted_backup}")
                        except Exception as backup_err:
                            print(f"Failed to move corrupted config: {backup_err}")
                
        # Defaults
        if not self.apps_list:
            self.apps_list = [
                {"name": "Chrome", "path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "icon": ""},
                {"name": "VS Code", "path": os.path.expandvars("~\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe"), "icon": ""},
                {"name": "Notepad", "path": "C:\\Windows\\notepad.exe", "icon": ""},
                {"name": "CMD", "path": "C:\\Windows\\System32\\cmd.exe", "icon": ""}
            ]
        if not self.tasks_list:
            self.tasks_list = [
                {"text": "Tulis Laporan Thesis", "done": False},
                {"text": "Konfigurasi Desktop Widget", "done": True}
            ]
            
    def save_config(self, immediate=False):
        if immediate:
            self.save_timer.stop()
            self.real_save_config()
        else:
            self.save_timer.start(1000) # Save after 1 second of inactivity
            
    def real_save_config(self):
        self.config['apps'] = self.apps_list
        self.config['tasks'] = self.tasks_list
        self.config['city'] = self.weather_city
        self.config['pinned'] = self.is_pinned
        
        tmp_file = CONFIG_FILE + ".tmp"
        bak_file = CONFIG_FILE + ".bak"
        try:
            # Write to a temporary file first
            with open(tmp_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4)
                
            # If the current config file exists, back it up
            if os.path.exists(CONFIG_FILE):
                try:
                    import shutil
                    shutil.copy2(CONFIG_FILE, bak_file)
                except Exception as backup_err:
                    print(f"Error creating backup config: {backup_err}")
                    
            # Atomic replace the config file
            os.replace(tmp_file, CONFIG_FILE)
        except Exception as e:
            print(f"Error saving config file: {e}")
            if os.path.exists(tmp_file):
                try:
                    os.remove(tmp_file)
                except Exception:
                    pass
            
    def init_ui(self):
        self.setStyleSheet("""
            #ManagerCentral {
                background-color: rgba(22, 22, 32, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
            }
            QLabel {
                color: #ffffff;
                font-family: "Segoe UI", sans-serif;
            }
            QLabel#Title {
                font-size: 15px;
                font-weight: bold;
            }
            QFrame.WidgetRow {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }
            QCheckBox {
                color: #ffffff;
                font-size: 12px;
                font-weight: 500;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 3px;
                background: transparent;
            }
            QCheckBox::indicator:checked {
                background-color: #0078d7;
                border-color: #0078d7;
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 6px;
                color: #ffffff;
                padding: 4px 10px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.18);
            }
            QPushButton#CloseBtn {
                background-color: transparent;
                border: none;
                font-size: 14px;
                width: 20px;
                color: rgba(255, 255, 255, 0.7);
            }
            QPushButton#CloseBtn:hover {
                background-color: #e81123;
                color: white;
                border-radius: 4px;
            }
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                color: #ffffff;
                padding: 4px 8px;
                font-size: 12px;
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(8, 8, 8, 8)
        
        central = QWidget()
        central.setObjectName("ManagerCentral")
        central_layout = QVBoxLayout(central)
        central_layout.setContentsMargins(15, 12, 15, 15)
        central_layout.setSpacing(12)
        
        # Header
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        self.title_lbl = QLabel("⚙️ WIDGET MANAGER")
        self.title_lbl.setObjectName("Title")
        header.addWidget(self.title_lbl)
        header.addStretch()
        
        min_btn = QPushButton("🗕")
        min_btn.setFixedWidth(20)
        min_btn.clicked.connect(self.showMinimized)
        header.addWidget(min_btn)
        
        close_btn = QPushButton("✕")
        close_btn.setObjectName("CloseBtn")
        close_btn.clicked.connect(self.hide)
        header.addWidget(close_btn)
        central_layout.addLayout(header)
        
        desc = QLabel("Aktifkan widget dan posisikan di desktop sesuai keinginan Anda.")
        desc.setStyleSheet("color: rgba(255, 255, 255, 0.6); font-size: 11px;")
        central_layout.addWidget(desc)
        
        # Widget items list
        self.list_widget = QWidget()
        list_layout = QVBoxLayout(self.list_widget)
        list_layout.setContentsMargins(0, 0, 0, 0)
        list_layout.setSpacing(8)
        
        self.add_widget_row("clock", "🕒 Jam & Tanggal", list_layout)
        self.add_widget_row("system", "⚙️ Monitor Sistem", list_layout)
        self.add_widget_row("weather", "⛅ Cuaca Muscat/Bogor", list_layout)
        self.add_widget_row("launcher", "🚀 Launcher Aplikasi", list_layout)
        self.add_widget_row("quick_access", "📁 Akses Cepat", list_layout)
        self.add_widget_row("todo", "✅ Daftar Tugas", list_layout)
        self.add_widget_row("music", "🎵 Wave Musik", list_layout)
        
        central_layout.addWidget(self.list_widget)
        
        # Global Buttons
        btn_layout = QHBoxLayout()
        self.lock_toggle_btn = QPushButton("🔒 Kunci Semua Widget")
        self.lock_toggle_btn.setStyleSheet("background-color: #0078d7; font-weight: bold; padding: 6px 12px;")
        self.lock_toggle_btn.clicked.connect(self.toggle_global_lock)
        btn_layout.addWidget(self.lock_toggle_btn)
        central_layout.addLayout(btn_layout)
        
        # Global settings (Weather City)
        city_layout = QHBoxLayout()
        city_layout.setSpacing(6)
        city_layout.addWidget(QLabel("Kota Cuaca:"))
        self.city_input = QLineEdit(self.weather_city)
        self.city_input.setFixedWidth(100)
        city_layout.addWidget(self.city_input)
        apply_city_btn = QPushButton("Terapkan")
        apply_city_btn.clicked.connect(self.apply_city_name)
        city_layout.addWidget(apply_city_btn)
        city_layout.addStretch()
        central_layout.addLayout(city_layout)
        
        main_layout.addWidget(central)
        
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)
        
        # Resize/drag variables
        self.drag_position = None
        self.setFixedSize(380, 440)
        
    def add_widget_row(self, widget_id, label_text, parent_layout):
        row = QFrame()
        row.setProperty("class", "WidgetRow")
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(10, 6, 10, 6)
        
        chk = QCheckBox(label_text)
        chk.stateChanged.connect(lambda state, wid=widget_id: self.toggle_widget(wid, state == 2))
        self.checkboxes[widget_id] = chk
        row_layout.addWidget(chk)
        
        row_layout.addStretch()
        
        reset_btn = QPushButton("Reset Posisi")
        reset_btn.clicked.connect(lambda checked, wid=widget_id: self.reset_widget_position(wid))
        row_layout.addWidget(reset_btn)
        
        parent_layout.addWidget(row)
        
    def toggle_widget(self, widget_id, active):
        if 'widgets' not in self.config:
            self.config['widgets'] = {}
        if widget_id not in self.config['widgets']:
            self.config['widgets'][widget_id] = {}
            
        self.config['widgets'][widget_id]['active'] = active
        self.save_config()
        
        if active:
            if widget_id not in self.active_widgets:
                if widget_id == "clock":
                    w = ClockWidget(widget_id, self)
                elif widget_id == "system":
                    w = SystemMonitorWidget(widget_id, self)
                elif widget_id == "weather":
                    w = WeatherWidget(widget_id, self)
                elif widget_id == "launcher":
                    w = AppLauncherWidget(widget_id, self)
                elif widget_id == "quick_access":
                    w = QuickAccessWidget(widget_id, self)
                elif widget_id == "todo":
                    w = TodoWidget(widget_id, self)
                elif widget_id == "music":
                    w = MusicWidget(widget_id, self)
                    
                self.active_widgets[widget_id] = w
                w.set_pinned_state(self.is_pinned)
                w.show()
        else:
            if widget_id in self.active_widgets:
                w = self.active_widgets.pop(widget_id)
                w.close()
                w.deleteLater()
                
    def toggle_widget_off_from_ui(self, widget_id):
        if widget_id in self.checkboxes:
            self.checkboxes[widget_id].setChecked(False)
            
    def reset_widget_position(self, widget_id):
        if widget_id in self.active_widgets:
            w = self.active_widgets[widget_id]
            screen = QApplication.primaryScreen().geometry()
            cx = (screen.width() - w.width()) // 2
            cy = (screen.height() - w.height()) // 2
            w.move(cx, cy)
            w.save_geometry()
            
    def toggle_global_lock(self):
        self.set_global_lock_state(not self.is_pinned)
        
    def set_global_lock_state(self, pin):
        self.is_pinned = pin
        self.save_config()
        
        if pin:
            self.lock_toggle_btn.setText("🔓 Buka Kunci Jendela")
            self.lock_toggle_btn.setStyleSheet("background-color: #f44336; font-weight: bold; padding: 6px 12px;")
            self.lock_action.setChecked(True)
        else:
            self.lock_toggle_btn.setText("🔒 Kunci Semua Widget")
            self.lock_toggle_btn.setStyleSheet("background-color: #0078d7; font-weight: bold; padding: 6px 12px;")
            self.lock_action.setChecked(False)
            
        for w in self.active_widgets.values():
            w.set_pinned_state(pin)
            
    def apply_city_name(self):
        city = self.city_input.text().strip()
        if city:
            self.weather_city = city
            self.save_config()
            if "weather" in self.active_widgets:
                self.active_widgets["weather"].weather_city = city
                self.active_widgets["weather"].weather_desc_lbl.setText("📍 Memperbarui...")
                self.active_widgets["weather"].update_weather()

    # Drag Manager Control
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            child = self.childAt(event.position().toPoint())
            if child is None or child.objectName() in ("ManagerCentral", "Title") or isinstance(child, QLabel):
                self.drag_position = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.drag_position = None

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.drag_position and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_position)
            event.accept()

    # System Tray Configuration
    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        
        icon_pixmap = QPixmap(32, 32)
        icon_pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(icon_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(QColor(0, 120, 215)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, 32, 32, 8, 8)
        painter.setPen(QPen(QColor(255, 255, 255)))
        font = QFont("Segoe UI", 16, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(icon_pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "W")
        painter.end()
        self.tray_icon.setIcon(QIcon(icon_pixmap))
        
        tray_menu = QMenu()
        
        show_action = tray_menu.addAction("Tampilkan Manager")
        show_action.triggered.connect(self.show_manager)
        
        self.lock_action = tray_menu.addAction("Kunci Semua Widget")
        self.lock_action.setCheckable(True)
        self.lock_action.setChecked(self.is_pinned)
        self.lock_action.triggered.connect(self.set_global_lock_state)
        
        tray_menu.addSeparator()
        
        exit_action = tray_menu.addAction("Keluar (Tutup Semua)")
        exit_action.triggered.connect(self.close_all_app)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.on_tray_activated)
        self.tray_icon.show()
        
    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_manager()
            
    def show_manager(self):
        self.show()
        self.raise_()
        self.activateWindow()
        
    def close_all_app(self):
        for w in list(self.active_widgets.values()):
            w.close()
        self.tray_icon.hide()
        self.save_config(immediate=True)
        QApplication.quit()
        sys.exit(0)

    def closeEvent(self, event):
        self.save_config(immediate=True)
        super().closeEvent(event)

    def setup_single_instance_server(self):
        self.instance_server = QTcpServer(self)
        if self.instance_server.listen(QHostAddress("127.0.0.1"), 49832):
            self.instance_server.newConnection.connect(self.handle_instance_connection)

    def handle_instance_connection(self):
        socket = self.instance_server.nextPendingConnection()
        if socket:
            socket.readyRead.connect(lambda s=socket: self.handle_socket_message(s))

    def handle_socket_message(self, socket):
        data = socket.readAll().data().decode().strip()
        if data == "show":
            self.show_manager()
        socket.disconnectFromHost()


if __name__ == "__main__":
    import socket
    # Try to connect to the running instance
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.connect(("127.0.0.1", 49832))
        s.sendall(b"show")
        s.close()
        sys.exit(0)
    except socket.error:
        s.close()

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    
    manager = WidgetManager()
    manager.show()
    
    sys.exit(app.exec())