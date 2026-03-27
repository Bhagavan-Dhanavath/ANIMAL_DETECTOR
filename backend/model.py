import os
import cv2
from ultralytics import YOLO
from google import genai

# -------------------------------------------------
# 1. CONFIG
# -------------------------------------------------

# 🔒 Put your NEW API key here
client = genai.Client(api_key="AIzaSyDXvsbPsv8Ye8v0AIgL9edwTda43vxKWvE")

YOLO_WEIGHTS = os.path.join(os.path.dirname(__file__), "models", "yolov8n.pt")
model = YOLO(YOLO_WEIGHTS)

BOUNDARY_X = 240
CONF_THRESHOLD = 0.40

# -------------------------------------------------
# 2. WILD ANIMALS
# -------------------------------------------------
WILD_ANIMALS = {
    "tiger","lion","leopard","elephant","deer","bear","wolf","fox","monkey",
    "rhino","buffalo","hyena","jaguar","panther","cougar","puma","crocodile",
    "alligator"
}

ANIMAL_INFO = {
    "tiger": "Tiger: Apex predator.",
    "lion": "Lion: King of jungle.",
    "elephant": "Elephant: Giant herbivore.",
    "bear": "Bear: Powerful omnivore.",
    "wolf": "Wolf: Pack hunter.",
    "fox": "Fox: Fast & alert.",
    "deer": "Deer: Harmless herbivore.",
    "leopard": "Leopard: Stealth predator.",
    "monkey": "Monkey: Intelligent mammal."
}

# -------------------------------------------------
# 3. GEMINI FUNCTION (FINAL FIXED)
# -------------------------------------------------
def classify_once_with_gemini(image_np):
    try:
        print("📡 Calling Gemini (fixed)...")

        _, buffer = cv2.imencode(".jpg", image_np)
        img_bytes = buffer.tobytes()

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[
                {
                    "role": "user",
                    "parts": [
                        {"text": "Identify the animal. Reply with one word like lion, fox, tiger."},
                        {
                            "inline_data": {
                                "mime_type": "image/jpeg",
                                "data": img_bytes
                            }
                        }
                    ]
                }
            ]
        )

        text = response.text.lower().strip()
        print("🧠 Gemini RAW:", text)

        # extract correct animal
        for word in text.split():
            if word in WILD_ANIMALS:
                print("✅ Extracted:", word)
                return word

        return text.split()[0]

    except Exception as e:
        print("❌ Gemini ERROR:", e)
        return None

# -------------------------------------------------
# 4. MAIN PROCESS FUNCTION
# -------------------------------------------------
def process_video(input_path, output_folder="outputs"):

    cap = cv2.VideoCapture(input_path)
    if not cap.isOpened():
        raise RuntimeError("Cannot open video")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    frame_no = 0

    detections = []
    first_cross = None
    gemini_name = None  # 🔥 only once

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_no += 1

        # Skip frames for performance
        if frame_no % 5 != 0:
            continue

        frame = cv2.resize(frame, (480, 270))

        results = model(frame, verbose=False)[0]

        if results.boxes is None:
            continue

        for box in results.boxes:
            conf = float(box.conf[0])
            if conf < CONF_THRESHOLD:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # -------------------------------------------------
            # 🔥 GEMINI (FULL FRAME, ONLY ONCE)
            # -------------------------------------------------
            if gemini_name is None:
                print("📸 Sending FULL frame to Gemini...")
                gemini_name = classify_once_with_gemini(frame)

                # fallback if Gemini fails
                if not gemini_name:
                    cls_id = int(box.cls[0])
                    gemini_name = model.names[cls_id].lower()
                    print("⚠️ YOLO fallback:", gemini_name)

                print("✅ Final Animal Name:", gemini_name)

            # -------------------------------------------------
            # USE FINAL NAME
            # -------------------------------------------------
            label = gemini_name

            center_x = (x1 + x2) // 2
            crossed = center_x > BOUNDARY_X
            time_sec = round(frame_no / fps, 2)

            is_wild = any(w in label for w in WILD_ANIMALS)

            detections.append({
                "animal": label,
                "confidence": round(conf * 100, 2),
                "time_sec": time_sec,
                "bbox": [x1, y1, x2, y2],
                "crossed": crossed,
                "is_wild": is_wild
            })

            if crossed and first_cross is None:
                first_cross = {
                    "animal": label,
                    "confidence": round(conf * 100, 2),
                    "time_sec": time_sec,
                    "bbox": [x1, y1, x2, y2],
                    "is_wild": is_wild,
                    "info": ANIMAL_INFO.get(label, "No info available")
                }

    cap.release()

    return detections, first_cross, None