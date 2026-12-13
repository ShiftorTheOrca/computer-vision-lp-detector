import base64
import contextlib
import json
import os
import sys
import cv2
import pytesseract
from ultralytics import YOLO
from baca_plat import MODEL_PATH, TESS_CONFIG, preprocess, rapikan_plat

FOLDER = os.path.dirname(os.path.abspath(__file__))


def ke_base64(img):
    _, buf = cv2.imencode(".jpg", img)
    return "data:image/jpeg;base64," + base64.b64encode(buf).decode()


def proses(path):
    img = cv2.imread(path)
    if img is None:
        raise ValueError("Gambar tidak bisa dibuka")
    model = YOLO(os.path.join(FOLDER, '../models', MODEL_PATH))
    anotasi, daftar = img.copy(), []
    for box in model(img, conf=0.4, verbose=False)[0].boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        x1, y1 = max(0, x1 - 4), max(0, y1 - 4)
        x2, y2 = min(img.shape[1], x2 + 4), min(img.shape[0], y2 + 4)
        crop = img[y1:y2, x1:x2]
        siap = preprocess(crop)
        teks = rapikan_plat(pytesseract.image_to_string(siap, config=TESS_CONFIG))
        cv2.rectangle(anotasi, (x1, y1), (x2, y2), (0, 255, 0), 3)
        daftar.append({"teks": teks or "Tidak terbaca",
                       "keyakinan": round(float(box.conf[0]) * 100, 1),
                       "crop": ke_base64(crop), "biner": ke_base64(siap)})
    return {"gambar": ke_base64(anotasi), "plat": daftar}


if __name__ == "__main__":
    # Log library dialihkan ke stderr agar stdout hanya berisi JSON
    with contextlib.redirect_stdout(sys.stderr):
        hasil = proses(sys.argv[1])
    print(json.dumps(hasil))
