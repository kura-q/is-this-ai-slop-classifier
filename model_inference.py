import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms
from PyQt5.QtCore import QThread, pyqtSignal

from config import (
    IMG_SIZE, IMAGENET_MEAN, IMAGENET_STD, 
    LABEL_MAP, MODEL_PATH
)


class ModelManager:
    """Manajer untuk loading dan pengelolaan model"""
    
    def __init__(self):
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    def load_model(self):
        """
        Memuat model dari file yang telah ditentukan.
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        if not MODEL_PATH.exists():
            print(f"[WARN] Model tidak ditemukan di {MODEL_PATH}")
            print("       Aplikasi akan berjalan dalam mode demo.")
            return False
        
        try:
            # Inisialisasi model ResNet50
            mdl = models.resnet50(weights=None)
            
            # Freeze semua parameter
            for p in mdl.parameters():
                p.requires_grad = False
            
            # Modifikasi output layer untuk 2 kelas
            mdl.fc = nn.Sequential(
                nn.Dropout(p=0.5),
                nn.Linear(mdl.fc.in_features, 2)
            )
            
            # Load weights
            mdl.load_state_dict(
                torch.load(str(MODEL_PATH), map_location=self.device)
            )
            
            mdl.to(self.device)
            mdl.eval()
            self.model = mdl
            
            print(f"[OK] Model dimuat dari {MODEL_PATH} → device: {self.device}")
            return True
            
        except Exception as e:
            print(f"[ERR] Gagal load model: {e}")
            return False
    
    def is_available(self):
        """Mengecek apakah model tersedia"""
        return self.model is not None
    
    def get_device(self):
        """Mendapatkan device yang digunakan"""
        return self.device


class InferenceThread(QThread):
    """
    Thread untuk menjalankan inferensi tanpa mem-freeze UI.
    """
    result_ready = pyqtSignal(str, float, float)  # label, prob_ai, prob_real
    error_signal = pyqtSignal(str)
    
    def __init__(self, model, image_path: str, device):
        super().__init__()
        self.model = model
        self.image_path = image_path
        self.device = device
        
        # Transformasi gambar
        self.transform = transforms.Compose([
            transforms.Resize((IMG_SIZE, IMG_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
        ])
    
    def run(self):
        """Eksekusi inferensi di background thread"""
        try:
            # Load dan preprocess gambar
            img = Image.open(self.image_path).convert('RGB')
            tensor = self.transform(img).unsqueeze(0).to(self.device)
            
            # Inferensi
            with torch.no_grad():
                output = self.model(tensor)
                probs = torch.softmax(output, dim=1)[0]
                pred = output.argmax(dim=1).item()
            
            # Ekstrak probabilitas
            prob_real = probs[0].item()
            prob_ai = probs[1].item()
            label = LABEL_MAP[pred]
            
            # Emit hasil
            self.result_ready.emit(label, prob_ai, prob_real)
            
        except Exception as e:
            self.error_signal.emit(str(e))

"""
Cara Kerja Perhitungan Kepercayaan Model

 1. Arsitektur Model
Program menggunakan **ResNet50** yang sudah dimodifikasi untuk klasifikasi 2 kelas:
mdl = models.resnet50(weights=None)
mdl.fc = nn.Sequential(
    nn.Dropout(p=0.5),
    nn.Linear(mdl.fc.in_features, 2)  # Output layer: 2 neuron
)

- Output layer menghasilkan 2 angka (logits) untuk kelas:
  - Indeks 0: RealArt 
  - Indeks 1: AiArtData 

#2. Proses Inferensi
Di InferenceThread.run() (baris 138-158):

with torch.no_grad():
    output = self.model(tensor)        # Raw logits, misal: [2.5, -1.2]
    probs  = torch.softmax(output, dim=1)[0]  # Konversi ke probabilitas
    pred   = output.argmax(dim=1).item()      # Ambil kelas tertinggi

3. Softmax Function
Softmax mengubah logits (angka mentah) menjadi probabilitas yang jumlahnya = 1.0
Rumus matematika:
P(kelas_i) = e^(z_i) / (e^(z_0) + e^(z_1))

Contoh:
Misalkan model menghasilkan logits:
- RealArt (indeks 0): 2.5
- AiArtData (indeks 1): -1.2

Perhitungan:
e^2.5 = 12.18
e^-1.2 = 0.30
Total = 12.18 + 0.30 = 12.48

P(RealArt) = 12.18 / 12.48 = 0.976 (97.6%)
P(AiArtData) = 0.30 / 12.48 = 0.024 (2.4%)

4. Ekstraksi Probabilitas
Setelah softmax, program mengambil probabilitas untuk kedua kelas:

prob_real = probs[0].item()  # Probabilitas untuk Human Art (0-1)
prob_ai   = probs[1].item()  # Probabilitas untuk AI Slop (0-1)

5. Menampilkan Kepercayaan
Di Screen3Result.set_result() (baris 377-408):

if label == "AiArtData":
    confidence = prob_ai   # Pakai probabilitas AI
else:  # RealArt
    confidence = prob_real # Pakai probabilitas Human Art

pct = int(confidence * 100)  # Konversi ke persen (0-100)
self.confidence_bar.setValue(pct)
self.confidence_label.setText(f"Kepercayaan model: {pct}%")

======= Contoh Skenario

Skenario 1: Gambar Human Art
Logits model: [3.2, -0.8]
↓ Softmax
Probabilitas: [0.982, 0.018]
↓
Label: "RealArt"
Kepercayaan: 98% (mengambil prob_real = 0.982)
Tampilan: ✅ "Human Art! 🎨" dengan confidence bar 98%

Skenario 2: Gambar AI Slop
Logits model: [-0.5, 2.1]
↓ Softmax
Probabilitas: [0.071, 0.929]
↓
Label: "AiArtData"  
Kepercayaan: 93% (mengambil prob_ai = 0.929)
Tampilan: 🤖 "It's AI Slop..." dengan confidence bar 93%

Skenario 3: Hasil Tidak Meyakinkan (Low Confidence)
Logits model: [0.6, 0.4]
↓ Softmax
Probabilitas: [0.55, 0.45]
↓
Label: "RealArt" (karena 0.55 > 0.45)
Kepercayaan: 55% (rendah, menunjukkan ketidakpastian)


======== Catatan 
- Confidence 95% tidak berarti 95% benar, tapi model 95% yakin dengan pilihannya
- Gambar yang sulit diklasifikasi akan menghasilkan confidence rendah (50-60%)
- Confidence adalah sebagai alat bantu interpretasi, bukan sebagai kebenaran mutlak

"""