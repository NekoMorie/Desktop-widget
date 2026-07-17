from datetime import datetime
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
from .base import ResizableFramelessWindow

class ClockWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Jam & Tanggal")
        
        content = QWidget()
        content.setObjectName("ClockContent")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.day_lbl = QLabel("")
        self.day_lbl.setStyleSheet("""
            font-size: 42px; 
            font-weight: 850; 
            color: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:1 #94a3b8);
            font-family: 'Segoe UI', -apple-system, sans-serif;
        """)
        self.day_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.day_lbl)
        
        self.date_lbl = QLabel("")
        self.date_lbl.setStyleSheet("""
            font-size: 16px; 
            font-weight: 600; 
            color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #38bdf8, stop:1 #818cf8);
            font-family: 'Segoe UI', -apple-system, sans-serif;
            margin-top: 2px;
        """)
        self.date_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.date_lbl)
        
        self.time_lbl = QLabel("")
        self.time_lbl.setStyleSheet("""
            font-size: 24px; 
            font-weight: 300; 
            color: rgba(255, 255, 255, 0.9);
            font-family: 'Segoe UI', -apple-system, sans-serif;
            margin-top: 4px;
        """)
        self.time_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_lbl)
        
        for lbl in (self.day_lbl, self.date_lbl, self.time_lbl):
            shadow = QGraphicsDropShadowEffect(self)
            shadow.setBlurRadius(12)
            shadow.setColor(QColor(0, 0, 0, 220))
            shadow.setOffset(0, 2)
            lbl.setGraphicsEffect(shadow)
            
        self.setup_base_ui(content)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
        self.update_time()
        
    def default_width(self): return 420
    def default_height(self): return 180
    
    def set_pinned_state(self, pin):
        super().set_pinned_state(pin)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, pin)
        
    def update_time(self):
        now = datetime.now()
        
        days = ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT", "SABTU", "MINGGU"]
        months = ["JANUARI", "FEBRUARI", "MARET", "APRIL", "MEI", "JUNI", "JULI", "AGUSTUS", "SEPTEMBER", "OKTOBER", "NOVEMBER", "DESEMBER"]
        
        day_name = days[now.weekday()]
        spaced_day = "  ".join(list(day_name))
        
        self.day_lbl.setText(spaced_day)
        self.date_lbl.setText(f"{now.day} {months[now.month-1]} {now.year}")
        self.time_lbl.setText(now.strftime("- %I:%M:%S %p -"))
