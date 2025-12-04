from picamera2 import Picamera2
import cv2
import os

picam2 = Picamera2()
picam2.preview_configuration.main.size = (640, 480)
picam2.preview_configuration.main.format = "RGB888"
picam2.configure("preview")
picam2.start()

# Crea cartelle
os.makedirs("dataset/images/train", exist_ok=True)

print("Premi 's' per salvare, 'q' per uscire")
count = 107

while True:
    frame = picam2.capture_array()
    cv2.imshow("Capture", frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('s'):
        cv2.imwrite(f"dataset/images/train/img_{count:04d}.jpg", frame)
        print(f"Saved img_{count:04d}.jpg")
        count += 1
    elif key == ord('q'):
        break

cv2.destroyAllWindows()
picam2.stop()