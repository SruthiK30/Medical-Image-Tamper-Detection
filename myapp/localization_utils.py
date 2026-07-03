import torch
import torch.nn as nn
import cv2
import numpy as np
from PIL import Image
from pathlib import Path
from django.conf import settings
from torchvision import transforms
import os

# ===============================
# MODEL PATH
# ===============================
UNET_MODEL_PATH = Path(settings.BASE_DIR) / "best_unet.pth"

# ===============================
# UNET ARCHITECTURE (EXACT MATCH)
# ===============================

class DoubleConv(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_ch, out_ch, 3, padding=1),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        return self.conv(x)


class UNet(nn.Module):
    def __init__(self):
        super().__init__()

        self.down1 = DoubleConv(3, 64)
        self.down2 = DoubleConv(64, 128)
        self.down3 = DoubleConv(128, 256)
        self.down4 = DoubleConv(256, 512)
        self.pool = nn.MaxPool2d(2)

        self.middle = DoubleConv(512, 1024)

        self.up4 = nn.ConvTranspose2d(1024, 512, 2, stride=2)
        self.conv4 = DoubleConv(1024, 512)

        self.up3 = nn.ConvTranspose2d(512, 256, 2, stride=2)
        self.conv3 = DoubleConv(512, 256)

        self.up2 = nn.ConvTranspose2d(256, 128, 2, stride=2)
        self.conv2 = DoubleConv(256, 128)

        self.up1 = nn.ConvTranspose2d(128, 64, 2, stride=2)
        self.conv1 = DoubleConv(128, 64)

        self.out = nn.Conv2d(64, 1, 1)

    def forward(self, x):
        d1 = self.down1(x)
        d2 = self.down2(self.pool(d1))
        d3 = self.down3(self.pool(d2))
        d4 = self.down4(self.pool(d3))

        m = self.middle(self.pool(d4))

        u4 = self.conv4(torch.cat([self.up4(m), d4], dim=1))
        u3 = self.conv3(torch.cat([self.up3(u4), d3], dim=1))
        u2 = self.conv2(torch.cat([self.up2(u3), d2], dim=1))
        u1 = self.conv1(torch.cat([self.up1(u2), d1], dim=1))

        return torch.sigmoid(self.out(u1))


# ===============================
# LOAD MODEL
# ===============================

def load_unet():
    model = UNet()
    model.load_state_dict(torch.load(UNET_MODEL_PATH, map_location="cpu"))
    model.eval()
    return model


unet_model = load_unet()

# ===============================
# TRANSFORM (256x256 EXACT MATCH)
# ===============================

transform = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
])

# ===============================
# LOCALIZATION FUNCTION
# ===============================

def localize_tamper(image_path):

    print("Generating tamper localization image...")

    # Read original image
    original = cv2.imread(image_path)
    original_rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)

    # Prepare tensor
    pil_img = Image.fromarray(original_rgb)
    input_tensor = transform(pil_img).unsqueeze(0)

    # Predict mask
    with torch.no_grad():
        output = unet_model(input_tensor)

    mask = output.squeeze().cpu().numpy()
    mask_binary = (mask > 0.5).astype(np.uint8) * 255

    # Resize mask back to original size
    mask_resized = cv2.resize(
        mask_binary,
        (original.shape[1], original.shape[0])
    )

    # ===============================
    # CALCULATE TAMPER PERCENTAGE
    # ===============================
    tampered_pixels = np.sum(mask_resized == 255)
    total_pixels = mask_resized.size
    tampered_percentage = (tampered_pixels / total_pixels) * 100

    # ===============================
    # SAVE BLACK & WHITE MASK
    # ===============================
    base, ext = os.path.splitext(image_path)

    mask_path = base + "_mask.png"
    cv2.imwrite(mask_path, mask_resized)

    # ===============================
    # CREATE HEATMAP OVERLAY
    # ===============================
    heatmap = cv2.applyColorMap(mask_resized, cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(original, 0.7, heatmap, 0.3, 0)

    overlay_path = base + "_tampered" + ext
    cv2.imwrite(overlay_path, overlay)

    # ===============================
    # RETURN EVERYTHING NEEDED
    # ===============================
    return overlay_path, mask_path, round(tampered_percentage, 2)
