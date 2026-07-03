# AI-Based Medical Image Tamper Detection and Localization

## Overview

This project presents an AI-powered framework for detecting and localizing tampered regions in medical images. The system combines deep learning-based classification with pixel-level segmentation to improve the reliability and integrity of medical image analysis.

The framework first detects whether an image has been tampered using a ResNet-50 classifier. If tampering is detected, a U-Net segmentation model accurately localizes the manipulated region by generating a binary mask. The system also incorporates perceptual hashing (pHash) for image integrity verification and blockchain for secure storage of tamper records.

---

## Features

- Medical image tamper detection using ResNet-50
- Pixel-level tamper localization using U-Net
- Binary segmentation mask generation
- Perceptual Hashing (pHash) for image integrity verification
- Blockchain integration for secure tamper record storage
- Django-based web application
- Visual representation of localized tampered regions

---

## Technologies Used

- Python
- Django
- PyTorch
- OpenCV
- NumPy
- Pillow
- SQLite
- HTML
- CSS
- JavaScript

---

## Project Architecture

```
Input Medical Image
        │
        ▼
 Image Preprocessing
        │
        ▼
 ResNet-50 Classification
        │
        ▼
Tampered / Authentic
        │
        ▼
 U-Net Localization
        │
        ▼
 Binary Segmentation Mask
        │
        ▼
 pHash Verification
        │
        ▼
 Blockchain Storage
```

---

## Model Details

### Tamper Detection

- Model: ResNet-50
- Purpose: Binary Classification
- Output:
  - Authentic
  - Tampered

### Tamper Localization

- Model: U-Net
- Input Size: 256 × 256
- Encoder–Decoder Architecture
- Skip Connections
- Output: Binary Tamper Mask

---

## Dataset

- Total Images: 2606
- Ground Truth Masks: 2606

Dataset Split

- Training: 70%
- Validation: 15%
- Testing: 15%

---

## Data Preprocessing

- Image resizing (256 × 256)
- Pixel normalization
- Binary mask generation
- Image-mask alignment

---

## Evaluation Metrics

- Accuracy
- Dice Score
- Pixel Accuracy

---

## Project Structure

```
myproject/
│
├── myapp/
│   ├── static/
│   ├── templates/
│   ├── migrations/
│   ├── views.py
│   ├── models.py
│   ├── prediction.py
│   ├── localization_utils.py
│   ├── blockchain.py
│   └── model_utils.py
│
├── myproject/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── manage.py
└── requirements.txt
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/SruthiK30/Medical-Image-Tamper-Detection.git
```

Move into the project directory

```bash
cd Medical-Image-Tamper-Detection
```

Create a virtual environment

```bash
python -m venv venv
```

Activate the virtual environment

Windows

```bash
venv\Scripts\activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run migrations

```bash
python manage.py migrate
```

Start the server

```bash
python manage.py runserver
```

Open

```
http://127.0.0.1:8000/
```

---

## Future Enhancements

- Attention U-Net
- IoU-based evaluation
- Support for DICOM images
- Real-time deployment
- Cloud integration
- Enhanced blockchain security

---

## Authors

Sruthi K

Department of Computer Science and Engineering

Final Year Project

---

## License

This project is developed for educational and research purposes.
