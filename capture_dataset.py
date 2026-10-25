import cv2
import mediapipe as mp
import os
from datetime import datetime
import time

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

DOT = mp_drawing.DrawingSpec(
    color=(0, 0, 255),
    thickness=2,
    circle_radius=2
)

LINE = mp_drawing.DrawingSpec(
    color=(0, 0, 255),
    thickness=2
)


def main():

    sign = input("Enter ASL letter (A-Z): ").strip().upper()

    if len(sign) != 1 or not sign.isalpha():
        print("Please enter one letter only.")
        return

    save_dir = f"dataset/{sign}"
    os.makedirs(save_dir, exist_ok=True)

    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Could not open webcam.")
        return

    target = 200
    saved = 0
    autosave = True

    # Slow capture so we don't save hundreds of almost-identical frames
    capture_delay = 0.15
    last_save_time = 0

    with mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7
    ) as hands:

        while True:

            ok, frame = cap.read()

            if not ok:
                print("Could not read webcam.")
                break

            frame = cv2.flip(frame, 1)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            res = hands.process(rgb)

            crop = None
            x1 = y1 = x2 = y2 = 0

            if res.multi_hand_landmarks:

                h, w = frame.shape[:2]
                hl = res.multi_hand_landmarks[0]

                # Draw landmarks
                mp_drawing.draw_landmarks(
                    frame,
                    hl,
                    mp_hands.HAND_CONNECTIONS,
                    DOT,
                    LINE
                )

                # Find hand bounding box
                xs = [int(pt.x * w) for pt in hl.landmark]
                ys = [int(pt.y * h) for pt in hl.landmark]

                min_x = min(xs)
                max_x = max(xs)
                min_y = min(ys)
                max_y = max(ys)

                # Much larger padding
                padding_x = 100
                padding_y = 100

                x1 = max(0, min_x - padding_x)
                y1 = max(0, min_y - padding_y)
                x2 = min(w, max_x + padding_x)
                y2 = min(h, max_y + padding_y)

                crop = frame[y1:y2, x1:x2]

                # Draw bounding box
                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                # AUTOSAVE
                if autosave and saved < target:

                    current_time = time.time()

                    if current_time - last_save_time >= capture_delay:

                        raw = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                        raw_crop = raw[y1:y2, x1:x2]

                        if raw_crop.size > 0:

                            filename = os.path.join(
                                save_dir,
                                f"{sign}_{datetime.now().strftime('%H%M%S_%f')}.jpg"
                            )

                            cv2.imwrite(filename, raw_crop)

                            saved += 1
                            last_save_time = current_time

            # Display information
            cv2.putText(
                frame,
                f"Sign: {sign}   Saved: {saved}/{target}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                f"Autosave: {'ON' if autosave else 'OFF'}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )

            cv2.putText(
                frame,
                "A = toggle autosave | C = capture | Q = quit",
                (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 255),
                1
            )

            cv2.imshow("ASL Capture", frame)

            key = cv2.waitKey(1) & 0xFF

            if key == ord('a'):
                autosave = not autosave

            elif key == ord('c') and crop is not None:

                raw = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
                raw_crop = raw[y1:y2, x1:x2]

                if raw_crop.size > 0:

                    filename = os.path.join(
                        save_dir,
                        f"{sign}_{datetime.now().strftime('%H%M%S_%f')}.jpg"
                    )

                    cv2.imwrite(filename, raw_crop)
                    saved += 1

            elif key == ord('q'):
                break

            if saved >= target:
                print(f"\nFinished! Saved {saved} images for {sign}.")
                break

    cap.release()
    cv2.destroyAllWindows()

    print(f"Saved {saved} images for {sign}")


if __name__ == "__main__":
    main()