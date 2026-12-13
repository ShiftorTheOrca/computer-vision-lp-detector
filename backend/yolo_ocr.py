from ultralytics import YOLO
import os
import cv2
import sys
import base64
import json

def ke_base64(img):
    _, buf = cv2.imencode(".jpg", img)
    return "data:image/jpeg;base64," + base64.b64encode(buf).decode()

# Jalankan program jika ada parameter path citra
if len(sys.argv) > 1:
  # Mengambil path citra
  image_name = sys.argv[1]

  # Me-load model YOLO
  current_dir = os.path.dirname(os.path.abspath(__file__))  
  detector_dir = os.path.join(current_dir, '../models', 'best.pt')
  reader_dir = os.path.join(current_dir, '../models', 'ocr_v8s_TA_160423030.pt')
  license_plate_detector = YOLO(detector_dir)
  license_plate_reader = YOLO(reader_dir)

  # Mengambil citra hasil tangkapan
  image_path = os.path.join(current_dir, 'img', image_name)
  img = cv2.imread(image_path)
  annotated_image = img.copy()
  
  # ================================= Start YOLO Deteksi =================================
  # Mendeteksi plat nomor pada citra
  detection_results = license_plate_detector.predict(img, verbose=False)[0]
  detected_license_plates = []
  
  # Memotong seluruh plat nomor pada citra
  for i, box in enumerate(detection_results.boxes):
    # Memotong citra untuk menyisakan plat nomor berdasarkan bounding box deteksi
    x1, y1, x2, y2 = box.xyxy[0].tolist()
    x1 = int(x1)
    x2 = int(x2)
    y1 = int(y1)
    y2 = int(y2)
    cropped_license_image = img[y1:y2, x1:x2]
    cv2.rectangle(annotated_image, (x1, y1), (x2, y2), (0, 255, 0), 3)
    
    # Menyimpan koordinat x awal (kiri) plat nomor dan nilai confidence
    detected_license_plates.append([ 
      cropped_license_image, 
      round(box.conf[0].item(), 2), 
    ])
  # =================================  End YOLO Deteksi  =================================
  
  
  # =================================   Start OCR   =================================
  for i, lp in enumerate(detected_license_plates):
    # Preprocessing citra
    preprocessed_license_image = cv2.resize(lp[0], (640, 201))
    
    # Mendeteksi karakter nomor polisi pada citra plat nomor
    ocr_results = license_plate_reader.predict(
      preprocessed_license_image, 
      verbose=False, 
      iou=0.4, 
      agnostic_nms=True
    )[0]
    
    # Mengambil mapping/dictionary ID karakter dengan karakter alfanumerik dan hasil deteksi karakter
    char_id = ocr_results.names
    char_boxes = ocr_results.boxes
    
    # Membaca karakter dan koordinat karakter
    chars = []
    for box in char_boxes:
      # Mengambil koordinat bounding box dari prediksi
      x1, y1, x2, y2 = box.xyxy[0].tolist()
    
      # Mengambil karakter alfanumerik berdasarkan ID prediksi beserta confidence score
      cls_id = int(box.cls[0].item())
      char = char_id[cls_id]
      conf = box.conf[0].item()
      
      # Mendapatkan tinggi karakter
      char_height = y2 - y1
    
      # Menyimpan koordinat dan karakter ke dalam array
      chars.append((x1, char, conf, char_height))
    
    # Mem-filter karakter berdasarkan ukuran (menghindari deteksi angka masa berlaku plat)
    if len(chars) > 0:
      max_char_height = max(c[3] for c in chars)
    else: max_char_height = 0

    # Mem-filter plat nomor berdasarkan ukuran minimum tertentu
    threshold = max_char_height * 0.5
    valid_chars = [c for c in chars if c[3] >= threshold]

    # Mengurutkan berdasarkan koordinat x1 (karakter ter-kiri)
    valid_chars.sort(key=lambda c: c[0])

    # Menggabungkan karakter menjadi string
    plate_text = ''.join(c[1] for c in valid_chars)
    
    # Menghitung rata-rata confidence pembacaan
    confidences = []
    for c in valid_chars:
        confidences.append(c[2])
    if (len(confidences) > 0):
      avg_confidence = round(sum(confidences) / len(confidences), 2)
    else: avg_confidence = 0
    detected_license_plates[i].extend([plate_text, avg_confidence])
  # =================================    End YOLO OCR    =================================
  
  # Array detected_license_plates berisi [img, det_conf, plate_text, avg_confidence]
  if (len(detected_license_plates) > 0):
    # Menampilkan hasil pembacaan nomor polisi pada citra
    result = []
    for i, lp_data in enumerate(detected_license_plates):
      img, det_conf, plate_number, _ = lp_data
      result.append({"teks": plate_number or "Tidak terbaca",
                    "keyakinan": round(float(det_conf) * 100, 1),
                    "crop": ke_base64(img)})
      
      # result.append({"teks": plate_number or "Tidak terbaca",
      #                  "keyakinan": round(float(box.conf[0]) * 100, 1),
      #                  "crop": 'crop', "biner": 'biner'})
    
  # print({"gambar": 'gmbr', "plat": result})
  json_result = json.dumps({"gambar": ke_base64(annotated_image), "plat": result})
  print(json_result)