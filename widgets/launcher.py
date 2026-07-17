import os
import uuid
import subprocess
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, 
                             QPushButton, QLineEdit, QFileDialog, QDialog, QScrollArea, QMenu, QFrame)
from PyQt6.QtCore import Qt, QTimer, QPoint, QFileInfo, pyqtSignal
from PyQt6.QtGui import QPixmap, QColor, QPainter, QFont, QMouseEvent
from .base import ResizableFramelessWindow, get_native_icon

# Dialog to Add/Edit Apps / Shortcuts
class AddAppDialog(QDialog):
    def __init__(self, app_data=None, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.app_data = app_data
        self.result_data = None
        self.init_ui()
        
    def init_ui(self):
        central = QWidget(self)
        central.setObjectName("DialogCentral")
        central.setStyleSheet("""
            #DialogCentral {
                background-color: rgba(26, 26, 36, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
            }
            QLabel {
                color: #ffffff;
                font-family: "Segoe UI", sans-serif;
                font-size: 12px;
            }
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                color: #ffffff;
                padding: 6px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #0078d7;
                background-color: rgba(255, 255, 255, 0.12);
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 6px;
                color: #ffffff;
                padding: 6px 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.18);
            }
            QPushButton#SaveBtn {
                background-color: #0078d7;
                border: none;
            }
            QPushButton#SaveBtn:hover {
                background-color: #1084e3;
            }
            QPushButton#CancelBtn {
                background-color: transparent;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            QPushButton#CancelBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
            }
        """)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)
        
        title_text = "Edit Shortcut" if self.app_data else "Tambah Shortcut"
        title_label = QLabel(title_text)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        main_layout.addWidget(title_label)
        
        form_layout = QGridLayout()
        form_layout.setSpacing(8)
        
        form_layout.addWidget(QLabel("Nama Shortcut:"), 0, 0)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Contoh: Google Chrome")
        form_layout.addWidget(self.name_input, 0, 1, 1, 2)
        
        form_layout.addWidget(QLabel("Path / URL:"), 1, 0)
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Contoh: C:\\Program Files\\... atau https://google.com")
        form_layout.addWidget(self.path_input, 1, 1)
        self.browse_path_btn = QPushButton("Cari...")
        self.browse_path_btn.clicked.connect(self.browse_path)
        form_layout.addWidget(self.browse_path_btn, 1, 2)
        
        form_layout.addWidget(QLabel("Icon Custom (Opsional):"), 2, 0)
        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("Contoh: C:\\Users\\...\\icon.png")
        form_layout.addWidget(self.icon_input, 2, 1)
        self.browse_icon_btn = QPushButton("Cari...")
        self.browse_icon_btn.clicked.connect(self.browse_icon)
        form_layout.addWidget(self.browse_icon_btn, 2, 2)
        
        main_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.cancel_btn = QPushButton("Batal")
        self.cancel_btn.setObjectName("CancelBtn")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Simpan")
        self.save_btn.setObjectName("SaveBtn")
        self.save_btn.clicked.connect(self.save_data)
        btn_layout.addWidget(self.save_btn)
        
        main_layout.addLayout(btn_layout)
        
        if self.app_data:
            self.name_input.setText(self.app_data.get('name', ''))
            self.path_input.setText(self.app_data.get('path', ''))
            self.icon_input.setText(self.app_data.get('icon', ''))
            
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(central)
        
        self.setFixedSize(400, 220)
        
    def browse_path(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Aplikasi atau File", "", "Applications (*.exe *.lnk);;All Files (*.*)"
        )
        if file_path:
            self.path_input.setText(file_path.replace("/", "\\"))
            if not self.name_input.text():
                name = QFileInfo(file_path).baseName()
                self.name_input.setText(name)
                
    def browse_icon(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Icon Image", "", "Images (*.png *.jpg *.jpeg *.ico);;All Files (*.*)"
        )
        if file_path:
            self.icon_input.setText(file_path.replace("/", "\\"))
            
    def save_data(self):
        name = self.name_input.text().strip()
        path = self.path_input.text().strip()
        icon = self.icon_input.text().strip()
        
        if not name or not path:
            self.name_input.setStyleSheet("border: 1px solid red;")
            self.path_input.setStyleSheet("border: 1px solid red;")
            return
            
        self.result_data = {
            'name': name,
            'path': path,
            'icon': icon
        }
        self.accept()


