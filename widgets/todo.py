from PyQt6.QtWidgets import (QWidget, QFrame, QVBoxLayout, QHBoxLayout, QLabel, 
                             QScrollArea, QLineEdit, QPushButton, QCheckBox, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from .base import ResizableFramelessWindow

class EditableLabel(QLabel):
    doubleClicked = pyqtSignal()
    
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.setWordWrap(True)
        self.setTextFormat(Qt.TextFormat.PlainText)
        
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.doubleClicked.emit()
            event.accept()
        else:
            super().mouseDoubleClickEvent(event)

class EditLineEdit(QLineEdit):
    escapePressed = pyqtSignal()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.escapePressed.emit()
            event.accept()
        else:
            super().keyPressEvent(event)

class TaskRow(QFrame):
    def __init__(self, idx, task, todo_widget):
        super().__init__()
        self.idx = idx
        self.task = task
        self.todo_widget = todo_widget
        
        self.setObjectName("TaskRow")
        self.setStyleSheet("""
            #TaskRow {
                background-color: transparent;
                border-radius: 6px;
            }
            #TaskRow:hover {
                background-color: rgba(255, 255, 255, 0.05);
            }
            #EditBtn, #DelBtn {
                background: transparent;
                border: none;
                font-size: 10px;
                color: transparent;
                padding: 2px;
            }
            #TaskRow:hover #EditBtn {
                color: rgba(255, 255, 255, 0.45);
            }
            #TaskRow:hover #DelBtn {
                color: rgba(255, 255, 255, 0.45);
            }
            #TaskRow:hover #EditBtn:hover {
                color: #38bdf8;
            }
            #TaskRow:hover #DelBtn:hover {
                color: #f43f5e;
            }
        """)
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(6, 4, 6, 4)
        self.layout.setSpacing(8)
        
        # Checkbox (no text)
        self.chk = QCheckBox()
        self.chk.setChecked(task['done'])
        self.chk.stateChanged.connect(self.toggle_state)
        self.chk.setFixedWidth(16)
        self.layout.addWidget(self.chk)
        
        # Editable Label
        self.lbl = EditableLabel(task['text'])
        self.lbl.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.lbl.doubleClicked.connect(self.start_edit)
        self.update_label_style()
        self.layout.addWidget(self.lbl)
        
        # Line edit for editing (hidden by default)
        self.edit = EditLineEdit(task['text'])
        self.edit.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid #0078d7;
                border-radius: 4px;
                color: white;
                padding: 2px 4px;
                font-size: 11px;
            }
        """)
        self.edit.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.edit.editingFinished.connect(self.finish_edit)
        self.edit.escapePressed.connect(self.cancel_edit)
        self.edit.hide()
        self.layout.addWidget(self.edit)
        
        # Action Buttons
        self.edit_btn = QPushButton("✏️")
        self.edit_btn.setObjectName("EditBtn")
        self.edit_btn.setToolTip("Edit Tugas (Klik Dua Kali pada Teks)")
        self.edit_btn.setFixedWidth(18)
        self.edit_btn.clicked.connect(self.start_edit)
        self.layout.addWidget(self.edit_btn)
        
        self.del_btn = QPushButton("✕")
        self.del_btn.setObjectName("DelBtn")
        self.del_btn.setToolTip("Hapus Tugas")
        self.del_btn.setFixedWidth(18)
        self.del_btn.clicked.connect(self.delete_task)
        self.layout.addWidget(self.del_btn)
        
    def update_label_style(self):
        if self.task['done']:
            self.lbl.setStyleSheet("text-decoration: line-through; color: rgba(255, 255, 255, 0.4); font-size: 11px;")
        else:
            self.lbl.setStyleSheet("text-decoration: none; color: rgba(255, 255, 255, 0.85); font-size: 11px;")
            
    def toggle_state(self, state):
        done = (state == 2)
        self.task['done'] = done
        self.update_label_style()
        self.todo_widget.manager.save_config()
        
    def start_edit(self):
        self.lbl.hide()
        self.edit_btn.hide()
        self.del_btn.hide()
        self.edit.setText(self.task['text'])
        self.edit.show()
        self.edit.setFocus()
        self.edit.selectAll()
        
    def finish_edit(self):
        if not self.edit.isVisible():
            return
        new_text = self.edit.text().strip()
        if new_text:
            self.task['text'] = new_text
            self.lbl.setText(new_text)
            self.todo_widget.manager.save_config()
        self.edit.hide()
        self.lbl.show()
        self.edit_btn.show()
        self.del_btn.show()
        self.update_label_style()
        
    def cancel_edit(self):
        self.edit.hide()
        self.lbl.show()
        self.edit_btn.show()
        self.del_btn.show()
        
    def delete_task(self):
        self.todo_widget.delete_task(self.idx)


class TodoWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Daftar Tugas")
        
        self.setMinimumSize(150, 150)
        
        content = QWidget()
        content.setStyleSheet("""
            QScrollBar:vertical {
                border: none;
                background: rgba(255, 255, 255, 0.02);
                width: 6px;
                margin: 0px 0px 0px 0px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.15);
                min-height: 20px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical:hover {
                background: rgba(255, 255, 255, 0.3);
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QCheckBox {
                color: rgba(255, 255, 255, 0.85);
                font-size: 11px;
            }
            QCheckBox::indicator {
                width: 12px;
                height: 12px;
                border: 1px solid rgba(255, 255, 255, 0.3);
                border-radius: 3px;
                background: transparent;
            }
            QCheckBox::indicator:checked {
                background-color: #0078d7;
                border-color: #0078d7;
            }
        """)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        scroll_content = QWidget()
        self.list_layout = QVBoxLayout(scroll_content)
        self.list_layout.setContentsMargins(0, 0, 0, 0)
        self.list_layout.setSpacing(4)
        self.list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        input_layout = QHBoxLayout()
        input_layout.setSpacing(4)
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Tambah tugas...")
        self.task_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 4px;
                color: white;
                padding: 4px;
                font-size: 11px;
            }
            QLineEdit:hover {
                background-color: rgba(255, 255, 255, 0.08);
                border: 1px solid rgba(255, 255, 255, 0.2);
            }
            QLineEdit:focus {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid #0078d7;
            }
        """)
        self.task_input.returnPressed.connect(self.add_task)
        input_layout.addWidget(self.task_input)
        
        add_btn = QPushButton("➕")
        add_btn.setFixedWidth(24)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d7;
                border: none;
                border-radius: 4px;
                color: white;
                font-size: 11px;
                padding: 4px;
            }
            QPushButton:hover {
                background-color: #0086f0;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
        """)
        add_btn.clicked.connect(self.add_task)
        input_layout.addWidget(add_btn)
        
        layout.addLayout(input_layout)
        
        self.setup_base_ui(content)
        self.render_checklist()
        
    def default_width(self): return 180
    def default_height(self): return 200
    
    def render_checklist(self):
        while self.list_layout.count():
            item = self.list_layout.takeAt(0)
            widget = item.widget()
            if widget: widget.deleteLater()
            
        for idx, task in enumerate(self.manager.tasks_list):
            row = TaskRow(idx, task, self)
            self.list_layout.addWidget(row)
            
    def add_task(self):
        text = self.task_input.text().strip()
        if text:
            self.manager.tasks_list.append({"text": text, "done": False})
            self.task_input.clear()
            self.manager.save_config()
            self.render_checklist()
            
    def delete_task(self, index):
        self.manager.tasks_list.pop(index)
        self.manager.save_config()
        self.render_checklist()
