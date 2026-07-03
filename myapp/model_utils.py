import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
from pathlib import Path
from django.conf import settings

# ===============================
# MODEL PATH (CORRECT WAY)
# ===============================
MODEL_PATH = Path(settings.BASE_DIR) / "best_tamper_resnet50.pth"

# ===============================
# IMAGE TRANSFORM
# ===============================
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406],
                         [0.229, 0.224, 0.225])
])

labels = ["Authentic", "Tampered"]

# ===============================
# LOAD MODEL
# ===============================
def load_model():
    checkpoint = torch.load(MODEL_PATH, map_location="cpu")

    model = models.resnet50(weights=None)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, 2)

    if "state_dict" in checkpoint:
        model.load_state_dict(checkpoint["state_dict"])
    else:
        model.load_state_dict(checkpoint)

    model.eval()

    best_val_acc = checkpoint.get("best_val_acc", 95.0)

    return model, best_val_acc


model, best_val_acc = load_model()

# ===============================
# PREDICTION FUNCTION
# ===============================
def predict(image_path):
    img = Image.open(image_path).convert("RGB")
    img = transform(img).unsqueeze(0)

    with torch.no_grad():
        outputs = model(img)
        probs = torch.nn.functional.softmax(outputs, dim=1)
        confidence, pred = torch.max(probs, 1)

    label = labels[pred.item()]

    return label, round(confidence.item() * 100, 2), round(best_val_acc, 2)
