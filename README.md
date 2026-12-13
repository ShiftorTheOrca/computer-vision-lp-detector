# Computer Vision Final Project

A web-based license plate detector & reader using YOLO and Tesseract OCR. 
Aplikasi kasir mobile Toko Makmur Jaya berbasis Ionic Angular untuk pencatatan stok produk dan transaksi penjualan offline.

## Prasyarat

- Node.js (v18 ke atas)
- Ionic CLI (`npm install -g @ionic/cli`)

## Installation

1. Clone repository to 'htdocs' folder of XAMPP or other web service folder:
   ```bash
   git clone https://github.com/ShiftorTheOrca/computer-vision-lp-detector.git
   cd computer-vision-lp-detector
   ```


2. Install TesseractOCR:
   ```bash
   winget install UB-Mannheim.TesseractOCR
   ```

3. Install virtual environment:
   ```bash
   python -m venv .venv
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
   .venv\Scripts\Activate.ps1
   ```

Access app in `http://localhost/computer-vision-lp-detector`.

Choose from 2 OCR models to use: 
- Tesseract OCR
- YOLOv8s
