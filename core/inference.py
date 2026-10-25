import os

import cv2
import mediapipe as mp
import numpy as np
from tensorflow.keras.models import load_model


MODEL_PATH = "model/asl_landmarks_mlp.h5"
LABELS_PATH = "model/labels.txt"


class ASLInference:
    def __init__(self):
        self.model = None
        self.labels = []

        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils

        self.dot = self.mp_drawing.DrawingSpec(
            color=(0, 0, 255),
            thickness=2,
            circle_radius=2
        )

        self.line = self.mp_drawing.DrawingSpec(
            color=(0, 0, 255),
            thickness=2
        )

        self.hands = None

    def load(self):
        """Load the existing trained ASL model and labels."""

        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                f"Model not found: {MODEL_PATH}"
            )

        if not os.path.exists(LABELS_PATH):
            raise FileNotFoundError(
                f"Labels not found: {LABELS_PATH}"
            )

        self.model = load_model(MODEL_PATH)

        with open(LABELS_PATH, "r") as f:
            self.labels = [
                line.strip()
                for line in f
                if line.strip()
            ]

        if len(self.labels) != 26:
            raise ValueError(
                f"Expected 26 labels, found {len(self.labels)}"
            )

        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )

    def to_features(self, hand_landmarks):
        """
        Convert MediaPipe hand landmarks into the exact
        42-feature representation used by the trained model.
        """

        pts = np.array(
            [
                [lm.x, lm.y]
                for lm in hand_landmarks.landmark
            ],
            dtype=np.float32
        )

        # Wrist is landmark 0.
        origin = pts[0].copy()

        # Make coordinates relative to the wrist.
        pts_rel = pts - origin

        # Normalize by the maximum distance from the wrist.
        scale = np.max(
            np.linalg.norm(pts_rel, axis=1)
        )

        if scale < 1e-6:
            return None

        pts_rel /= scale

        # Exactly (1, 42)
        return pts_rel.flatten().reshape(1, -1)

    def process_frame(self, frame, confidence_threshold=0.60):
        """
        Process one OpenCV BGR frame.

        Returns:
            frame: frame with landmarks drawn
            result: dictionary containing prediction information
        """

        if self.model is None or self.hands is None:
            self.load()

        # Mirror webcam like the original application.
        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        result = self.hands.process(rgb)

        label = "No hand"
        confidence = 0.0
        detected = False

        if result.multi_hand_landmarks:

            detected = True

            hand_landmarks = result.multi_hand_landmarks[0]

            # Draw MediaPipe landmarks.
            self.mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                self.mp_hands.HAND_CONNECTIONS,
                self.dot,
                self.line
            )

            features = self.to_features(
                hand_landmarks
            )

            if features is not None:

                prediction = self.model.predict(
                    features,
                    verbose=0
                )[0]

                class_index = int(
                    np.argmax(prediction)
                )

                confidence = float(
                    np.max(prediction)
                )

                if confidence >= confidence_threshold:
                    label = self.labels[class_index]
                else:
                    label = "Unknown"

        return frame, {
            "label": label,
            "confidence": confidence,
            "detected": detected
        }

    def close(self):
        if self.hands is not None:
            self.hands.close()
            self.hands = None