from flask import Flask, Response, jsonify, render_template, request

import cv2
import json
import sqlite3
import threading
import time
from datetime import datetime
from pathlib import Path

from core.inference import ASLInference
from core.stabilizer import LetterStabilizer
from core.suggest import (
    word_suggestions,
    next_letter_suggestions,
    sentence_suggestions,
)


# ==================================================
# APPLICATION AND LOCAL DATA
# ==================================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "history.db"
SETTINGS_PATH = DATA_DIR / "settings.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_SETTINGS = {
    "camera_index": 0,
    "confidence_threshold": 0.60,
    "required_frames": 8,
}

settings_lock = threading.Lock()


def load_settings_from_file():
    """Load persisted settings, falling back safely to defaults."""
    loaded = DEFAULT_SETTINGS.copy()

    try:
        if SETTINGS_PATH.exists():
            with SETTINGS_PATH.open("r", encoding="utf-8") as file:
                stored = json.load(file)

            if isinstance(stored, dict):
                camera_index = int(stored.get("camera_index", loaded["camera_index"]))
                confidence = float(
                    stored.get("confidence_threshold", loaded["confidence_threshold"])
                )
                required_frames = int(
                    stored.get("required_frames", loaded["required_frames"])
                )

                loaded["camera_index"] = min(2, max(0, camera_index))
                loaded["confidence_threshold"] = min(0.95, max(0.30, confidence))
                loaded["required_frames"] = min(20, max(3, required_frames))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        # A damaged settings file should not prevent the application from starting.
        pass

    return loaded


app_settings = load_settings_from_file()


def get_settings_snapshot():
    with settings_lock:
        return app_settings.copy()


