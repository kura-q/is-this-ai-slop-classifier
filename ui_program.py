from pathlib import Path
from PyQt5.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QSizePolicy, QProgressBar
)
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt, pyqtSignal

from config import (
    LOGO_PATH, COLOR_PLACEHOLDER, COLOR_AI_RESULT, 
    COLOR_HUMAN_RESULT, COLOR_PRIMARY
)

class HeaderWidget(QFrame):
    """Widget header yang muncul di semua screen"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Header")
        self.setFixedHeight(100)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 0, 40, 0)
        layout.setAlignment(Qt.AlignVCenter)
        
        title = QLabel("Is This AI Slop?!")
        title.setObjectName("AppTitle")
        subtitle = QLabel("AI vs Human Art Classifier")
        subtitle.setObjectName("AppSubtitle")
        
        layout.addWidget(title)
        layout.addWidget(subtitle)


class Screen1Upload(QWidget):
    """Screen 1: Landing page untuk upload gambar"""
    
    upload_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        root.addWidget(HeaderWidget())
        
        # Konten tengah
        center = QVBoxLayout()
        center.setAlignment(Qt.AlignCenter)
        center.setSpacing(20)
        center.setContentsMargins(60, 40, 60, 40)
        
        # Logo gambar
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setFixedSize(400, 250)
        self._load_logo()
        center.addWidget(self.logo_label)
        
        # Teks deskripsi
        desc = QLabel(
            "Until this very day, human artists are still protesting\n"
            "against unethical uses of Generative AI in making arts.\n"
            "You can be part of it by always being cautious."
        )
        desc.setObjectName("DescText")
        desc.setAlignment(Qt.AlignCenter)
        desc.setWordWrap(True)
        center.addWidget(desc)
        
        # Tombol upload
        btn_upload = QPushButton("Upload an Image")
        btn_upload.setObjectName("BtnUpload")
        btn_upload.setCursor(Qt.PointingHandCursor)
        btn_upload.setFixedHeight(60)
        btn_upload.clicked.connect(self.upload_requested.emit)
        center.addWidget(btn_upload, alignment=Qt.AlignCenter)
        
        # Info support format
        supports = QLabel("Supports upload up to 10 MB  ·  PNG, JPG, JPEG, BMP, WEBP, TIFF")
        supports.setObjectName("SmallText")
        supports.setAlignment(Qt.AlignCenter)
        center.addWidget(supports)
        
        # Disclaimer
        disclaimer = QLabel(
            "The results aren't 100% accurate, please never use it\n"
            "to make accusations on someone else."
        )
        disclaimer.setObjectName("DisclaimerText")
        disclaimer.setAlignment(Qt.AlignCenter)
        center.addWidget(disclaimer)
        
        root.addLayout(center)
        root.addStretch()
    
    def _load_logo(self):
        """Memuat logo dari file dengan fallback ke emoji"""
        if LOGO_PATH.exists():
            logo_pixmap = QPixmap(str(LOGO_PATH))
            if not logo_pixmap.isNull():
                logo_pixmap = logo_pixmap.scaled(
                    400, 250,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                self.logo_label.setPixmap(logo_pixmap)
                return
        
        # Fallback jika logo tidak ditemukan
        self.logo_label.setText("🎨")
        self.logo_label.setStyleSheet("font-size: 96px;")
        print(f"[INFO] Logo tidak ditemukan di {LOGO_PATH}, menggunakan placeholder emoji")


class Screen2Preview(QWidget):
    """Screen 2: Preview gambar sebelum testing"""
    
    test_requested = pyqtSignal()
    back_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        root.addWidget(HeaderWidget())
        
        # Area konten
        content = QHBoxLayout()
        content.setContentsMargins(60, 40, 60, 40)
        content.setSpacing(60)
        
        # Kiri: preview gambar
        left = QVBoxLayout()
        left.setAlignment(Qt.AlignCenter)
        
        self.image_frame = QLabel()
        self.image_frame.setObjectName("ImageFrame")
        self.image_frame.setFixedSize(500, 500)
        self.image_frame.setAlignment(Qt.AlignCenter)
        self.image_frame.setText("—")
        self.image_frame.setStyleSheet(f"""
            QLabel {{
                background-color: {COLOR_PLACEHOLDER};
                border-radius: 12px;
                color: #999;
                font-size: 24px;
            }}
        """)
        left.addWidget(self.image_frame)
        content.addLayout(left)
        
        # Kanan: info & tombol
        right = QVBoxLayout()
        right.setAlignment(Qt.AlignCenter)
        right.setSpacing(20)
        
        self.filename_label = QLabel("Preview is ready")
        self.filename_label.setObjectName("StatusLabel")
        self.filename_label.setAlignment(Qt.AlignCenter)
        self.filename_label.setWordWrap(True)
        right.addWidget(self.filename_label)
        
        self.filesize_label = QLabel("")
        self.filesize_label.setObjectName("SmallText")
        self.filesize_label.setAlignment(Qt.AlignCenter)
        right.addWidget(self.filesize_label)
        
        btn_test = QPushButton("Test")
        btn_test.setObjectName("BtnTest")
        btn_test.setCursor(Qt.PointingHandCursor)
        btn_test.setFixedHeight(60)
        btn_test.setFixedWidth(180)
        btn_test.clicked.connect(self.test_requested.emit)
        right.addWidget(btn_test, alignment=Qt.AlignCenter)
        
        btn_back = QPushButton("← Change Image")
        btn_back.setObjectName("BtnBack")
        btn_back.setCursor(Qt.PointingHandCursor)
        btn_back.setFixedHeight(48)
        btn_back.clicked.connect(self.back_requested.emit)
        right.addWidget(btn_back, alignment=Qt.AlignCenter)
        
        # Loading indicator
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setFixedWidth(200)
        self.progress.setVisible(False)
        right.addWidget(self.progress, alignment=Qt.AlignCenter)
        
        self.loading_label = QLabel("Sedang menganalisis...")
        self.loading_label.setObjectName("SmallText")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setVisible(False)
        right.addWidget(self.loading_label)
        
        content.addLayout(right)
        root.addLayout(content)
    
    def set_image(self, path: str):
        """Tampilkan preview gambar"""
        pixmap = QPixmap(path)
        pixmap = pixmap.scaled(
            self.image_frame.width(), self.image_frame.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.image_frame.setPixmap(pixmap)
        
        # Info file
        fname = Path(path).name
        fsize = Path(path).stat().st_size / (1024 * 1024)
        self.filename_label.setText(f"📄 {fname}")
        self.filesize_label.setText(f"Ukuran: {fsize:.2f} MB")
    
    def set_loading(self, loading: bool):
        """Tampilkan/sembunyikan loading indicator"""
        self.progress.setVisible(loading)
        self.loading_label.setVisible(loading)


class Screen3Result(QWidget):
    """Screen 3: Hasil klasifikasi"""
    
    back_requested = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        
        root.addWidget(HeaderWidget())
        
        content = QHBoxLayout()
        content.setContentsMargins(60, 40, 60, 40)
        content.setSpacing(60)
        
        # Kiri: gambar
        left = QVBoxLayout()
        left.setAlignment(Qt.AlignCenter)
        
        self.image_label = QLabel()
        self.image_label.setFixedSize(500, 500)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet(f"""
            QLabel {{
                background-color: {COLOR_PLACEHOLDER};
                border-radius: 12px;
            }}
        """)
        left.addWidget(self.image_label)
        content.addLayout(left)
        
        # Kanan: hasil
        right = QVBoxLayout()
        right.setAlignment(Qt.AlignCenter)
        right.setSpacing(16)
        
        result_header = QLabel("Result:")
        result_header.setObjectName("StatusLabel")
        result_header.setAlignment(Qt.AlignCenter)
        right.addWidget(result_header)
        
        self.result_label = QLabel("—")
        self.result_label.setObjectName("ResultLabel")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)
        right.addWidget(self.result_label)
        
        self.confidence_label = QLabel("")
        self.confidence_label.setObjectName("ConfidenceLabel")
        self.confidence_label.setAlignment(Qt.AlignCenter)
        right.addWidget(self.confidence_label)
        
        self.confidence_bar = QProgressBar()
        self.confidence_bar.setRange(0, 100)
        self.confidence_bar.setFixedWidth(280)
        self.confidence_bar.setFixedHeight(18)
        right.addWidget(self.confidence_bar, alignment=Qt.AlignCenter)
        
        btn_back = QPushButton("← Try Another Image")
        btn_back.setObjectName("BtnBack")
        btn_back.setCursor(Qt.PointingHandCursor)
        btn_back.setFixedHeight(52)
        btn_back.clicked.connect(self.back_requested.emit)
        right.addWidget(btn_back, alignment=Qt.AlignCenter)
        
        disclaimer = QLabel(
            "The results aren't 100% accurate,\n"
            "please never use it to make accusations on someone else."
        )
        disclaimer.setObjectName("DisclaimerText")
        disclaimer.setAlignment(Qt.AlignCenter)
        right.addWidget(disclaimer)
        
        content.addLayout(right)
        root.addLayout(content)
    
    def set_result(self, image_path: str, label: str, prob_ai: float, prob_real: float):
        """Tampilkan hasil klasifikasi"""
        # Tampilkan gambar
        pixmap = QPixmap(image_path).scaled(
            self.image_label.width(), self.image_label.height(),
            Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.image_label.setPixmap(pixmap)
        
        # Tentukan teks dan warna berdasarkan label
        if label == "AiArtData":
            result_text = "It's AI Slop... 🤖"
            result_color = COLOR_AI_RESULT
            confidence = prob_ai
        else:
            result_text = "Human Art! 🎨"
            result_color = COLOR_HUMAN_RESULT
            confidence = prob_real
        
        # Update UI
        self.result_label.setText(result_text)
        self.result_label.setStyleSheet(
            f"color: {result_color}; font-size: 36px; font-weight: 700; font-family: 'Segoe UI';"
        )
        
        pct = int(confidence * 100)
        self.confidence_label.setText(f"Confidence: {pct}%")
        self.confidence_bar.setValue(pct)
        self.confidence_bar.setStyleSheet(f"""
            QProgressBar::chunk {{ background-color: {result_color}; border-radius: 6px; }}
        """)