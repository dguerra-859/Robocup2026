from ultralytics import YOLO

# Carica modello base (nano per Raspberry Pi)
model = YOLO('yolov8n.pt')

# Allena
results = model.train(
    data='/home/pi/Desktop/Nuovo/Robocup2026/dataset.yaml',
    epochs=50,
    imgsz=416,
    device=0,  # GPU (o -1 per CPU)
    patience=10,
    batch=8
)

# Esporta in TFLite per Raspberry Pi
model.export(format='tflite', imgsz=416)