def persist_settings(settings):
    """Write settings to disk using a temporary file to avoid partial writes."""
    temporary_path = SETTINGS_PATH.with_suffix(".tmp")

    with temporary_path.open("w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)

    temporary_path.replace(SETTINGS_PATH)


# ==================================================
# SQLITE HISTORY
# ==================================================


def get_db_connection():
    connection = sqlite3.connect(str(DB_PATH), timeout=10)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    with get_db_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recognized_text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                duration_seconds INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        connection.commit()


def save_history_record(text, duration_seconds=0):
    text = str(text).strip()
    if not text:
        return None

    created_at = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")

    with get_db_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO history (recognized_text, created_at, duration_seconds)
            VALUES (?, ?, ?)
            """,
            (text, created_at, max(0, int(duration_seconds))),
        )
        connection.commit()
        return cursor.lastrowid


def get_history_records():
    with get_db_connection() as connection:
        return connection.execute(
            """
            SELECT id, recognized_text, created_at, duration_seconds
            FROM history
            ORDER BY id DESC
            """
        ).fetchall()


init_database()


# ==================================================
# NAVIGATION
# ==================================================

NAV_ITEMS = [
    ("dashboard", "Dashboard", "/"),
    ("live", "Live Recognition", "/live"),
    ("learn", "Learn ASL", "/learn"),
    ("history", "History", "/history"),
    ("how_to_use", "How to Use", "/how-to-use"),
    ("about", "About", "/about"),
    ("settings", "Settings", "/settings"),
]


def page_context(active):
    return {
        "nav": NAV_ITEMS,
        "active": active,
        "theme": "dark",
    }


# ==================================================
# AI MODEL AND RECOGNITION STATE
# ==================================================

inference = ASLInference()

initial_settings = get_settings_snapshot()
stabilizer = LetterStabilizer(
    required_frames=initial_settings["required_frames"]
)

recognition_state = {
    "label": "No hand",
    "confidence": 0.0,
    "detected": False,
    "sentence": "",
    "session_started_at": None,
}

state_lock = threading.Lock()


# ==================================================
# WEBCAM LIFECYCLE
# ==================================================

camera = None
camera_lock = threading.Lock()
camera_enabled = False
camera_generation = 0


def camera_stream_is_current(generation):
    """Return whether a stream still owns the active camera session."""
    with camera_lock:
        return camera_enabled and generation == camera_generation


def read_camera_frame(generation):
    """Read a frame only for the currently enabled camera session."""
    global camera
    camera_settings = get_settings_snapshot()

    with camera_lock:
        if not camera_enabled or generation != camera_generation:
            return False, None

        if camera is None or not camera.isOpened():
            if camera is not None:
                try:
                    camera.release()
                except Exception:
                    pass
            camera = cv2.VideoCapture(camera_settings["camera_index"])

        if camera is None or not camera.isOpened():
            return False, None

        try:
            return camera.read()
        except cv2.error:
            return False, None


def reset_camera_device():
    """Release the device; an enabled stream may reopen the selected camera."""
    global camera

    with camera_lock:
        if camera is not None:
            try:
                camera.release()
            except Exception:
                pass
            camera = None


def stop_camera_device(expected_generation=None):
    """Disable streaming and release OpenCV's camera handle immediately.

    expected_generation prevents an old, disconnected stream from stopping
    a newer camera session that has already been started.
    """
    global camera, camera_enabled, camera_generation

    with camera_lock:
        if (
            expected_generation is not None
            and expected_generation != camera_generation
        ):
            return False

        camera_enabled = False
        camera_generation += 1
        old_camera = camera
        camera = None

        if old_camera is not None:
            try:
                old_camera.release()
            except Exception:
                pass

    return True


def start_camera_device():
    """Enable a new camera session and verify that a frame can be read."""
    global camera, camera_enabled, camera_generation

    with camera_lock:
        if camera_enabled and camera is not None and camera.isOpened():
            generation = camera_generation
        else:
            if camera is not None:
                try:
                    camera.release()
                except Exception:
                    pass
            camera = None
            camera_generation += 1
            camera_enabled = True
            generation = camera_generation

    # Camera backends may need a brief moment after opening before a frame arrives.
    for _ in range(5):
        success, frame = read_camera_frame(generation)
        if success and frame is not None:
            return generation
        if not camera_stream_is_current(generation):
            break
        time.sleep(0.10)

    stop_camera_device(expected_generation=generation)
    return None


@app.before_request
def release_camera_when_leaving_live_page():
    """Release the webcam when navigating to any non-live page.

    This server-side safety net complements the Live page's pagehide handler,
    so navigation still stops the camera if the browser unload beacon is missed.
    """
    non_live_page_endpoints = {
        "dashboard", "learn", "history", "how_to_use", "about", "settings"
    }
    if request.endpoint in non_live_page_endpoints:
        stop_camera_device()


# ==================================================
# PROCESS WEBCAM FRAMES
# ==================================================


def generate_frames(generation):
    """Stream frames only while the owning camera session remains enabled."""
    try:
        while camera_stream_is_current(generation):
            success, frame = read_camera_frame(generation)

            if not success or frame is None:
                if not camera_stream_is_current(generation):
                    break
                time.sleep(0.15)
                continue

            current_settings = get_settings_snapshot()

            # Existing MediaPipe + TensorFlow inference pipeline.
            processed_frame, result = inference.process_frame(
                frame,
                confidence_threshold=current_settings["confidence_threshold"],
            )

            label = result["label"]
            confidence = result["confidence"]
            detected = result["detected"]

            # Apply the user's current stabilisation setting.
            stabilizer.required_frames = current_settings["required_frames"]
            accepted_letter = stabilizer.update(label, confidence)

            if accepted_letter:
                with state_lock:
                    if not recognition_state["sentence"]:
                        recognition_state["session_started_at"] = time.time()
                    recognition_state["sentence"] += accepted_letter

            with state_lock:
                recognition_state["label"] = label
                recognition_state["confidence"] = confidence
                recognition_state["detected"] = detected
                current_sentence = recognition_state["sentence"]

            cv2.putText(
                processed_frame,
                f"Prediction: {label}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.0,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                processed_frame,
                f"Confidence: {confidence * 100:.1f}%",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2,
            )

            cv2.putText(
                processed_frame,
                f"Text: {current_sentence}",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2,
            )

            encoded, buffer = cv2.imencode(".jpg", processed_frame)
            if not encoded:
                continue

            # Don't deliver another frame after the camera has been stopped.
            if not camera_stream_is_current(generation):
                break

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n"
                + buffer.tobytes()
                + b"\r\n"
            )
    finally:
        # If a browser drops the stream without calling the stop API, release
        # the camera. Generation check avoids stopping a newer session.
        stop_camera_device(expected_generation=generation)


# ==================================================
# DASHBOARD
# ==================================================

@app.route("/")
def dashboard():
    return render_template("dashboard.html", **page_context("dashboard"))


# ==================================================
# LIVE RECOGNITION
# ==================================================

@app.route("/live")
def live():
    return render_template("live.html", **page_context("live"))


@app.route("/video_feed")
def video_feed():
    with camera_lock:
        if not camera_enabled:
            return jsonify({"success": False, "error": "Camera is off."}), 409
        generation = camera_generation

    return Response(
        generate_frames(generation),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={"Cache-Control": "no-store, no-cache, must-revalidate, max-age=0"},
    )


@app.route("/api/camera/start", methods=["POST"])
def api_camera_start():
    generation = start_camera_device()

    if generation is None:
        with state_lock:
            recognition_state["label"] = "Camera unavailable"
            recognition_state["confidence"] = 0.0
            recognition_state["detected"] = False
        return jsonify({
            "success": False,
            "error": "Could not open the selected camera. Check camera permissions and make sure another application is not using it.",
        }), 503

    with state_lock:
        recognition_state["label"] = "No hand"
        recognition_state["confidence"] = 0.0
        recognition_state["detected"] = False

    return jsonify({"success": True, "enabled": True})


@app.route("/api/camera/stop", methods=["POST"])
def api_camera_stop():
    stop_camera_device()
    stabilizer.reset()

    with state_lock:
        recognition_state["label"] = "Camera off"
        recognition_state["confidence"] = 0.0
        recognition_state["detected"] = False

    return jsonify({"success": True, "enabled": False})


@app.route("/api/camera/status", methods=["GET"])
def api_camera_status():
    with camera_lock:
        enabled = camera_enabled
        opened = camera is not None and camera.isOpened()

    return jsonify({"enabled": enabled, "camera_open": opened})


# ==================================================
# PREDICTION API
# ==================================================

@app.route("/api/prediction")
def prediction():
    with state_lock:
        text = recognition_state["sentence"]
        response_data = {
            "label": recognition_state["label"],
            "confidence": recognition_state["confidence"],
            "detected": recognition_state["detected"],
            "sentence": text,
            "word_suggestions": word_suggestions(text),
            "next_letter_suggestions": next_letter_suggestions(text),
            "sentence_suggestions": sentence_suggestions(text),
        }

    return jsonify(response_data)


# ==================================================
# USE WORD SUGGESTION
# ==================================================

@app.route("/api/use-word", methods=["POST"])
def use_word():
    data = request.get_json(silent=True) or {}
    word = str(data.get("word", "")).strip().upper()

    if not word:
        return jsonify({"success": False, "error": "No word supplied."}), 400

    with state_lock:
        parts = recognition_state["sentence"].split(" ")
        if parts:
            parts[-1] = word
        updated_text = " ".join(parts)
        recognition_state["sentence"] = updated_text

        if updated_text and not recognition_state["session_started_at"]:
            recognition_state["session_started_at"] = time.time()

    stabilizer.reset()
    return jsonify({"success": True, "sentence": updated_text})


# ==================================================
# USE SENTENCE SUGGESTION
# ==================================================

@app.route("/api/use-sentence", methods=["POST"])
def use_sentence():
    data = request.get_json(silent=True) or {}
    sentence = str(data.get("sentence", "")).strip()

    if not sentence:
        return jsonify({"success": False, "error": "No sentence supplied."}), 400

    with state_lock:
        recognition_state["sentence"] = sentence
        if not recognition_state["session_started_at"]:
            recognition_state["session_started_at"] = time.time()

    stabilizer.reset()
    return jsonify({"success": True, "sentence": sentence})


# ==================================================
# CLEAR TEXT / BACKSPACE / SPACE
# ==================================================

@app.route("/api/clear", methods=["POST"])
def clear_text():
    with state_lock:
        recognition_state["sentence"] = ""
        recognition_state["session_started_at"] = None

    stabilizer.reset()
    return jsonify({"success": True})


@app.route("/api/backspace", methods=["POST"])
def backspace():
    with state_lock:
        updated_text = recognition_state["sentence"][:-1]
        recognition_state["sentence"] = updated_text
        if not updated_text:
            recognition_state["session_started_at"] = None

    stabilizer.reset()
    return jsonify({"success": True})


@app.route("/api/space", methods=["POST"])
def add_space():
    with state_lock:
        text = recognition_state["sentence"]
        if text and not text.endswith(" "):
            recognition_state["sentence"] += " "

    stabilizer.reset()
    return jsonify({"success": True})


# ==================================================
# LEARN ASL
# ==================================================

@app.route("/learn")
def learn():
    return render_template("learn.html", **page_context("learn"))


# ==================================================
# HISTORY PAGE AND APIS
# ==================================================

@app.route("/history")
def history():
    records = get_history_records()
    total_characters = sum(len(record["recognized_text"]) for record in records)

    return render_template(
        "history.html",
        **page_context("history"),
        records=records,
        total_sessions=len(records),
        total_characters=total_characters,
    )


@app.route("/api/history/save", methods=["POST"])
def save_current_history():
    with state_lock:
        text = recognition_state["sentence"].strip()
        started_at = recognition_state["session_started_at"]
        duration = (
            int(time.time() - started_at)
            if started_at is not None and text
            else 0
        )

    if not text:
        return jsonify({
            "success": False,
            "error": "There is no recognized text to save.",
        }), 400

    record_id = save_history_record(text, duration)

    return jsonify({
        "success": True,
        "message": "Recognition text saved to history.",
        "record_id": record_id,
    })


@app.route("/api/history/<int:record_id>/delete", methods=["POST"])
def delete_history_record(record_id):
    with get_db_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM history WHERE id = ?",
            (record_id,),
        )
        connection.commit()
        deleted = cursor.rowcount > 0

    if not deleted:
        return jsonify({"success": False, "error": "History record not found."}), 404

    return jsonify({"success": True, "message": "History record deleted."})


@app.route("/api/history/clear", methods=["POST"])
def clear_history():
    with get_db_connection() as connection:
        connection.execute("DELETE FROM history")
        connection.commit()

    return jsonify({"success": True, "message": "History cleared successfully."})


# ==================================================
# SETTINGS PAGE AND APIs
# ==================================================

@app.route("/settings")
def settings():
    return render_template("settings.html", **page_context("settings"))


@app.route("/api/settings", methods=["GET"])
def get_settings():
    return jsonify(get_settings_snapshot())


@app.route("/api/settings", methods=["POST"])
def update_settings():
    data = request.get_json(silent=True) or {}

    try:
        camera_index_value = int(data.get("camera_index", 0))
        confidence_value = float(data.get("confidence_threshold", 0.60))
        frames_value = int(data.get("required_frames", 8))
    except (TypeError, ValueError):
        return jsonify({
            "success": False,
            "error": "Settings values must be valid numbers.",
        }), 400

    if camera_index_value not in (0, 1, 2):
        return jsonify({
            "success": False,
            "error": "Camera index must be 0, 1, or 2.",
        }), 400

    if not 0.30 <= confidence_value <= 0.95:
        return jsonify({
            "success": False,
            "error": "Confidence threshold must be between 30% and 95%.",
        }), 400

    if not 3 <= frames_value <= 20:
        return jsonify({
            "success": False,
            "error": "Stable frames must be between 3 and 20.",
        }), 400

    new_settings = {
        "camera_index": camera_index_value,
        "confidence_threshold": confidence_value,
        "required_frames": frames_value,
    }

    try:
        persist_settings(new_settings)
    except OSError:
        return jsonify({
            "success": False,
            "error": "Could not save settings to data/settings.json. Check folder permissions.",
        }), 500

    with settings_lock:
        app_settings.update(new_settings)

    # Reset stabilizer so its next prediction uses a clean sequence.
    stabilizer.required_frames = new_settings["required_frames"]
    stabilizer.reset()

    # Release the active device; the next frame will open the selected camera.
    reset_camera_device()

    return jsonify({
        "success": True,
        "message": "Settings saved successfully.",
        "settings": new_settings,
    })


# ==================================================
# HOW TO USE
# ==================================================

@app.route("/how-to-use")
def how_to_use():
    return render_template("how_to_use.html", **page_context("how_to_use"))


# ==================================================
# ABOUT
# ==================================================

@app.route("/about")
def about():
    return render_template("about.html", **page_context("about"))


# ==================================================
# START APPLICATION
# ==================================================

if __name__ == "__main__":
    print()
    print("Loading ASL AI model...")

    try:
        inference.load()
        print("ASL AI model loaded successfully.")
        print(f"Labels: {inference.labels}")
    except Exception as error:
        print("ERROR loading ASL AI model:")
        print(error)

    print()
    print("Starting ASL Studio...")
    print("Open http://127.0.0.1:5000")
    print()

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True,
    )
