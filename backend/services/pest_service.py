# Pest Detection Service
# Model: YOLOv8 Nano (best.pt)
# Input: image (auto-resized by YOLO to 672x672)
# Output: bounding boxes with 3 pest classes
from backend.services.model_loader import model_store

PEST_CLASSES = ["aphid", "fruit_fly", "scale_insect"]


def predict_pest(image_path: str) -> dict:
    """Detect pests in an uploaded image using YOLOv8."""
    results = model_store.pest_model(image_path, conf=0.25)
    result = results[0]

    detections = []
    for box in result.boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        x1, y1, x2, y2 = box.xyxy[0].tolist()
        class_name = result.names.get(cls_id, f"class_{cls_id}")
        detections.append({
            "pest": class_name,
            "confidence": round(conf * 100, 2),
            "bbox": {
                "x1": round(x1, 1),
                "y1": round(y1, 1),
                "x2": round(x2, 1),
                "y2": round(y2, 1),
            },
        })

    if detections:
        # Report the highest-confidence detection as the primary prediction
        best = max(detections, key=lambda d: d["confidence"])
        prediction_text = f"{best['pest']} ({best['confidence']}% confidence)"
    else:
        prediction_text = "No pests detected"

    return {
        "success": True,
        "prediction": prediction_text,
        "confidence": best["confidence"] if detections else 0.0,
        "details": {
            "total_detections": len(detections),
            "detections": detections,
        },
    }