# Dialog to Add/Edit Categories
class AddCategoryDialog(QDialog):
    def __init__(self, category_data=None, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.category_data = category_data
        self.result_data = None
        self.init_ui()
        
    def init_ui(self):
        central = QWidget(self)
        central.setObjectName("DialogCentral")
        central.setStyleSheet("""
            #DialogCentral {
                background-color: rgba(26, 26, 36, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 12px;
            }
            QLabel {
                color: #ffffff;
                font-family: "Segoe UI", sans-serif;
                font-size: 12px;
            }
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                color: #ffffff;
                padding: 6px;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 1px solid #0078d7;
                background-color: rgba(255, 255, 255, 0.12);
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 6px;
                color: #ffffff;
                padding: 6px 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.18);
            }
            QPushButton#SaveBtn {
                background-color: #0078d7;
                border: none;
            }
            QPushButton#SaveBtn:hover {
                background-color: #1084e3;
            }
            QPushButton#CancelBtn {
                background-color: transparent;
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            QPushButton#CancelBtn:hover {
                background-color: rgba(255, 255, 255, 0.08);
            }
        """)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)
        
        title_text = "Edit Kategori" if self.category_data else "Tambah Kategori"
        title_label = QLabel(title_text)
        title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ffffff;")
        main_layout.addWidget(title_label)
        
        form_layout = QGridLayout()
        form_layout.setSpacing(8)
        
        form_layout.addWidget(QLabel("Nama Kategori:"), 0, 0)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Contoh: Kerja, Game, Utility")
        form_layout.addWidget(self.name_input, 0, 1, 1, 2)
        
        form_layout.addWidget(QLabel("Icon (Emoji / Gambar):"), 1, 0)
        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("Masukkan emoji (misal 💼) atau cari file gambar")
        form_layout.addWidget(self.icon_input, 1, 1)
        self.browse_icon_btn = QPushButton("Cari...")
        self.browse_icon_btn.clicked.connect(self.browse_icon)
        form_layout.addWidget(self.browse_icon_btn, 1, 2)
        
        main_layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.cancel_btn = QPushButton("Batal")
        self.cancel_btn.setObjectName("CancelBtn")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("Simpan")
        self.save_btn.setObjectName("SaveBtn")
        self.save_btn.clicked.connect(self.save_data)
        btn_layout.addWidget(self.save_btn)
        
        main_layout.addLayout(btn_layout)
        
        if self.category_data:
            self.name_input.setText(self.category_data.get('name', ''))
            self.icon_input.setText(self.category_data.get('icon', ''))
            
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(central)
        
        self.setFixedSize(400, 180)
        
    def browse_icon(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Icon Gambar", "", "Images (*.png *.jpg *.jpeg *.ico);;All Files (*.*)"
        )
        if file_path:
            self.icon_input.setText(file_path.replace("/", "\\"))
            
    def save_data(self):
        name = self.name_input.text().strip()
        icon = self.icon_input.text().strip()
        
        if not name:
            self.name_input.setStyleSheet("border: 1px solid red;")
            return
            
        if not icon:
            icon = "📂"
            
        self.result_data = {
            'name': name,
            'icon': icon,
        }
        if self.category_data:
            self.result_data['id'] = self.category_data.get('id')
            self.result_data['apps'] = self.category_data.get('apps', [])
        else:
            self.result_data['id'] = str(uuid.uuid4())
            self.result_data['apps'] = []
            
        self.accept()


