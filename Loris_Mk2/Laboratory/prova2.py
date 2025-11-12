#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2
import numpy as np
import imutils
import time
from picamera2 import Picamera2


# === CLASSE PER RICONOSCERE FORME ===
class ShapeDetector:
    def __init__(self):
        pass

    def detect(self, c):
        peri = cv2.arcLength(c, True)
        approx = cv2.approxPolyDP(c, 0.04 * peri, True)
        shape = "unidentified"

        if len(approx) == 4:
            (x, y, w, h) = cv2.boundingRect(approx)
            ar = w / float(h)
            shape = "rectangle" if ar > 1.1 or ar < 0.9 else "square"
        elif len(approx) > 5:
            shape = "circle"
        return shape


# === FUNZIONE PER RICONOSCIMENTO COLORE (più robusta) ===
def detect_color(hsv, contour):
    mask = np.zeros(hsv.shape[:2], np.uint8)
    cv2.drawContours(mask, [contour], -1, 255, -1)
    mean_hsv = cv2.mean(hsv, mask=mask)[:3]
    h, s, v = mean_hsv

    # ROSSO (più ampio e robusto)
    if ((0 <= h <= 20 or 160 <= h <= 180) and s >= 40 and v >= 60):
        return "red"
    # VERDE
    elif (35 <= h <= 90 and s >= 50 and v >= 60):
        return "green"
    # NERO
    elif v < 70:
        return "black"
    # ARGENTO o GRIGIO (bassa saturazione, non bianco puro)
    # escludi il bianco: s < 30 and v > 200 è bianco
    # argento: s < 50 and 80 < v < 200
    elif (s < 50 and 80 <= v < 200):
        return "silver"
    else:
        return "other"




# === MAIN ===
if __name__ == "__main__":
    print("🎥 Avvio videocamera...")
    picam2 = Picamera2()
    picam2.preview_configuration.main.size = (640, 480)
    picam2.preview_configuration.main.format = "RGB888"
    picam2.configure("preview")
    #picam2.set_controls({"AwbMode": "off"})
    #picam2.set_controls({"Brightness": 0.0, "Contrast": 1.1, "Saturation": 1.2, "ExposureValue": 0.2})
    picam2.start()
    print("✅ Videocamera avviata. Premi 'q' per uscire.")

    sd = ShapeDetector()
    prev_time = time.time()
    fps = 0
    while True:
        frame = picam2.capture_array()
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = frame.copy()

        # Calcolo FPS
        now = time.time()
        dt = now - prev_time
        prev_time = now
        fps = 0.9 * fps + 0.1 * (1 / dt)

        hsv = cv2.cvtColor(image, cv2.COLOR_RGB2HSV)
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.threshold(blurred, 60, 255, cv2.THRESH_BINARY)[1]

        # Operazioni morfologiche per pulire l'immagine
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)  # chiudi piccoli buchi
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)   # rimuovi rumore

        cnts = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cnts = imutils.grab_contours(cnts)

        for c in cnts:
            area = cv2.contourArea(c)
            if area < 400:
                continue

            shape_name = sd.detect(c)
            color_name = detect_color(hsv, c)

            # ✅ Filtri specifici richiesti
            valid = (
                (shape_name == "circle" and color_name in ("black", "silver"))
                or (shape_name == "rectangle" and color_name in ("red", "green"))
            )
            if not valid:
                continue

            M = cv2.moments(c)
            if M["m00"] == 0:
                continue
            cX = int(M["m10"] / M["m00"])
            cY = int(M["m01"] / M["m00"])

            # Colori per disegno
            color_bgr = {
                "red": (0, 0, 255),
                "green": (0, 255, 0),
                "black": (40, 40, 40),
                "silver": (192, 192, 192),
            }.get(color_name, (255, 255, 255))

            # Disegno e label
            cv2.drawContours(image, [c], -1, color_bgr, 2)
            label = f"{shape_name.upper()} {color_name.upper()}"
            cv2.putText(image, label, (cX - 60, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color_bgr, 2)

            print(f"📍 {label} trovato a ({cX},{cY})")

        # FPS overlay
        cv2.putText(image, f"FPS: {fps:.1f}", (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Mostra il frame
        cv2.imshow("Raspberry Pi: Shape & Color Detection", cv2.cvtColor(image, cv2.COLOR_RGB2BGR))

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()
    picam2.stop()
    print("👋 Uscita dal programma.")

