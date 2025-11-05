#!/usr/bin/env python3
import cv2, time
from multiprocessing import Queue
from detector_tflite import start_detector

MODEL_PATH = "model.tflite"
FRAME_W, FRAME_H = 640, 480

def main():
    frame_q = Queue(maxsize=2)
    result_q = Queue()
    stop_q = Queue()

    proc = start_detector(MODEL_PATH, frame_q, result_q, stop_q, core_id=3)

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
    if not cap.isOpened():
        print("Camera not found")
        stop_q.put(True)
        proc.join()
        return

    fps_count, last = 0, time.time()

    prova = True
    try:
        while prova:
            ret, frame = cap.read()
            if not ret:
                break

            # queue frame
            if frame_q.full():
                _ = frame_q.get_nowait()
            frame_q.put_nowait(frame)

            detections = []
            while not result_q.empty():
                detections = result_q.get_nowait()

            for (x1, y1, x2, y2, score, cls) in detections:
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{score:.2f}", (x1, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255,0,0), 1)

            cv2.imwrite("frame.jpg", frame)
            fps_count += 1
            if time.time() - last >= 1.0:
                print(f"[main] ~{fps_count} FPS (display)")
                fps_count = 0
                last = time.time()
            prova = False

    except KeyboardInterrupt:
        pass
    finally:
        stop_q.put(True)
        cap.release()
        proc.join(timeout=1)
        print("Stopped cleanly")

if __name__ == "__main__":
    main()
