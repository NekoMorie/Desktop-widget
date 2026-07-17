import os
import math
import random
from datetime import datetime
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer, QObject
from PyQt6.QtGui import QPainter, QColor, QLinearGradient
from .base import ResizableFramelessWindow

# Try importing pycaw and comtypes with absolute fallback safety
HAS_PYCAW = False
try:
    from comtypes import CLSCTX_ALL, CoInitialize, CoUninitialize
    from ctypes import cast, POINTER
    from pycaw.pycaw import AudioUtilities, IAudioMeterInformation
    HAS_PYCAW = True
except Exception as e:
    print(f"pycaw/comtypes import failed: {e}")

# Real-time System Output Peak Volume Listener
class SystemAudioPeakListener(QObject):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback
        self.meter = None
        self.zero_count = 0
        self.reinit_counter = 79 # Start near limit to try initialization immediately
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.poll_peak)
        
        if HAS_PYCAW:
            self.init_meter()
            self.timer.start(25) # Poll every 25ms (~40 FPS)
        else:
            self.timer.start(50) # Simulation tick rate
            
    def init_meter(self):
        if not HAS_PYCAW:
            return
        try:
            CoInitialize()
            device = AudioUtilities.GetSpeakers()
            if device:
                raw_device = device._dev
                interface = raw_device.Activate(IAudioMeterInformation._iid_, CLSCTX_ALL, None)
                self.meter = cast(interface, POINTER(IAudioMeterInformation))
            else:
                self.meter = None
                try:
                    CoUninitialize()
                except Exception:
                    pass
        except Exception as e:
            print(f"Error in init_meter: {e}")
            self.meter = None
            try:
                CoUninitialize()
            except Exception:
                pass
                
    def clean_meter(self):
        if self.meter:
            self.meter = None
            try:
                CoUninitialize()
            except Exception:
                pass

    def poll_peak(self):
        if not HAS_PYCAW or not self.meter:
            self.reinit_counter += 1
            if self.reinit_counter >= 80: # Try every 2 seconds (80 * 25ms)
                self.reinit_counter = 0
                self.init_meter()
            self.callback(0.0)
            return
            
        try:
            CoInitialize()
            try:
                peak = self.meter.GetPeakValue()
                self.callback(peak)
                
                # Check for stale device (if peak is exactly 0.0 for 3 seconds / 120 ticks)
                if peak == 0.0:
                    self.zero_count += 1
                    if self.zero_count >= 120:
                        self.zero_count = 0
                        self.clean_meter()
                        self.reinit_counter = 79 # Trigger instant re-init on next tick
                else:
                    self.zero_count = 0
            finally:
                try:
                    CoUninitialize()
                except Exception:
                    pass
        except Exception as e:
            print(f"Exception in poll_peak: {e}")
            self.clean_meter()
            self.callback(0.0)
            
    def stop(self):
        self.timer.stop()
        self.clean_meter()


# Centered, Symmetrical White Wave Visualizer with Glow and Ambient Waves
class MusicWaveVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.bar_count = 38
        self.heights = [4.0] * self.bar_count
        self.targets = [4.0] * self.bar_count
        
        self.current_amp = 0.0
        self.smooth_amp = 0.0
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_wave)
        self.timer.start(30) # ~33 FPS
        
        self.listener = SystemAudioPeakListener(self.on_amplitude_received)
        
    def on_amplitude_received(self, amp):
        # High sensitivity scaling
        scaled_amp = amp * 4.2
        self.current_amp = min(1.0, scaled_amp)
        
    def update_wave(self):
        t = datetime.now().timestamp()
        
        # Smoothly interpolate amplitude
        self.smooth_amp += (self.current_amp - self.smooth_amp) * 0.22
        
        center = self.bar_count / 2.0
        
        for i in range(self.bar_count):
            dist = abs(i - center)
            # Gaussian bell curve to taper outer edges
            bell = math.exp(-(dist**2) / (2 * (self.bar_count / 5.2)**2))
            h_max = self.height() - 10
            
            if self.smooth_amp > 0.015:
                # Active audio: bounce to speaker peaks
                wave_val = math.sin(t * 15 + i * 0.4) * 0.45 + 0.55
                wave_val += math.cos(t * 8 - i * 0.25) * 0.25 + 0.25
                wave_val /= 1.5
                
                target = 4.0 + ((h_max - 4.0) * self.smooth_amp * wave_val * bell)
                self.targets[i] = min(h_max, target)
            else:
                # Idle state: a beautiful slow traveling ambient wave
                idle_wave = math.sin(t * 2.5 + i * 0.25) * 0.5 + 0.5
                target = 4.0 + (12.0 * idle_wave * bell)
                self.targets[i] = target
                
            self.heights[i] += (self.targets[i] - self.heights[i]) * 0.25
            
        self.current_amp *= 0.88
        self.update()
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        spacing = 3
        bar_w = max(2, (w - (self.bar_count - 1) * spacing) // self.bar_count)
        
        total_w = self.bar_count * bar_w + (self.bar_count - 1) * spacing
        start_x = (w - total_w) // 2
        
        for i in range(self.bar_count):
            bar_h = self.heights[i]
            x = start_x + i * (bar_w + spacing)
            y = (h - bar_h) / 2
            
            # 1. Draw glowing backing aura (wider and lower opacity)
            glow_color = QColor(255, 255, 255, 25)
            painter.setBrush(glow_color)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(x - 2, int(y - 2), bar_w + 4, int(bar_h + 4), (bar_w + 4) / 2.0, (bar_w + 4) / 2.0)
            
            # 2. Draw sharp foreground bar with vertical gradient (bright center, faded ends)
            gradient = QLinearGradient(0, y, 0, y + bar_h)
            gradient.setColorAt(0.0, QColor(255, 255, 255, 110)) # Top tip
            gradient.setColorAt(0.5, QColor(255, 255, 255, 255)) # Center line (brightest)
            gradient.setColorAt(1.0, QColor(255, 255, 255, 110)) # Bottom tip
            
            painter.setBrush(gradient)
            painter.drawRoundedRect(x, int(y), bar_w, int(bar_h), bar_w / 2.0, bar_w / 2.0)
            
    def close(self):
        self.listener.stop()
        self.timer.stop()


# Frameless, transparent floating wrapper for Wave Musik
class MusicWidget(ResizableFramelessWindow):
    def __init__(self, widget_id, manager):
        super().__init__(widget_id, manager, "Wave Musik")
        
        content = QWidget()
        content.setStyleSheet("background-color: rgba(255, 255, 255, 0.01); border: none;")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(0)
        
        self.visualizer = MusicWaveVisualizer(self)
        layout.addWidget(self.visualizer)
        
        self.setup_base_ui(content)
        
    def default_width(self): return 240
    def default_height(self): return 130
    
    def closeEvent(self, event):
        self.visualizer.close()
        super().closeEvent(event)
