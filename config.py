from pathlib import Path

# ─────────────────────────────────────────────
#  PATH KONFIGURASI
# ─────────────────────────────────────────────
MODEL_PATH    = Path(__file__).parent / "model/model_BASE.pth"
LOGO_PATH     = Path(__file__).parent / "IsThisAISlop_Logo.png"

# ─────────────────────────────────────────────
#  MODEL KONFIGURASI
# ─────────────────────────────────────────────
IMG_SIZE      = 224
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD  = [0.229, 0.224, 0.225]
LABEL_MAP     = {0: 'RealArt', 1: 'AiArtData'}
MAX_FILE_MB   = 10

# ─────────────────────────────────────────────
#  WARNA (dari Figma)
# ─────────────────────────────────────────────
COLOR_HEADER        = "#ACC2E0"   # biru muda header
COLOR_PRIMARY       = "#454E8B"   # biru tua/indigo (teks & tombol)
COLOR_WHITE         = "#FFFFFF"
COLOR_PLACEHOLDER   = "#D9D9D9"
COLOR_BTN_HOVER     = "#5A65A8"
COLOR_BTN_PRESS     = "#363D6E"
COLOR_AI_RESULT     = "#C0392B"   # merah untuk "AI Slop"
COLOR_HUMAN_RESULT  = "#27AE60"   # hijau untuk "Human Art"

# ─────────────────────────────────────────────
#  STYLESHEET GLOBAL
# ─────────────────────────────────────────────
def get_stylesheet():
    """Mengembalikan stylesheet global untuk aplikasi"""
    return f"""
QMainWindow, QWidget {{
    background-color: {COLOR_WHITE};
    font-family: "Segoe UI";
}}

/* Header */
#Header {{
    background-color: {COLOR_HEADER};
    min-height: 100px;
    max-height: 100px;
}}
#AppTitle {{
    color: {COLOR_PRIMARY};
    font-size: 28px;
    font-weight: 700;
    font-family: "Segoe UI";
    letter-spacing: 1px;
}}
#AppSubtitle {{
    color: {COLOR_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
}}

/* Tombol utama (pill shape) */
#BtnUpload, #BtnTest, #BtnBack {{
    background-color: {COLOR_HEADER};
    color: {COLOR_PRIMARY};
    font-family: "Segoe UI";
    font-size: 18px;
    font-weight: 700;
    border-radius: 40px;
    padding: 14px 48px;
    border: none;
}}
#BtnUpload:hover, #BtnTest:hover, #BtnBack:hover {{
    background-color: {COLOR_BTN_HOVER};
    color: {COLOR_WHITE};
}}
#BtnUpload:pressed, #BtnTest:pressed, #BtnBack:pressed {{
    background-color: {COLOR_BTN_PRESS};
    color: {COLOR_WHITE};
}}

/* Teks deskripsi */
#DescText {{
    color: {COLOR_PRIMARY};
    font-size: 16px;
    font-family: "Segoe UI";
    font-weight: 500;
}}
#SmallText {{
    color: {COLOR_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
}}
#DisclaimerText {{
    color: {COLOR_PRIMARY};
    font-size: 13px;
    font-family: "Segoe UI";
    font-style: italic;
}}

/* Placeholder gambar */
#ImageFrame {{
    background-color: {COLOR_PLACEHOLDER};
    border-radius: 12px;
}}

/* Label status */
#StatusLabel {{
    color: {COLOR_PRIMARY};
    font-size: 16px;
    font-family: "Segoe UI";
    font-weight: 500;
}}

/* Hasil klasifikasi */
#ResultLabel {{
    font-size: 42px;
    font-weight: 700;
    font-family: "Segoe UI";
}}
#ResultSub {{
    color: {COLOR_PRIMARY};
    font-size: 14px;
    font-family: "Segoe UI";
    font-style: italic;
}}
#ConfidenceLabel {{
    color: {COLOR_PRIMARY};
    font-size: 15px;
    font-family: "Segoe UI";
    font-weight: 600;
}}

/* Progress bar saat loading */
QProgressBar {{
    border: 2px solid {COLOR_HEADER};
    border-radius: 8px;
    background: #EEF3FA;
    height: 16px;
    text-align: center;
    color: {COLOR_PRIMARY};
    font-size: 12px;
}}
QProgressBar::chunk {{
    background-color: {COLOR_PRIMARY};
    border-radius: 6px;
}}
"""