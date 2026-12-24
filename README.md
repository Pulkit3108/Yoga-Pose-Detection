# Yoga Pose Detection

A Flask web application that classifies five yoga poses from an uploaded image or a local webcam stream. It extracts MediaPipe pose landmarks and passes them to the locally fitted scikit-learn classifier.

> This is an educational computer-vision project, not medical, fitness, or safety advice. A predicted label does not assess form, injury risk, or suitability for a pose.

## Supported Poses

- Downward Dog
- Goddess
- Plank
- Tree
- Warrior II

## How It Works

1. MediaPipe detects 33 body landmarks in an image frame.
2. The application flattens landmark coordinates into model features.
3. The gradient boosting pipeline predicts one of the five classes and returns its highest class probability.
4. Predictions below 50% confidence are displayed as `Unknown Pose`.

The web app supports two local input paths:

- Upload a PNG or JPEG image.
- Open `/webcam` to stream from the camera available to the Python process.

## Preview

![Yoga Pose Detection interface](Docs/media/demo-screenshot.png)

## Demo

https://github.com/user-attachments/assets/872f64ea-059f-4513-9586-5e27a499cf09

## Quick Start

Use Python 3.12. At startup the app fits a classifier once per process from the
included landmark CSV. The original Python pickle remains a historical artifact.
Keep the CSV with the app when copying it.

```bash
git clone https://github.com/Pulkit3108/Yoga-Pose-Detection.git
cd Yoga-Pose-Detection

python3.12 -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000` in a browser. The development server is intended only for local use. Do not expose it directly to an untrusted network.

### Troubleshooting

- **The model fails to initialize:** check that `Machine Learning Code/coords.csv` contains the class column and 99 ordered coordinates.
- **No landmarks detected:** use an image with one clearly visible person and adequate lighting. The app returns no prediction when MediaPipe cannot find a pose.
- **Webcam does not open:** the process must have permission to access the local camera. In remote, container, or hosted environments, the webcam route normally cannot access your browser's camera.
- **Installation fails on a newer Python version:** use a Python 3.12 environment with wheels for MediaPipe and OpenCV.

## Evaluation Notes

The Machine Learning notebook records a 70/30 train-test split with `random_state=42`. Its stored output reports a test accuracy of **98.88%** for both Logistic Regression and Gradient Boosting; the bundled `detect_pose.pkl` is written from the Gradient Boosting pipeline.

That result is a historical notebook output, not an independent benchmark or a guarantee of current runtime performance. It does not establish performance across lighting, camera quality, body types, occlusion, unseen poses, or real-world yoga practice.

## Repository Layout

```text
.
├── app.py                         # Flask application and inference routes
├── detect_pose.pkl                # Original notebook artifact (unused at runtime)
├── train_model.py                 # Fit from the bundled landmark CSV
├── requirements.txt               # Application dependency compatibility baseline
├── templates/ and static/         # Web interface assets
├── Machine Learning Code/         # Landmark classifier training/evaluation notebook
├── Deep Learning Code/            # Separate TensorFlow experiment and saved model
├── Web Scraper/                   # Dataset/source collection notebook and text artifacts
├── Docs/                          # Original report, presentation, artifact notes, and demo media
├── upload/                        # Historical sample only
```

See [artifact notes](Docs/artifacts.md) before modifying or removing notebooks, models, reports, or source data.

## Dependencies And Reproducibility

The training module reads 887 labeled rows, uses the notebook’s 70/30 split with seed 42,
and fits a scaler and gradient boosting classifier on the training subset. The classifier
also uses seed 42. Library versions and training can change individual predictions.
The original notebook accuracy applies only to that experiment.

The deep-learning notebook is a separate experiment and also requires TensorFlow, Matplotlib, and tqdm. Those packages are deliberately not part of the Flask application's runtime dependency set.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before proposing a change. Do not replace `detect_pose.pkl`, edit binary project artifacts, or claim model accuracy without corresponding reproducible evaluation evidence.

## License

No license has been selected. Until one is added, do not assume permission to copy, modify, or redistribute this repository's code, model, data, or documents.

## Local checks

The upload handler accepts PNG and JPEG images within a 10 MiB request limit and decodes
them in memory. An empty or invalid image should return HTTP 400. A blank image should show
the no-landmarks result. Both upload and camera input use RGB landmarks. The displayed
percentage is a model score for one frame. Closing the stream releases the camera.
