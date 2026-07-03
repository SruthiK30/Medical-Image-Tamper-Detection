from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from django.http import JsonResponse
from django.conf import settings
import os

from .model_utils import predict
from .localization_utils import localize_tamper
from .blockchain import store_image, retrieve_image


# =====================================
# 🔥 MAIN VIEW (UPLOAD + AI + BLOCKCHAIN)
# =====================================
def lamp_view(request):

    if request.method == 'POST' and request.FILES.get('image'):
        try:
            img = request.FILES['image']
            fs = FileSystemStorage()

            # -----------------------------
            # SAVE IMAGE
            # -----------------------------
            filename = fs.save(img.name, img)

            # 🔥 store RELATIVE path
            image_path = fs.path(filename)   

            original_url = settings.MEDIA_URL + filename

            # -----------------------------
            # RUN AI MODEL
            # -----------------------------
            label, confidence, best_val_acc = predict(fs.path(filename))

            print("Label:", label)
            print("Confidence:", confidence)

            tx_hash = None
            image_id = None
            message = None   # 🔥 NEW

            # =============================
            # 🔥 STORE IN BLOCKCHAIN
            # =============================
            if label == "Authentic":
                tx_hash, image_id, status = store_image(image_path)

                print("Stored TX:", tx_hash)
                print("Stored ID:", image_id)
                print("Status:", status)

                # 🔥 HANDLE STATUS
                if status == "stored":
                    message = "Stored Successfully"
                elif status == "exists":
                    message = "Image already exists"
                else:
                    message = "Blockchain storage failed"

                # ❌ If completely failed
                if status == "failed":
                    return JsonResponse({
                        'error': message
                          })

            # =============================
            # 🔥 TAMPER LOCALIZATION
            # =============================
            if label == "Tampered":
                overlay_path, mask_path, tampered_percent = localize_tamper(fs.path(filename))

                overlay_url = settings.MEDIA_URL + os.path.basename(overlay_path)
                mask_url = settings.MEDIA_URL + os.path.basename(mask_path)
            else:
                overlay_url = None
                mask_url = None
                tampered_percent = 0

            # =============================
            # 🔥 FINAL RESPONSE
            # =============================
            return JsonResponse({
                'label': label,
                'confidence': confidence,
                'best_val_acc': best_val_acc,
                'original_url': original_url,
                'overlay_url': overlay_url,
                'mask_url': mask_url,
                'tampered_percent': tampered_percent,
                'tx_hash': tx_hash,
                'image_id': image_id,
                'message': message   
                # 🔥 IMPORTANT ADD
            })

        except Exception as e:
            print("Upload Error:", e)
            return JsonResponse({
                'error': 'Something went wrong'
            })

    return render(request, 'myapp/lamp_page.html')


def stored_page(request):
    return render(request, "myapp/stored.html")


# =====================================
# 🔥 RETRIEVE IMAGE FROM BLOCKCHAIN
# =====================================
def get_image(request):

    if request.method == "POST":
        try:
            image_id = int(request.POST.get("id"))

            image_path = retrieve_image(image_id)

            if not image_path:
                return render(request, "myapp/stored.html", {
                    "error": "No image found"
                })

            return render(request, "myapp/stored.html", {
                "retrieved_image": settings.MEDIA_URL + image_path,
                "image_id": image_id,
                "tx_hash": "Fetched from blockchain"
            })

        except Exception as e:
            return render(request, "myapp/stored.html", {
                "error": "Invalid ID"
            })

    return render(request, "myapp/stored.html")
