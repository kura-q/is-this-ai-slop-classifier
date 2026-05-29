import sys
import random
from pathlib import Path

import torch
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QStackedWidget, 
    QPushButton, QFileDialog, QMessageBox
)
from PyQt5.QtCore import Qt

from config import MAX_FILE_MB, get_stylesheet
from model_inference import ModelManager, InferenceThread
from ui_program import Screen1Upload, Screen2Preview, Screen3Result


class MainWindow(QMainWindow):
    """Window utama aplikasi"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Is This AI Slop?!")
        self.setFixedSize(1100, 720)
        self.setStyleSheet(get_stylesheet())
        
        # State variables
        self.image_path = None
        self.model_manager = ModelManager()
        self.inference_thread = None
        
        # Setup UI
        self._setup_ui()
        
        # Load model
        self.model_manager.load_model()
    
    def _setup_ui(self):
        """Setup komponen UI utama"""
        # Stack widget untuk navigasi
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)
        
        # Inisialisasi screens
        self.screen1 = Screen1Upload()
        self.screen2 = Screen2Preview()
        self.screen3 = Screen3Result()
        
        # Add to stack
        self.stack.addWidget(self.screen1)  # index 0
        self.stack.addWidget(self.screen2)  # index 1
        self.stack.addWidget(self.screen3)  # index 2
        
        # Connect signals
        self.screen1.upload_requested.connect(self.handle_upload)
        self.screen2.test_requested.connect(self.handle_test)
        self.screen2.back_requested.connect(lambda: self.go_to(0))
        self.screen3.back_requested.connect(lambda: self.go_to(0))
    
    def go_to(self, index: int):
        """Navigasi ke screen tertentu"""
        self.stack.setCurrentIndex(index)
    
    def handle_upload(self):
        """Handle upload gambar dari user"""
        path, _ = QFileDialog.getOpenFileName(
            self, "Pilih Gambar", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.webp *.tiff *.tif *.gif)"
        )
        
        if not path:
            return
        
        # Cek ukuran file
        size_mb = Path(path).stat().st_size / (1024 * 1024)
        if size_mb > MAX_FILE_MB:
            QMessageBox.warning(
                self, "File Terlalu Besar",
                f"Ukuran file {size_mb:.1f} MB melebihi batas {MAX_FILE_MB} MB."
            )
            return
        
        self.image_path = path
        self.screen2.set_image(path)
        self.screen2.set_loading(False)
        self.go_to(1)
    
    def handle_test(self):
        """Handle test/inferensi gambar"""
        if not self.image_path:
            return
        
        # Jika model tidak tersedia, gunakan mode demo
        if not self.model_manager.is_available():
            self._show_demo_result()
            return
        
        # Tampilkan loading indicator
        self.screen2.set_loading(True)
        
        # Jalankan inferensi di thread terpisah
        self.inference_thread = InferenceThread(
            self.model_manager.model,
            self.image_path,
            self.model_manager.get_device()
        )
        self.inference_thread.result_ready.connect(self.on_result)
        self.inference_thread.error_signal.connect(self.on_error)
        self.inference_thread.start()
    
    def on_result(self, label: str, prob_ai: float, prob_real: float):
        """Callback ketika inferensi selesai"""
        self.screen2.set_loading(False)
        self.screen3.set_result(self.image_path, label, prob_ai, prob_real)
        self.go_to(2)
    
    def on_error(self, msg: str):
        """Callback ketika terjadi error inferensi"""
        self.screen2.set_loading(False)
        QMessageBox.critical(self, "Error saat inferensi", msg)
    
    def _show_demo_result(self):
        """Mode demo untuk testing tanpa model"""
        label = random.choice(["AiArtData", "RealArt"])
        
        if label == "AiArtData":
            prob_ai = random.uniform(0.6, 0.98)
            prob_real = 1 - prob_ai
        else:
            prob_real = random.uniform(0.6, 0.98)
            prob_ai = 1 - prob_real
        
        self.screen3.set_result(self.image_path, label, prob_ai, prob_real)
        self.go_to(2)


def main():
    """Entry point aplikasi"""
    app = QApplication(sys.argv)
    app.setApplicationName("Is This AI Slop?!")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()