# Clickable Shortcut / App Card Widget
class AppCardWidget(QWidget):
    clicked = pyqtSignal()
    right_clicked = pyqtSignal(QPoint)
    
    def __init__(self, name, path, icon_path, index, parent=None):
        super().__init__(parent)
        self.setObjectName("AppCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(76, 80)
        self.index = index
        self.name = name
        self.path = path
        self.icon_path = icon_path
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(40, 40)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        pixmap = None
        if self.icon_path and os.path.exists(self.icon_path):
            pixmap = QPixmap(self.icon_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.icon_label.setPixmap(pixmap)
        elif self.path:
            if self.path.startswith("http://") or self.path.startswith("https://"):
                self.icon_label.setText("🌐")
                self.icon_label.setStyleSheet("font-size: 24px; font-family: 'Segoe UI Emoji';")
            else:
                qicon = get_native_icon(self.path)
                if not qicon.isNull():
                    pixmap = qicon.pixmap(40, 40)
                    self.icon_label.setPixmap(pixmap)
                else:
                    self.icon_label.setText("🚀")
                    self.icon_label.setStyleSheet("font-size: 24px; font-family: 'Segoe UI Emoji';")
        else:
            self.icon_label.setText("🚀")
            self.icon_label.setStyleSheet("font-size: 24px; font-family: 'Segoe UI Emoji';")
            
        layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.name_label = QLabel(self.name)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-size: 10px; font-weight: 500; color: #ffffff;")
        self.name_label.setFixedWidth(66)
        self.name_label.setWordWrap(True)
        layout.addWidget(self.name_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit(event.globalPosition().toPoint())


# Add Application Placeholder Card
class AddAppCardWidget(QWidget):
    clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("AddAppCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(76, 80)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_label = QLabel("➕")
        self.icon_label.setStyleSheet("font-size: 16px; color: rgba(255, 255, 255, 0.6);")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.text_label = QLabel("Tambah")
        self.text_label.setStyleSheet("font-size: 10px; color: rgba(255, 255, 255, 0.6);")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.text_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()


# Clickable Category Card Widget
class CategoryCardWidget(QWidget):
    clicked = pyqtSignal()
    right_clicked = pyqtSignal(QPoint)
    
    def __init__(self, name, icon_path, index, parent=None):
        super().__init__(parent)
        self.setObjectName("CategoryCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(76, 80)
        self.index = index
        self.name = name
        self.icon_path = icon_path
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(40, 40)
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        pixmap = None
        if self.icon_path and os.path.exists(self.icon_path):
            pixmap = QPixmap(self.icon_path).scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.icon_label.setPixmap(pixmap)
        else:
            emoji = self.icon_path if self.icon_path else "📂"
            self.icon_label.setText(emoji)
            self.icon_label.setStyleSheet("font-size: 24px; font-family: 'Segoe UI Emoji';")
            
        layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.name_label = QLabel(self.name)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setStyleSheet("font-size: 10px; font-weight: 500; color: #ffffff;")
        self.name_label.setFixedWidth(66)
        self.name_label.setWordWrap(True)
        layout.addWidget(self.name_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit(event.globalPosition().toPoint())


# Add Category Placeholder Card
class AddCategoryCardWidget(QWidget):
    clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("AddCategoryCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(76, 80)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.icon_label = QLabel("➕")
        self.icon_label.setStyleSheet("font-size: 16px; color: rgba(255, 255, 255, 0.6);")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.icon_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
        self.text_label = QLabel("Kategori")
        self.text_label.setStyleSheet("font-size: 10px; color: rgba(255, 255, 255, 0.6);")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.text_label, alignment=Qt.AlignmentFlag.AlignCenter)
        
    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()


# Category Folder Widget - dynamically opened window showing shortcuts for a category
class CategoryFolderWidget(ResizableFramelessWindow):
    def __init__(self, category_id, manager, launcher_widget):
        self.category_id = category_id
        self.launcher_widget = launcher_widget
        self.category_data = self.get_category_data()
        
        # Determine title
        title = self.category_data.get('name', 'Kategori')
        super().__init__(f"launcher_category_{category_id}", manager, f"Folder: {title}")
        
        # Enable Drag & Drop
        self.setAcceptDrops(True)
        
        content = QWidget()
        content.setStyleSheet("""
            #AppCard, #AddAppCard {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }
            #AppCard:hover, #AddAppCard:hover {
                background-color: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        
        # Sub-header inside content (instantiated but hidden to keep variable references intact)
        self.title_lbl = QLabel(f"📂 {title.upper()}")

        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("background: transparent; border: none;")
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.grid_content = QWidget()
        self.grid_layout = QGridLayout(self.grid_content)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(8)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        self.scroll_area.setWidget(self.grid_content)
        layout.addWidget(self.scroll_area)
        
        self.setup_base_ui(content)
        
        self.grid_timer = QTimer(self)
        self.grid_timer.setSingleShot(True)
        self.grid_timer.timeout.connect(self.update_apps_grid)
        self.update_apps_grid()
        
    def default_width(self): return 350
    def default_height(self): return 250
    
    def get_category_data(self):
        for cat in self.launcher_widget.categories:
            if cat.get('id') == self.category_id:
                return cat
        # Fallback if not found
        return {"id": self.category_id, "name": "Kategori", "icon": "📂", "apps": []}

    def update_category_title(self, name):
        self.title_lbl.setText(f"📂 {name.upper()}")
        self.overlay_title.setText(f"Folder: {name}")
        
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.grid_timer.start(50)
        
    def hide_widget(self):
        # Override parent method to close this dynamic window properly
        self.close()
        
    def closeEvent(self, event):
        # Remove from parent launcher open_folders
        if self.category_id in self.launcher_widget.open_folders:
            self.launcher_widget.open_folders.pop(self.category_id)
        # Remove from manager active_widgets
        widget_key = f"folder_{self.category_id}"
        if widget_key in self.manager.active_widgets:
            self.manager.active_widgets.pop(widget_key)
        super().closeEvent(event)
        
    def update_apps_grid(self):
        # Clean current layout
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Recalculate columns
        viewport_width = self.scroll_area.viewport().width()
        if viewport_width <= 0:
            viewport_width = self.width() - 32
        col_width = 80
        cols = max(1, viewport_width // col_width)
        
        row = 0
        col = 0
        apps = self.category_data.get('apps', [])
        for idx, app in enumerate(apps):
            app_card = AppCardWidget(app['name'], app['path'], app['icon'], idx)
            app_card.clicked.connect(lambda p=app['path']: self.launcher_widget.launch_app(p))
            app_card.right_clicked.connect(self.show_app_context_menu)
            self.grid_layout.addWidget(app_card, row, col)
            col += 1
            if col >= cols:
                col = 0
                row += 1
                
        add_card = AddAppCardWidget()
        add_card.clicked.connect(self.show_add_app_dialog)
        self.grid_layout.addWidget(add_card, row, col)
        
    def show_add_app_dialog(self):
        dialog = AddAppDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.category_data.setdefault('apps', []).append(dialog.result_data)
            self.manager.save_config()
            self.update_apps_grid()
            
    def show_app_context_menu(self, global_pos):
        sender = self.sender()
        if not isinstance(sender, AppCardWidget):
            return
            
        index = sender.index
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1a24;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 6px;
                color: white;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: rgba(255, 255, 255, 0.1);
            }
        """)
        
        run_act = menu.addAction("Jalankan")
        edit_act = menu.addAction("Edit")
        delete_act = menu.addAction("Hapus")
        
        action = menu.exec(global_pos)
        if action == run_act:
            self.launcher_widget.launch_app(sender.path)
        elif action == edit_act:
            dialog = AddAppDialog(app_data=self.category_data['apps'][index], parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.category_data['apps'][index] = dialog.result_data
                self.manager.save_config()
                self.update_apps_grid()
        elif action == delete_act:
            self.category_data['apps'].pop(index)
            self.manager.save_config()
            self.update_apps_grid()

    # Drag & Drop to add files as shortcuts
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            added_any = False
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                if file_path:
                    file_path = file_path.replace("/", "\\")
                    name = QFileInfo(file_path).baseName()
                    if not name:
                        name = os.path.basename(file_path)
                    shortcut = {
                        'name': name,
                        'path': file_path,
                        'icon': ''
                    }
                    self.category_data.setdefault('apps', []).append(shortcut)
                    added_any = True
            if added_any:
                self.manager.save_config()
                self.update_apps_grid()
            event.acceptProposedAction()


# Launcher Widget itself (Category view initially)
class AppLauncherWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Launcher Kategori")
        
        # Tracks dynamic category folder widgets currently open
        self.open_folders = {}
        
        # Load and migrate categories config
        if 'categories' not in self.manager.config:
            self.manager.config['categories'] = []
            
        if not self.manager.config['categories'] and self.manager.apps_list:
            # Migrate legacy apps
            self.manager.config['categories'] = [
                {
                    "id": "default",
                    "name": "Utama",
                    "icon": "🚀",
                    "apps": self.manager.apps_list.copy()
                }
            ]
            self.manager.save_config()
            
        # Ensure all existing categories have an id
        save_needed = False
        for cat in self.manager.config['categories']:
            if 'id' not in cat:
                cat['id'] = str(uuid.uuid4())
                save_needed = True
        if save_needed:
            self.manager.save_config()
            
        self.categories = self.manager.config['categories']
        
        content = QWidget()
        content.setStyleSheet("""
            #CategoryCard, #AddCategoryCard {
                background-color: rgba(255, 255, 255, 0.04);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 8px;
            }
            #CategoryCard:hover, #AddCategoryCard:hover {
                background-color: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
        """)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        
        # Title label removed for minimal look

        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("background: transparent; border: none;")
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        self.grid_content = QWidget()
        self.grid_layout = QGridLayout(self.grid_content)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(8)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        self.scroll_area.setWidget(self.grid_content)
        layout.addWidget(self.scroll_area)
        
        self.setup_base_ui(content)
        
        self.grid_timer = QTimer(self)
        self.grid_timer.setSingleShot(True)
        self.grid_timer.timeout.connect(self.update_categories_grid)
        self.update_categories_grid()
        
    def default_width(self): return 350
    def default_height(self): return 250
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.grid_timer.start(50)
        
    def closeEvent(self, event):
        # Close all open category folder windows when the main launcher is closed
        for folder in list(self.open_folders.values()):
            folder.close()
        super().closeEvent(event)
        
    def update_categories_grid(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        viewport_width = self.scroll_area.viewport().width()
        if viewport_width <= 0:
            viewport_width = self.width() - 32
        col_width = 80
        cols = max(1, viewport_width // col_width)
        
        row = 0
        col = 0
        for idx, cat in enumerate(self.categories):
            cat_card = CategoryCardWidget(cat['name'], cat['icon'], idx)
            cat_card.clicked.connect(lambda cid=cat['id']: self.open_category_folder(cid))
            cat_card.right_clicked.connect(self.show_category_context_menu)
            self.grid_layout.addWidget(cat_card, row, col)
            col += 1
            if col >= cols:
                col = 0
                row += 1
                
        add_card = AddCategoryCardWidget()
        add_card.clicked.connect(self.show_add_category_dialog)
        self.grid_layout.addWidget(add_card, row, col)
        
    def open_category_folder(self, category_id):
        # 1. Check if the folder for THIS category is already open and visible. If so, close it (toggle behavior).
        if category_id in self.open_folders and self.open_folders[category_id].isVisible():
            self.open_folders[category_id].close()
            return
            
        existing_geometry = None
        # 2. Close all currently open category folders first, but remember the geometry of the active one.
        for open_cat_id, folder in list(self.open_folders.items()):
            if folder.isVisible():
                existing_geometry = folder.geometry()
            folder.close()
            
        # 3. Create the new folder window.
        folder_win = CategoryFolderWidget(category_id, self.manager, self)
        self.open_folders[category_id] = folder_win
        folder_win.set_pinned_state(self.is_pinned)
        
        # Register in self.manager.active_widgets so it receives global lock/pin events
        self.manager.active_widgets[f"folder_{category_id}"] = folder_win
        
        if existing_geometry:
            # Switch and stay in the exact same place!
            folder_win.setGeometry(existing_geometry)
        else:
            # Open right next to the launcher (to the right, or left if it overflows screen width)
            launcher_geom = self.geometry()
            new_x = launcher_geom.x() + launcher_geom.width() + 10
            new_y = launcher_geom.y()
            
            # Prevent opening off-screen
            screen = self.screen().geometry()
            if new_x + folder_win.width() > screen.right():
                new_x = launcher_geom.x() - folder_win.width() - 10
                
            folder_win.move(new_x, new_y)
            
        folder_win.show()
            
    def show_add_category_dialog(self):
        dialog = AddCategoryDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.categories.append(dialog.result_data)
            self.manager.save_config()
            self.update_categories_grid()
            
    def show_category_context_menu(self, global_pos):
        sender = self.sender()
        if not isinstance(sender, CategoryCardWidget):
            return
            
        index = sender.index
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1a1a24;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 6px;
                color: white;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: rgba(255, 255, 255, 0.1);
            }
        """)
        
        open_act = menu.addAction("Buka")
        edit_act = menu.addAction("Edit")
        delete_act = menu.addAction("Hapus")
        
        action = menu.exec(global_pos)
        if action == open_act:
            self.open_category_folder(self.categories[index]['id'])
        elif action == edit_act:
            dialog = AddCategoryDialog(category_data=self.categories[index], parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                old_id = self.categories[index]['id']
                self.categories[index] = dialog.result_data
                self.manager.save_config()
                self.update_categories_grid()
                
                # Update title of the open folder window, if any
                if old_id in self.open_folders:
                    self.open_folders[old_id].category_data = dialog.result_data
                    self.open_folders[old_id].update_category_title(dialog.result_data['name'])
                    
        elif action == delete_act:
            cat_id = self.categories[index]['id']
            # Close the folder window if open
            if cat_id in self.open_folders:
                self.open_folders[cat_id].close()
                
            self.categories.pop(index)
            self.manager.save_config()
            self.update_categories_grid()
            
    def launch_app(self, path):
        if not path:
            return
        try:
            if path.startswith("http://") or path.startswith("https://"):
                os.startfile(path)
            else:
                expanded_path = os.path.expandvars(path)
                if os.path.exists(expanded_path):
                    os.startfile(expanded_path)
                else:
                    subprocess.Popen(path, shell=True)
        except Exception as e:
            print(f"Failed to launch: {e}")
