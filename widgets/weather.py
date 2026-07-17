import requests
import math
from datetime import datetime
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QInputDialog, QLineEdit, QFrame
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QPainter, QColor, QRadialGradient, QLinearGradient, QPen
from .base import ResizableFramelessWindow

class WeatherWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, city):
        super().__init__()
        self.city = city

    def run(self):
        try:
            url = f"http://wttr.in/{self.city}?format=j1&lang=id"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                current = data['current_condition'][0]
                temp = current['temp_C']
                desc = current['lang_id'][0]['value'] if 'lang_id' in current else current['weatherDesc'][0]['value']
                code = current['weatherCode']
                emoji = self.get_weather_emoji(code)
                feels_like = current.get('FeelsLikeC', temp)
                humidity = current.get('humidity', '--')
                
                self.finished.emit({
                    'success': True,
                    'temp': f"{temp}°C",
                    'desc': desc.title(),
                    'emoji': emoji,
                    'city': self.city,
                    'feels_like': f"{feels_like}°C",
                    'humidity': f"{humidity}%"
                })
                return
        except Exception as e:
            print(f"Error fetching weather: {e}")
        
        self.finished.emit({'success': False})

    def get_weather_emoji(self, code):
        try:
            code = int(code)
        except:
            return "☁️"
        if code == 113: return "☀️"
        elif code == 116: return "⛅"
        elif code in (119, 122): return "☁️"
        elif code in (263, 266, 293, 296, 299, 302, 305, 308, 353, 356, 359): return "🌧️"
        elif code in (386, 389, 392, 395): return "⛈️"
        elif code in (227, 230, 323, 326, 329, 332, 335, 338, 368, 371): return "❄️"
        else: return "☁️"


# Custom Weather Icon with continuous animated movement
class WeatherIconWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(60, 60)
        self.emoji = "☁️"
        self.glow_color = QColor(255, 255, 255, 15)
        
        # Run continuous animation at ~33 FPS
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self.update)
        self.anim_timer.start(30)
        
    def set_weather(self, emoji, glow_color):
        self.emoji = emoji
        self.glow_color = glow_color
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        t = datetime.now().timestamp()
        
        # 1. Gentle pulsing glow sphere background
        pulse = 1.0 + math.sin(t * 3.0) * 0.08
        glow_size = 30 * pulse
        grad = QRadialGradient(30, 30, glow_size)
        grad.setColorAt(0.0, self.glow_color)
        grad.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.setBrush(grad)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(0, 0, 60, 60)
        
        # 2. Render emoji (animated using safe rect offset and font-size pulsing to support color emoji rendering under Windows)
        painter.setPen(Qt.PenStyle.SolidLine)
        
        # Pulse font size gently
        font = painter.font()
        font.setPointSize(28 + int(math.sin(t * 2.0) * 2.0))
        font.setFamily("Segoe UI Emoji")
        painter.setFont(font)
        
        # Float up/down offset
        y_offset = int(math.sin(t * 2.5) * 4.0)
        draw_rect = self.rect().translated(0, y_offset)
        
        painter.drawText(draw_rect, Qt.AlignmentFlag.AlignCenter, self.emoji)


# Custom Label with Linear Color Gradients for Temperature
class GradientLabel(QLabel):
    def __init__(self, text="", start_color="#ffffff", end_color="#cbd5e1", parent=None):
        super().__init__(text, parent)
        self.start_color = QColor(start_color)
        self.end_color = QColor(end_color)
        
    def set_colors(self, start, end):
        self.start_color = QColor(start)
        self.end_color = QColor(end)
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        grad = QLinearGradient(0, 0, 0, self.height())
        grad.setColorAt(0.0, self.start_color)
        grad.setColorAt(1.0, self.end_color)
        
        pen = QPen(grad, 1)
        painter.setPen(pen)
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())


class WeatherWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Informasi Cuaca")
        self.weather_city = manager.weather_city
        
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Row 1: Centered group containing Weather Icon + Temperature Details
        top_layout = QHBoxLayout()
        top_layout.setSpacing(12)
        top_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        top_layout.addStretch()
        
        self.weather_emoji_widget = WeatherIconWidget(self)
        top_layout.addWidget(self.weather_emoji_widget)
        
        details_layout = QVBoxLayout()
        details_layout.setSpacing(2)
        details_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        self.weather_temp_lbl = GradientLabel("--°C", "#ffffff", "#cbd5e1")
        self.weather_temp_lbl.setStyleSheet("font-size: 26px; font-weight: bold;")
        self.weather_temp_lbl.setFixedHeight(32)
        details_layout.addWidget(self.weather_temp_lbl)
        
        self.weather_desc_lbl = QLabel("Memuat...")
        self.weather_desc_lbl.setStyleSheet("font-size: 11px; color: rgba(255, 255, 255, 0.70); font-weight: 500;")
        details_layout.addWidget(self.weather_desc_lbl)
        
        top_layout.addLayout(details_layout)
        top_layout.addStretch()
        layout.addLayout(top_layout)
        
        # Divider Line
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background-color: rgba(255, 255, 255, 0.06); max-height: 1px; border: none;")
        layout.addWidget(sep)
        
        # Row 2: Secondary Meteorological Badges (Centered)
        badges_layout = QHBoxLayout()
        badges_layout.setSpacing(12)
        badges_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.feels_badge = self.create_info_badge("🌡️ Terasa", "--")
        self.humidity_badge = self.create_info_badge("💧 Kelembapan", "--")
        
        # Standardized badge sizing
        self.feels_badge.setFixedSize(98, 48)
        self.humidity_badge.setFixedSize(98, 48)
        
        badges_layout.addStretch()
        badges_layout.addWidget(self.feels_badge)
        badges_layout.addWidget(self.humidity_badge)
        badges_layout.addStretch()
        layout.addLayout(badges_layout)
        
        self.setup_base_ui(content)
        self.update_weather()
        
    def default_width(self): return 250
    def default_height(self): return 150
    
    def create_info_badge(self, title, val):
        badge = QFrame()
        badge.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.06);
                border-radius: 8px;
            }
        """)
        badge_layout = QVBoxLayout(badge)
        badge_layout.setContentsMargins(6, 6, 6, 6)
        badge_layout.setSpacing(2)
        
        t_lbl = QLabel(title)
        t_lbl.setStyleSheet("font-size: 9px; color: rgba(255, 255, 255, 0.50); background: transparent; border: none;")
        t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        v_lbl = QLabel(val)
        v_lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #ffffff; background: transparent; border: none;")
        v_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        badge_layout.addWidget(t_lbl)
        badge_layout.addWidget(v_lbl)
        
        badge.val_lbl = v_lbl
        return badge

    def update_weather(self):
        if hasattr(self, 'weather_thread') and self.weather_thread.isRunning():
            return
        self.weather_thread = WeatherWorker(self.weather_city)
        self.weather_thread.finished.connect(self.on_weather_finished)
        self.weather_thread.start()
        
    def on_weather_finished(self, result):
        if result.get('success'):
            self.weather_temp_lbl.setText(result['temp'])
            self.weather_desc_lbl.setText(f"📍 {result['city'].title()} • {result['desc']}")
            
            emoji = result['emoji']
            self.weather_emoji_widget.set_weather(emoji, self.get_glow_color(emoji))
            
            # Apply color-coordinated gradients to the temp text
            start, end = self.get_text_gradient(emoji)
            self.weather_temp_lbl.set_colors(start, end)
            
            # Update Badges
            self.feels_badge.val_lbl.setText(result['feels_like'])
            self.humidity_badge.val_lbl.setText(result['humidity'])
        else:
            self.weather_temp_lbl.setText("--°C")
            self.weather_desc_lbl.setText("Gagal memuat cuaca")
            self.weather_emoji_widget.set_weather("☁️", QColor(255, 255, 255, 10))
            self.weather_temp_lbl.set_colors("#ffffff", "#94a3b8")
            
            self.feels_badge.val_lbl.setText("--")
            self.humidity_badge.val_lbl.setText("--")
            
    def get_glow_color(self, emoji):
        if emoji == "☀️":
            return QColor(245, 158, 11, 35) # Warm Gold Amber Glow
        elif emoji in ("🌧️", "⛈️"):
            return QColor(6, 182, 212, 35) # Stormy Cyan Glow
        elif emoji == "❄️":
            return QColor(125, 211, 252, 35) # Icy Blue Glow
        return QColor(255, 255, 255, 20) # Slate Silver Glow
        
    def get_text_gradient(self, emoji):
        if emoji == "☀️":
            return "#f59e0b", "#d97706"
        elif emoji in ("🌧️", "⛈️"):
            return "#06b6d4", "#2563eb"
        elif emoji == "❄️":
            return "#bae6fd", "#38bdf8"
        return "#ffffff", "#cbd5e1"
            
    def mouseDoubleClickEvent(self, event):
        if self.is_pinned:
            return
        pos = event.position().toPoint()
        if self.wrapper_frame.geometry().contains(pos):
            city, ok = QInputDialog.getText(
                self, "Ganti Kota", "Masukkan nama kota untuk cuaca:", QLineEdit.EchoMode.Normal, self.weather_city
            )
            if ok and city.strip():
                self.weather_city = city.strip()
                self.weather_desc_lbl.setText("📍 Memperbarui...")
                self.manager.weather_city = self.weather_city
                self.manager.save_config()
                self.update_weather()
