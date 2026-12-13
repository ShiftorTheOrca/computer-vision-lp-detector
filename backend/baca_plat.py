import os
import re
import cv2
import numpy as np
import pytesseract
from ultralytics import YOLO

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

MODEL_PATH = "best.pt"
IMAGE_PATH = "mobil.jpg"

TESS_CONFIG = (
    "--oem 3 --psm 6 "
    "-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
)

KE_ANGKA = {"O": "0", "Q": "0", "D": "0", "I": "1", "Z": "2", "S": "5", "G": "6", "B": "8"}
KE_HURUF = {"0": "O", "1": "I", "2": "Z", "5": "S", "6": "G", "8": "B"}


def preprocess(crop):
    h, w = crop.shape[:2]

    # 1. Ambil 68% bagian atas (buang 01-28) & pangkas 6% pinggir kiri/kanan/atas (buang bingkai hitam)
    if h > 25 and w > 40:
        crop = crop[int(h * 0.06) : int(h * 0.68), int(w * 0.06) : int(w * 0.94)]

    # 2. Grayscale
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)

    # 3. Resize Proporsional ke Tinggi 100px
    scale = 100.0 / max(1, gray.shape[0])
    resized = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)

    # 4. Inversi otomatis jika plat dasar hitam
    if np.mean(resized) < 127:
        resized = cv2.bitwise_not(resized)

    # 5. Rentangkan kontras (hitam makin pekat, putih makin bersih) tanpa binerisasi kasar
    norm = cv2.normalize(resized, None, 0, 255, cv2.NORM_MINMAX)

    # 6. Border putih 25px
    return cv2.copyMakeBorder(norm, 25, 25, 25, 25, cv2.BORDER_CONSTANT, value=255)


def rapikan_plat(teks):
    """Ambil baris pertama saja (jika masih ada sisa baris pajak) lalu bersihkan simbol."""
    baris = [b.strip() for b in teks.splitlines() if b.strip()]
    utama = baris[0] if baris else ""
    bersih = re.sub(r"[^A-Z0-9]", "", utama.upper())

    # Koreksi karakter sesuai pola plat Indonesia: [Huruf][Angka][Huruf]
    cocok = re.match(r"^([A-Z0-9]{1,2}?)(\d[\dOQDIZSGB]{0,3})([A-Z0-9]{0,3})$", bersih)
    if cocok:
        depan, tengah, belakang = cocok.groups()
        depan = "".join(KE_HURUF.get(c, c) for c in depan)
        tengah = "".join(KE_ANGKA.get(c, c) for c in tengah)
        belakang = "".join(KE_HURUF.get(c, c) for c in belakang)
        return f"{depan} {tengah} {belakang}".strip()

    return bersih