# IMPORTS
from flask import Flask, render_template, request, Response
from pathlib import Path
import mediapipe as mp
from train_model import fit_classifier
import numpy as np
import base64
import cv2

# INITIALIZATION
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024
mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(static_image_mode=True,
                    model_complexity=2,
                    enable_segmentation=True,
                    min_detection_confidence=0.5)

# Fit once per process with the installed library and the bundled landmarks.
model = fit_classifier()


# YOGA POSE DETECTION USING IMAGE
def annotate(frame):
    result = pose.process(image=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    if result.pose_landmarks is None:
        return False
    landmarks = result.pose_landmarks.landmark
    row = [coordinate for point in landmarks for coordinate in (point.x, point.y, point.z)]
    features = np.asarray([row], dtype=float)
    label = model.predict(features)[0]
    confidence = float(np.max(model.predict_proba(features)[0])) * 100
    if confidence < 50:
        label = "Unknown Pose"

    mp_drawing.draw_landmarks(image=frame, landmark_list=result.pose_landmarks,
                              connections=mp_pose.POSE_CONNECTIONS)
    cv2.putText(frame, f"{label} ({confidence:.1f}%)", (5, 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return True


def usingImage(frame):
    if not annotate(frame):
        return ""
    success, buffer = cv2.imencode(".jpg", frame)
    if not success:
        return "Image encoding failed", 500
    return base64.b64encode(buffer).decode("ascii")


def usingWebcam():
    camera = cv2.VideoCapture(0)
    try:
        while True:
            success, frame = camera.read()
            if not success:
                break
            annotate(frame)
            encoded, buffer = cv2.imencode(".jpg", frame)
            if not encoded:
                break
            yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                   + buffer.tobytes() + b"\r\n")
    finally:
        camera.release()


# ENDPOINTS
@app.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@app.route('/webcam')
def webcam():
    return(render_template('webcam.html'))


@app.route('/video_capture')
def video_capture():
    return(Response(usingWebcam(), mimetype='multipart/x-mixed-replace; boundary=frame'))


@app.route('/predict', methods=['POST'])
def upload():
    file = request.files.get('file')
    if not file or Path(file.filename).suffix.lower() not in {'.jpg', '.png', '.jpeg'}:
        return 'Choose a PNG or JPEG image', 400
    data = file.read()
    if not data:
        return 'Empty image', 400
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return 'Invalid image', 400
    return usingImage(image)


if __name__ == "__main__":
    app.run()
