import os
import subprocess
import ctypes
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QDialog, QLineEdit, QFileDialog, 
                             QMenu, QScrollArea, QFrame, QGridLayout)
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QMouseEvent
from .base import ResizableFramelessWindow

# Dialog to Add/Edit Quick Access Links
class AddEditQuickAccessDialog(QDialog):
    def __init__(self, item_data=None, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.item_data = item_data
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
        
        title_text = "Edit Akses Cepat" if self.item_data else "Tambah Akses Cepat"
        title_label = QLabel(title_text)
        title_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #ffffff;")
        main_layout.addWidget(title_label)
        
        form_layout = QGridLayout()
        form_layout.setSpacing(8)
        
        form_layout.addWidget(QLabel("Nama Tampilan:"), 0, 0)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Contoh: Folder Projek, Website, dll")
        form_layout.addWidget(self.name_input, 0, 1, 1, 2)
        
        form_layout.addWidget(QLabel("Target (Path/URL/URI):"), 1, 0)
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Folder, file path, URL web, atau ms-settings:")
        form_layout.addWidget(self.path_input, 1, 1)
        self.browse_btn = QPushButton("Cari...")
        self.browse_btn.clicked.connect(self.browse_target)
        form_layout.addWidget(self.browse_btn, 1, 2)
        
        form_layout.addWidget(QLabel("Ikon (Emoji / Gambar):"), 2, 0)
        self.icon_input = QLineEdit()
        self.icon_input.setPlaceholderText("Emoji (misal 📂) atau path file gambar")
        form_layout.addWidget(self.icon_input, 2, 1, 2, 2)
        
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
        
        if self.item_data:
            self.name_input.setText(self.item_data.get('name', ''))
            self.path_input.setText(self.item_data.get('path', ''))
            self.icon_input.setText(self.item_data.get('icon', ''))
            
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.addWidget(central)
        
        self.setFixedSize(420, 210)
        
    def browse_target(self):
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
        folder_action = menu.addAction("Pilih Folder")
        file_action = menu.addAction("Pilih File")
        
        action = menu.exec(self.browse_btn.mapToGlobal(QPoint(0, self.browse_btn.height())))
        if action == folder_action:
            path = QFileDialog.getExistingDirectory(self, "Pilih Folder Target")
            if path:
                self.path_input.setText(path.replace("/", "\\"))
        elif action == file_action:
            path, _ = QFileDialog.getOpenFileName(self, "Pilih File Target", "", "All Files (*.*)")
            if path:
                self.path_input.setText(path.replace("/", "\\"))
                
    def save_data(self):
        name = self.name_input.text().strip()
        path = self.path_input.text().strip()
        icon = self.icon_input.text().strip()
        
        if not name:
            self.name_input.setStyleSheet("border: 1px solid red;")
            return
        if not path:
            self.path_input.setStyleSheet("border: 1px solid red;")
            return
            
        if not icon:
            icon = "📁"
            
        self.result_data = {
            'name': name,
            'path': path,
            'icon': icon
        }
        self.accept()


# Dynamic Quick Access Widget
class QuickAccessWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Akses Cepat")
        
        # Load and migrate config
        if 'quick_access' not in self.manager.config:
            self.manager.config['quick_access'] = [
                {"name": "File Saya", "path": "user_home", "icon": "📁"},
                {"name": "Downloads", "path": "user_downloads", "icon": "📥"},
                {"name": "Desktop", "path": "user_desktop", "icon": "🖥️"},
                {"name": "Settings", "path": "ms-settings:", "icon": "⚙️"}
            ]
            self.manager.save_config()
            
        self.items = self.manager.config['quick_access']
        
        content = QWidget()
        content.setStyleSheet("""
            QPushButton {
                background-color: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 6px;
                color: rgba(255, 255, 255, 0.85);
                text-align: left;
                padding: 6px 10px;
                font-size: 11px;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.15);
                color: #ffffff;
            }
            QPushButton#AddBtn {
                background-color: rgba(255, 255, 255, 0.01);
                border: 1px dashed rgba(255, 255, 255, 0.15);
                color: rgba(255, 255, 255, 0.5);
                text-align: center;
            }
            QPushButton#AddBtn:hover {
                background-color: rgba(255, 255, 255, 0.06);
                border: 1px dashed rgba(255, 255, 255, 0.3);
                color: #ffffff;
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
        
        self.scroll_widget = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(6)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.scroll_area.setWidget(self.scroll_widget)
        layout.addWidget(self.scroll_area)
        
        self.setup_base_ui(content)
        self.update_list()
        
    def default_width(self): return 180
    def default_height(self): return 220
    
    def update_list(self):
        # Clean current layout
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
                
        # Load items from config
        self.items = self.manager.config.get('quick_access', [])
        
        for idx, item in enumerate(self.items):
            name = item.get('name', 'Link')
            icon = item.get('icon', '📁')
            
            icon_text = icon if len(icon) <= 4 else "📁"
            btn = QPushButton(f"{icon_text} {name}")
            
            btn.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
            btn.customContextMenuRequested.connect(lambda pos, b=btn, index=idx: self.show_context_menu(pos, b, index))
            btn.clicked.connect(lambda checked, path=item.get('path', ''): self.open_path(path))
            
            self.scroll_layout.addWidget(btn)
            
        # Add "Tambah Baru" button at the bottom
        add_btn = QPushButton("➕ Tambah Baru")
        add_btn.setObjectName("AddBtn")
        add_btn.clicked.connect(self.show_add_dialog)
        self.scroll_layout.addWidget(add_btn)
        
    def open_path(self, path):
        try:
            expanded_path = path
            if path == "user_home":
                expanded_path = os.path.expanduser('~')
            elif path == "user_downloads":
                expanded_path = os.path.expanduser('~/Downloads')
            elif path == "user_desktop":
                expanded_path = os.path.expanduser('~/Desktop')
                
            if expanded_path.startswith("http://") or expanded_path.startswith("https://") or expanded_path.startswith("ms-settings:"):
                os.startfile(expanded_path)
            else:
                if os.path.exists(expanded_path):
                    os.startfile(expanded_path)
                else:
                    # Try to run it as a shell command/URL
                    os.startfile(expanded_path)
        except Exception as e:
            print(f"Error opening quick access path {path}: {e}")
            
    def show_context_menu(self, pos, btn, index):
        global_pos = btn.mapToGlobal(pos)
        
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
        
        edit_act = menu.addAction("📝 Edit")
        delete_act = menu.addAction("❌ Hapus")
        
        move_up_act = None
        move_down_act = None
        if index > 0:
            move_up_act = menu.addAction("🔼 Pindahkan ke Atas")
        if index < len(self.items) - 1:
            move_down_act = menu.addAction("🔽 Pindahkan ke Bawah")
            
        action = menu.exec(global_pos)
        
        if action == edit_act:
            self.show_edit_dialog(index)
        elif action == delete_act:
            self.delete_item(index)
        elif action == move_up_act and move_up_act:
            self.move_item(index, index - 1)
        elif action == move_down_act and move_down_act:
            self.move_item(index, index + 1)
            
    def show_add_dialog(self):
        dialog = AddEditQuickAccessDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.items.append(dialog.result_data)
            self.manager.save_config()
            self.update_list()
            
    def show_edit_dialog(self, index):
        item = self.items[index]
        dialog = AddEditQuickAccessDialog(item_data=item, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.items[index] = dialog.result_data
            self.manager.save_config()
            self.update_list()
            
    def delete_item(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)
            self.manager.save_config()
            self.update_list()
            
    def move_item(self, from_idx, to_idx):
        if 0 <= from_idx < len(self.items) and 0 <= to_idx < len(self.items):
            self.items[from_idx], self.items[to_idx] = self.items[to_idx], self.items[from_idx]
            self.manager.save_config()
            self.update_list()
