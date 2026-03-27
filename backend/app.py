import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import traceback

from model import process_video

app = Flask(__name__)
CORS(app)

# -------------------------------
# PATH SETUP
# -------------------------------
BASE_DIR = os.path.dirname(__file__)
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------
# EMAIL CONFIG (APP PASSWORD)
# -------------------------------
SENDER_EMAIL = "dhanavathbhagavan143@gmail.com"
SENDER_PASSWORD = "bwgb oopy rzyj qewl".replace(" ", "")
RECEIVER_EMAIL = "dhanavathbhagavan17@gmail.com"

# -------------------------------
# SEND EMAIL FUNCTION
# -------------------------------
def send_email(animal, entry_time, confidence):
    try:
        print("🚀 Sending email...")

        subject = f"⚠️ WILD ANIMAL ALERT: {animal.upper()}"
        body = f"""
A wild animal has entered the restricted zone.

Animal: {animal}
Time: {entry_time}
Confidence: {confidence}%

Stay safe!
"""

        msg = MIMEMultipart()
        msg["From"] = SENDER_EMAIL
        msg["To"] = RECEIVER_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        print("✅ Email sent successfully!")

    except Exception:
        print("❌ Email failed!")
        traceback.print_exc()


# -------------------------------
# DETECT API
# -------------------------------
@app.route("/detect", methods=["POST"])
def detect():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No video uploaded"}), 400

        file = request.files["file"]

        filename = f"video_{int(datetime.now().timestamp())}.mp4"
        filepath = os.path.join(UPLOAD_DIR, filename)
        file.save(filepath)

        print("📁 Video saved:", filepath)

        # Run detection
        detections, first_cross, processed_file = process_video(filepath, OUTPUT_DIR)

        print("🔍 First Cross:", first_cross)

        wild_alert = False

        # ✅ CLEAN LOGIC (NO STRING MATCHING)
        if first_cross:
            animal = first_cross["animal"]
            time_sec = f"{first_cross['time_sec']}s"
            confidence = first_cross["confidence"]

            print("🐾 Detected Animal:", animal)
            print("🌿 Is Wild:", first_cross.get("is_wild"))

            if first_cross.get("is_wild"):
                print("🔥 Wild animal detected → sending email")
                wild_alert = True
                send_email(animal, time_sec, confidence)
            else:
                print("ℹ️ Not a wild animal")

        return jsonify({
            "status": "success",
            "detections": detections,
            "first_cross": first_cross,
            "wild_alert": wild_alert,
            "processed_video": f"/outputs/{processed_file}" if processed_file else None
        })

    except Exception as e:
        print("❌ SERVER ERROR")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# -------------------------------
# SERVE OUTPUT FILES
# -------------------------------
@app.route("/outputs/<path:filename>")
def outputs(filename):
    return send_from_directory(OUTPUT_DIR, filename)


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    print("🚀 Server running on http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)