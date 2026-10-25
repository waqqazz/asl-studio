"""Camera loop: OpenCV → MediaPipe → frozen 42-d features → Keras MLP."""
import threading
import time

import cv2
import numpy as np

from core.inference import (
    bgr_to_rgb,
    create_hands,
    draw_landmarks,
    load_asl_model,
    predict_letter,
    to_features,
)
from core.settings_store import load_settings
from core.stabilizer import LetterStabilizer
from core.suggest import next_letter_suggestions, sentence_suggestions, word_suggestions


class RecognitionRuntime:
    def __init__(self):
        self.settings = load_settings()
        self.model = None
        self.labels = None
        self.hands = None
        self.cap = None
        self.thread = None
        self.stop_event = threading.Event()
        self.lock = threading.Lock()
        self.jpeg = None
        self.camera_ok = False
        self.camera_message = "Starting camera…"
        self.model_ok = False
        self.model_message = ""
        self.letter = None
        self.confidence = 0.0
        self.status = "No hand"
        self.sentence = ""
        self.target = None
        self.target_match = False
        self.fps = 0.0
        self.stabilizer = LetterStabilizer(
            self.settings["hold_frames"], self.settings["letter_cooldown_sec"]
        )
        self._load_model()

    def _load_model(self):
        try:
            self.model, self.labels = load_asl_model()
            self.model_ok = True
            self.model_message = "Model loaded"
        except Exception as exc:
            self.model_ok = False
            self.model_message = str(exc)

    def apply_settings(self, settings):
        with self.lock:
            old_cam = self.settings.get("camera_index")
            self.settings = settings
            self.stabilizer.configure(
                settings["hold_frames"], settings["letter_cooldown_sec"]
            )
            restart = old_cam != settings.get("camera_index")
        if restart:
            self.restart()

    def set_target(self, letter):
        letter = (letter or "").upper()
        with self.lock:
            self.target = letter if letter and letter.isalpha() and len(letter) == 1 else None

    def space(self):
        with self.lock:
            if self.sentence and not self.sentence.endswith(" "):
                self.sentence += " "
            self.stabilizer.reset_run()

    def backspace(self):
        with self.lock:
            self.sentence = self.sentence[:-1]
            self.stabilizer.reset_run()

    def clear(self):
        with self.lock:
            self.sentence = ""
            self.stabilizer.reset_run()

    def apply_text(self, text):
        with self.lock:
            self.sentence = (text or "").upper()
            self.stabilizer.reset_run()

    def snapshot(self):
        with self.lock:
            sentence = self.sentence
            words = word_suggestions(sentence)
            letters = next_letter_suggestions(sentence)
            phrases = sentence_suggestions(sentence)
            return {
                "letter": self.letter,
                "confidence": round(self.confidence, 4),
                "status": self.status,
                "sentence": sentence,
                "target": self.target,
                "target_match": self.target_match,
                "camera_ok": self.camera_ok,
                "camera_message": self.camera_message,
                "model_ok": self.model_ok,
                "model_message": self.model_message,
                "fps": round(self.fps, 1),
                "conf_thresh": self.settings["conf_thresh"],
                "word_suggestions": words,
                "next_letters": letters,
                "sentence_suggestions": phrases,
                "tts_enabled": self.settings["tts_enabled"],
            }

    def mjpeg_bytes(self):
        with self.lock:
            data = self.jpeg
        if data is None:
            frame = np.zeros((480, 720, 3), dtype=np.uint8)
            frame[:] = (18, 22, 32)
            cv2.putText(
                frame,
                self.camera_message or "Waiting for camera",
                (40, 240),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (200, 200, 200),
                2,
            )
            ok, buf = cv2.imencode(".jpg", frame)
            return buf.tobytes() if ok else b""
        return data

    def start(self):
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def restart(self):
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=2.0)
        self.start()

    def _open_camera(self):
        idx = int(self.settings.get("camera_index", 0))
        cap = cv2.VideoCapture(idx)
        if not cap.isOpened():
            return None
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)
        return cap

    def _loop(self):
        self.hands = create_hands()
        self.cap = self._open_camera()
        if self.cap is None:
            with self.lock:
                self.camera_ok = False
                self.camera_message = "Could not open webcam. Check Settings → camera index."
            return
        with self.lock:
            self.camera_ok = True
            self.camera_message = "Camera live"
        last_fps = time.time()
        frames = 0
        while not self.stop_event.is_set():
            ok, frame = self.cap.read()
            if not ok:
                with self.lock:
                    self.camera_ok = False
                    self.camera_message = "Could not read webcam."
                time.sleep(0.05)
                continue
            if self.settings.get("mirror", True):
                frame = cv2.flip(frame, 1)
            rgb = bgr_to_rgb(frame)
            res = self.hands.process(rgb)

            letter = None
            conf = 0.0
            status = "No hand"
            match = False
            committed = None

            if res.multi_hand_landmarks:
                hl = res.multi_hand_landmarks[0]
                draw_landmarks(frame, hl)
                feat = to_features(hl)
                if feat is not None and self.model_ok:
                    letter, conf = predict_letter(self.model, self.labels, feat)
                    thresh = float(self.settings["conf_thresh"])
                    if conf >= thresh:
                        status = letter
                        committed = self.stabilizer.update(letter, True)
                    else:
                        status = "Unknown"
                        self.stabilizer.update(None, False)
                else:
                    self.stabilizer.update(None, False)
            else:
                self.stabilizer.update(None, False)

            with self.lock:
                if committed:
                    self.sentence += committed
                if self.target and letter and conf >= float(self.settings["conf_thresh"]):
                    match = letter == self.target
                self.letter = None if status in ("No hand", "Unknown") else letter
                self.confidence = conf
                self.status = status
                self.target_match = match
                overlay = status if status in ("No hand", "Unknown") else f"{letter}  {conf*100:.0f}%"
                cv2.putText(
                    frame,
                    overlay,
                    (16, 36),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1.0,
                    (80, 220, 140) if match else (0, 255, 0),
                    2,
                )
                ok_jpg, buf = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
                if ok_jpg:
                    self.jpeg = buf.tobytes()
                self.camera_ok = True

            frames += 1
            now = time.time()
            if now - last_fps >= 0.5:
                with self.lock:
                    self.fps = frames / (now - last_fps)
                frames = 0
                last_fps = now

        if self.cap is not None:
            self.cap.release()
            self.cap = None
        if self.hands is not None:
            self.hands.close()
            self.hands = None


runtime = RecognitionRuntime()
