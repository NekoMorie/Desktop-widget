import os
import ctypes
import ctypes.wintypes

from PyQt6.QtWidgets import QMainWindow, QFrame, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt, QPoint, QRect, QFileInfo, QTimer, QEvent, pyqtSignal
from PyQt6.QtGui import QIcon, QCursor, QColor, QMouseEvent
from PyQt6.QtWidgets import QFileIconProvider

# Helper for extracting native Windows icons
def get_native_icon(file_path):
    if not file_path or not os.path.exists(file_path):
        return QIcon()
    try:
        file_info = QFileInfo(file_path)
        icon_provider = QFileIconProvider()
        return icon_provider.icon(file_info)
    except Exception as e:
        print(f"Error extracting icon: {e}")
        return QIcon()

# Helper for Windows Desktop Pinning
def set_desktop_parent(hwnd, pin=True):
    # Disabled Win32 SetParent to prevent widgets from disappearing/clipping behind the wallpaper
    # or on multi-monitor setups. The Qt WindowStaysOnBottomHint + Tool flags already keep the widgets
    # locked to the desktop bottom.
    pass



class ResizableFramelessWindow(QMainWindow):
    def __init__(self, widget_id, manager, title="Widget"):
        super().__init__()
        self.widget_id = widget_id
        self.manager = manager
        self.title_text = title
        
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnBottomHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        
        self.resize_margin = 12
        self.drag_position = None
        self.resize_direction = None
        self.is_pinned = False
        
        self.setMouseTracking(True)
        self.load_geometry()
        
    def load_geometry(self):
        config = self.manager.config
        w_config = config.get('widgets', {}).get(self.widget_id, {})
        
        x = w_config.get('x', 100)
        y = w_config.get('y', 100)
        w = w_config.get('width', self.default_width())
        h = w_config.get('height', self.default_height())
        
        self.setGeometry(x, y, w, h)
        
    def save_geometry(self):
        geom = self.geometry()
        if 'widgets' not in self.manager.config:
            self.manager.config['widgets'] = {}
        if self.widget_id not in self.manager.config['widgets']:
            self.manager.config['widgets'][self.widget_id] = {}
            
        self.manager.config['widgets'][self.widget_id].update({
            'x': geom.x(),
            'y': geom.y(),
            'width': geom.width(),
            'height': geom.height()
        })
        self.manager.save_config()
        
    def default_width(self):
        return 220
        
    def default_height(self):
        return 200
        
    def setup_base_ui(self, content_widget):
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(8, 8, 8, 8)
        
        self.wrapper_frame = QFrame()
        self.wrapper_frame.setObjectName("WrapperFrame")
        
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setColor(QColor(0, 0, 0, 100))
        shadow.setOffset(0, 3)
        self.wrapper_frame.setGraphicsEffect(shadow)
        
        self.wrapper_layout = QVBoxLayout(self.wrapper_frame)
        self.wrapper_layout.setContentsMargins(0, 0, 0, 0)
        self.wrapper_layout.setSpacing(0)
        
        # Edit Mode Header
        self.edit_overlay = QWidget()
        self.edit_overlay.setObjectName("EditOverlay")
        self.edit_overlay.setFixedHeight(24)
        self.edit_overlay.setStyleSheet("""
            #EditOverlay {
                background-color: rgba(0, 120, 215, 0.85);
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QLabel {
                color: white;
                font-size: 10px;
                font-weight: bold;
                padding-left: 6px;
            }
            QPushButton {
                background: transparent;
                border: none;
                color: white;
                font-size: 10px;
                font-weight: bold;
                width: 20px;
            }
            QPushButton:hover {
                background-color: rgba(255, 0, 0, 0.7);
            }
        """)
        
        overlay_layout = QHBoxLayout(self.edit_overlay)
        overlay_layout.setContentsMargins(0, 0, 0, 0)
        overlay_layout.setSpacing(2)
        
        self.overlay_title = QLabel(self.title_text)
        overlay_layout.addWidget(self.overlay_title)
        overlay_layout.addStretch()
        
        # Zoom Buttons in Header
        self.zoom_in_btn = QPushButton("➕")
        self.zoom_in_btn.setToolTip("Perbesar (atau tahan Ctrl + Scroll)")
        self.zoom_in_btn.setFixedWidth(20)
        self.zoom_in_btn.setStyleSheet("QPushButton:hover { background-color: rgba(255, 255, 255, 0.2); }")
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        overlay_layout.addWidget(self.zoom_in_btn)
        
        self.zoom_out_btn = QPushButton("➖")
        self.zoom_out_btn.setToolTip("Perkecil (atau tahan Ctrl + Scroll)")
        self.zoom_out_btn.setFixedWidth(20)
        self.zoom_out_btn.setStyleSheet("QPushButton:hover { background-color: rgba(255, 255, 255, 0.2); }")
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        overlay_layout.addWidget(self.zoom_out_btn)
        
        close_btn = QPushButton("✕")
        close_btn.clicked.connect(self.hide_widget)
        overlay_layout.addWidget(close_btn)
        
        self.wrapper_layout.addWidget(self.edit_overlay)
        self.wrapper_layout.addWidget(content_widget)
        
        self.main_layout.addWidget(self.wrapper_frame)
        
        container = QWidget()
        container.setLayout(self.main_layout)
        self.setCentralWidget(container)
        self.update_style()
        
    def zoom_in(self):
        geom = self.geometry()
        new_w = int(geom.width() * 1.1)
        new_h = int(geom.height() * 1.1)
        self.setGeometry(geom.x(), geom.y(), new_w, new_h)
        self.save_geometry()
        
    def zoom_out(self):
        geom = self.geometry()
        new_w = int(geom.width() * 0.9)
        new_h = int(geom.height() * 0.9)
        
        min_w = self.default_width()
        min_h = self.default_height()
        if new_w >= min_w and new_h >= min_h:
            self.setGeometry(geom.x(), geom.y(), new_w, new_h)
            self.save_geometry()
            
    def wheelEvent(self, event):
        if self.is_pinned:
            return
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            geom = self.geometry()
            x, y, w, h = geom.x(), geom.y(), geom.width(), geom.height()
            
            factor = 1.05 if delta > 0 else 0.95
            
            new_w = int(w * factor)
            new_h = int(h * factor)
            
            min_w = self.default_width()
            min_h = self.default_height()
            
            if new_w >= min_w and new_h >= min_h:
                self.setGeometry(x, y, new_w, new_h)
                self.save_geometry()
                event.accept()
                return
        super().wheelEvent(event)
        
    def hide_widget(self):
        self.manager.toggle_widget_off_from_ui(self.widget_id)
        
    def update_style(self):
        if self.is_pinned:
            self.edit_overlay.hide()
            if self.widget_id in ("clock", "music", "launcher") or self.widget_id.startswith("launcher_category_"):
                self.wrapper_frame.setStyleSheet("""
                    #WrapperFrame {
                        background-color: transparent;
                        border: none;
                    }
                """)
            else:
                self.wrapper_frame.setStyleSheet("""
                    #WrapperFrame {
                        background-color: rgba(18, 20, 26, 0.70);
                        border: 1px solid rgba(255, 255, 255, 0.10);
                        border-radius: 12px;
                    }
                """)
        else:
            self.edit_overlay.show()
            self.wrapper_frame.setStyleSheet("""
                #WrapperFrame {
                    background-color: rgba(30, 30, 42, 0.6);
                    border: 1.5px dashed rgba(0, 120, 215, 0.7);
                    border-radius: 12px;
                }
            """)
            
    def set_pinned_state(self, pin):
        self.is_pinned = pin
        self.save_geometry()
        self.update_style()
            
    def changeEvent(self, event):
        if event.type() == QEvent.Type.WindowStateChange:
            if self.isMinimized() and self.is_pinned:
                QTimer.singleShot(0, self.showNormal)
        super().changeEvent(event)

    def nativeEvent(self, event_type, message):
        try:
            if event_type == b'windows_generic_MSG' and message:
                addr = int(message)
                if addr != 0:
                    msg = ctypes.wintypes.MSG.from_address(addr)
                    if msg.message == 0x0084:  # WM_NCHITTEST
                        if not hasattr(self, 'is_pinned') or self.is_pinned:
                            return False, 0
                            
                        x = ctypes.c_short(msg.lParam & 0xFFFF).value
                        y = ctypes.c_short((msg.lParam >> 16) & 0xFFFF).value
                        
                        local_pos = self.mapFromGlobal(QPoint(x, y))
                        lx = local_pos.x()
                        ly = local_pos.y()
                        
                        w = self.width()
                        h = self.height()
                        margin = getattr(self, 'resize_margin', 12)
                        
                        left = lx < margin
                        right = lx > w - margin
                        top = ly < margin
                        bottom = ly > h - margin
                        
                        # Top header bar (24px height + 8px layout margin = 32px)
                        is_header = ly < 32 and not (left or right or top or bottom)
                        
                        if left and top: return True, 13     # HTTOPLEFT
                        if right and top: return True, 14    # HTTOPRIGHT
                        if left and bottom: return True, 16  # HTBOTTOMLEFT
                        if right and bottom: return True, 17 # HTBOTTOMRIGHT
                        if left: return True, 10             # HTLEFT
                        if right: return True, 11            # HTRIGHT
                        if top: return True, 12              # HTTOP
                        if bottom: return True, 15           # HTBOTTOM
                        if is_header: return True, 2         # HTCAPTION
        except Exception as e:
            print(f"Exception in nativeEvent: {e}")
                
        return False, 0

    def moveEvent(self, event):
        super().moveEvent(event)
        if not self.is_pinned and hasattr(self, 'manager'):
            self.save_geometry()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not self.is_pinned and hasattr(self, 'manager'):
            self.save_geometry()

