import os
import psutil
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer
from .base import ResizableFramelessWindow

class SystemMonitorWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Monitor Sistem")
        
        content = QWidget()
        content.setStyleSheet("QLabel { color: #ffffff; font-size: 11px; }")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(6)
        
        # Title label removed for minimal look
        
        # Battery
        bat_lbl_layout = QHBoxLayout()
        self.bat_title = QLabel("🔋 BATERAI")
        bat_lbl_layout.addWidget(self.bat_title)
        self.bat_val = QLabel("100%")
        self.bat_val.setStyleSheet("font-weight: bold;")
        bat_lbl_layout.addWidget(self.bat_val, 0, Qt.AlignmentFlag.AlignRight)
        layout.addLayout(bat_lbl_layout)
        
        self.bat_bar = QProgressBar()
        self.bat_bar.setStyleSheet(self.bar_stylesheet("#0078d7"))
        self.bat_bar.setValue(100)
        self.bat_bar.setTextVisible(False)
        self.bat_bar.setFixedHeight(5)
        layout.addWidget(self.bat_bar)
        
        # CPU
        cpu_lbl_layout = QHBoxLayout()
        cpu_lbl_layout.addWidget(QLabel("🧠 CPU"))
        self.cpu_val = QLabel("0%")
        self.cpu_val.setStyleSheet("font-weight: bold;")
        cpu_lbl_layout.addWidget(self.cpu_val, 0, Qt.AlignmentFlag.AlignRight)
        layout.addLayout(cpu_lbl_layout)
        
        self.cpu_bar = QProgressBar()
        self.cpu_bar.setStyleSheet(self.bar_stylesheet("#0078d7"))
        self.cpu_bar.setValue(0)
        self.cpu_bar.setTextVisible(False)
        self.cpu_bar.setFixedHeight(5)
        layout.addWidget(self.cpu_bar)
        
        # RAM
        ram_lbl_layout = QHBoxLayout()
        ram_lbl_layout.addWidget(QLabel("🧠 MEMORY"))
        self.ram_val = QLabel("0%")
        self.ram_val.setStyleSheet("font-weight: bold;")
        ram_lbl_layout.addWidget(self.ram_val, 0, Qt.AlignmentFlag.AlignRight)
        layout.addLayout(ram_lbl_layout)
        
        self.ram_bar = QProgressBar()
        self.ram_bar.setStyleSheet(self.bar_stylesheet("#0078d7"))
        self.ram_bar.setValue(0)
        self.ram_bar.setTextVisible(False)
        self.ram_bar.setFixedHeight(5)
        layout.addWidget(self.ram_bar)
        
        # Dynamically detect disk drives
        self.drives = []
        for p in psutil.disk_partitions(all=False):
            if 'fixed' in p.opts or (os.name == 'nt' and 'cdrom' not in p.opts and p.fstype) or (os.name != 'nt' and p.mountpoint == '/'):
                try:
                    psutil.disk_usage(p.mountpoint)
                    self.drives.append(p.mountpoint)
                except Exception:
                    pass
        if not self.drives:
            self.drives = ["C:\\"]

        # Build UI for all detected disk drives
        self.disk_widgets = {}
        for drive in self.drives:
            drive_letter = drive.split(':')[0] if ':' in drive else drive
            
            disk_lbl_layout = QHBoxLayout()
            disk_lbl_layout.addWidget(QLabel(f"💽 DISK ({drive_letter})"))
            
            val_lbl = QLabel("0%")
            val_lbl.setStyleSheet("font-weight: bold;")
            disk_lbl_layout.addWidget(val_lbl, 0, Qt.AlignmentFlag.AlignRight)
            layout.addLayout(disk_lbl_layout)
            
            bar = QProgressBar()
            bar.setStyleSheet(self.bar_stylesheet("#0078d7"))
            bar.setValue(0)
            bar.setTextVisible(False)
            bar.setFixedHeight(5)
            layout.addWidget(bar)
            
            text_lbl = QLabel(f"{drive} 0 GB free of 0 GB")
            text_lbl.setStyleSheet("color: rgba(255, 255, 255, 0.6); font-size: 10px; margin-bottom: 2px;")
            layout.addWidget(text_lbl)
            
            self.disk_widgets[drive] = {
                'val': val_lbl,
                'bar': bar,
                'text': text_lbl
            }
        
        # Network
        net_title = QLabel("🌐 JARINGAN")
        net_title.setStyleSheet("font-weight: bold; margin-top: 4px; color: rgba(255,255,255,0.7);")
        layout.addWidget(net_title)
        
        net_speeds_layout = QHBoxLayout()
        self.net_sent_lbl = QLabel("S: 0.0 KB/s")
        net_speeds_layout.addWidget(self.net_sent_lbl)
        self.net_recv_lbl = QLabel("R: 0.0 KB/s")
        self.net_recv_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        net_speeds_layout.addWidget(self.net_recv_lbl)
        layout.addLayout(net_speeds_layout)
        
        self.setup_base_ui(content)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_stats)
        self.timer.start(2000)
        
        self.last_bytes_sent = psutil.net_io_counters().bytes_sent
        self.last_bytes_recv = psutil.net_io_counters().bytes_recv
        self.update_stats()
        
    def default_width(self): return 220
    def default_height(self): 
        drives_count = getattr(self, 'drives', ["C:\\"])
        return 220 + len(drives_count) * 40
    
    def bar_stylesheet(self, color):
        return f"""
            QProgressBar {{
                background-color: rgba(255, 255, 255, 0.06);
                border: none;
                border-radius: 2px;
            }}
            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 2px;
            }}
        """
        
    def update_stats(self):
        try:
            # CPU
            cpu = psutil.cpu_percent()
            self.cpu_val.setText(f"{int(cpu)}%")
            self.cpu_bar.setValue(int(cpu))
            
            # RAM
            ram = psutil.virtual_memory()
            self.ram_val.setText(f"{ram.used/(1024**3):.1f}/{ram.total/(1024**3):.1f} GB ({int(ram.percent)}%)")
            self.ram_bar.setValue(int(ram.percent))
            
            # Disks
            for drive, widgets in self.disk_widgets.items():
                try:
                    disk = psutil.disk_usage(drive)
                    widgets['val'].setText(f"{int(disk.percent)}%")
                    widgets['bar'].setValue(int(disk.percent))
                    
                    free_gb = disk.free / (1024**3)
                    total_gb = disk.total / (1024**3)
                    widgets['text'].setText(f"{drive} {free_gb:.1f} GB free of {total_gb:.1f} GB")
                except Exception as e:
                    print(f"Error updating disk {drive}: {e}")
            
            # Battery
            battery = psutil.sensors_battery()
            if battery:
                percent = battery.percent
                charging = battery.power_plugged
                self.bat_val.setText(f"{int(percent)}%")
                self.bat_bar.setValue(int(percent))
                if charging:
                    self.bat_title.setText("🔋 BATERAI (CHARGING)")
                    self.bat_bar.setStyleSheet(self.bar_stylesheet("#4caf50"))
                else:
                    self.bat_title.setText("🔋 BATERAI")
                    self.bat_bar.setStyleSheet(self.bar_stylesheet("#0078d7" if percent >= 20 else "#f44336"))
            else:
                self.bat_title.setText("🔋 BATERAI (N/A)")
                self.bat_val.setText("100%")
                self.bat_bar.setValue(100)
                
            # Network speed
            net_io = psutil.net_io_counters()
            bytes_sent = net_io.bytes_sent
            bytes_recv = net_io.bytes_recv
            
            send_speed = (bytes_sent - self.last_bytes_sent) / 2.0
            recv_speed = (bytes_recv - self.last_bytes_recv) / 2.0
            
            self.net_sent_lbl.setText(f"📤 S: {self.format_speed(send_speed)}")
            self.net_recv_lbl.setText(f"📥 R: {self.format_speed(recv_speed)}")
            
            self.last_bytes_sent = bytes_sent
            self.last_bytes_recv = bytes_recv
        except Exception as e:
            print(f"Error updating stats: {e}")
            
    def format_speed(self, bytes_sec):
        if bytes_sec < 1024:
            return f"{bytes_sec:.1f} B/s"
        elif bytes_sec < 1024 * 1024:
            return f"{bytes_sec / 1024:.1f} KB/s"
        else:
            return f"{bytes_sec / (1024 * 1024):.1f} MB/s"
