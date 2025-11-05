#!/usr/bin/env python3
import os, time
import numpy as np
import cv2
from multiprocessing import Process, Queue
import tflite_runtime.interpreter as tflite

def pin_to_core(core_id=3):
    try:
        os.sched_setaffinity(0, {core_id})
        print(f"[detector] pinned to core {core_id}")
    except Exception as e:
        print(f"[detector] affinity not supported: {e}")

def load_interpreter(model_path):
    inter = tflite.Interpreter(model_path=model_path, num_threads=4)
    inter.allocate_tensors()
    input_details = inter.get_input_details()
    output_details = inter.get_output_details()
    return inter, input_details, output_details

def preprocess(frame, target_shape):
    h, w = target_shape
    img = cv2.resize(frame, (w, h))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = np.expand_dims(img, axis=0).astype(np.uint8)
    return img

def postprocess(outputs, img_shape, score_thresh=0.5):
    # SSD-style outputs: boxes, classes, scores, count
    boxes, classes, scores, count = outputs
    h, w, _ = img_shape
    dets = []
    for i in range(int(count[0])):
        if scores[0][i] < score_thresh:
            continue
        ymin, xmin, ymax, xmax = boxes[0][i]
        x1, y1 = int(xmin*w), int(ymin*h)
        x2, y2 = int(xmax*w), int(ymax*h)
        dets.append((x1, y1, x2, y2, float(scores[0][i]), int(classes[0][i])))
    return dets

def detector_proc(frame_q, result_q, stop_q, model_path="model.tflite", core_id=3):
    pin_to_core(core_id)
    interpreter, in_det, out_det = load_interpreter(model_path)
    in_shape = in_det[0]['shape'][1:3]

    last_time = time.time()
    frames = 0
    while stop_q.empty():
        try:
            frame = frame_q.get(timeout=0.5)
        except:
            continue

        inp = preprocess(frame, in_shape)
        interpreter.set_tensor(in_det[0]['index'], inp)
        interpreter.invoke()

        outputs = [interpreter.get_tensor(o['index']) for o in out_det]
        detections = postprocess(outputs, frame.shape, score_thresh=0.4)
        result_q.put(detections)

        frames += 1
        if time.time() - last_time >= 1.0:
            print(f"[detector] ~{frames} FPS")
            frames = 0
            last_time = time.time()

    print("[detector] stopping")

def start_detector(model_path, frame_q, result_q, stop_q, core_id=3):
    p = Process(target=detector_proc, args=(frame_q, result_q, stop_q, model_path, core_id), daemon=True)
    p.start()
    return p
