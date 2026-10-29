<div align="center">

# 🖐️ ASL Studio

### AI-BASED SIGN LANGUAGE RECOGNITION SYSTEM USING DEEP LEARNING

**Bridging the communication gap through AI-powered sign language recognition.**

<p>
  <img src="https://img.shields.io/badge/Project-ASL%20Studio-blueviolet?style=for-the-badge" alt="Project" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/OpenCV-Computer%20Vision-green?style=for-the-badge&logo=opencv" alt="OpenCV" />
  <img src="https://img.shields.io/badge/MediaPipe-Hand%20Tracking-orange?style=for-the-badge" alt="MediaPipe" />
  <img src="https://img.shields.io/badge/TensorFlow-Deep%20Learning-FF6F00?style=for-the-badge&logo=tensorflow" alt="TensorFlow" />
  <img src="https://img.shields.io/badge/Interface-Flask%20Web%20App-red?style=for-the-badge&logo=flask" alt="Flask" />
</p>

</div>

---

## 📌 About the Project

**ASL Studio** is an AI-powered web application developed to recognize American Sign Language (ASL) hand gestures in real time using computer vision and deep learning.

The system uses **MediaPipe Hands** to detect and extract hand landmarks from a live webcam feed. These landmarks are processed by a trained machine learning model to recognize hand gestures and convert them into readable text.

The application also provides text-to-speech functionality, sentence construction, word suggestions, and interactive ASL learning features through a user-friendly web interface.

The project aims to make communication more accessible by providing a platform for learning and recognizing ASL gestures.

## 🎯 Objectives

* Develop a real-time American Sign Language recognition system.
* Recognize hand gestures using computer vision and deep learning.
* Convert recognized signs into text.
* Provide speech output using text-to-speech functionality.
* Support sentence construction from recognized letters.
* Suggest possible words and subsequent letters to improve communication.
* Provide an interactive platform for learning and practicing ASL.
* Build a responsive web interface for convenient access to the system.

---

## ✨ Features

| Feature                   | Description                                                                     |
| ------------------------- | ------------------------------------------------------------------------------- |
| 🎥 Live Sign Recognition  | Recognizes ASL hand gestures through a webcam in real time.                     |
| ✋ Hand Landmark Detection | Uses MediaPipe to identify and track 21 hand landmarks.                         |
| 🔤 Alphabet Recognition   | Recognizes supported ASL alphabet gestures using a trained model.               |
| 📝 Sentence Builder       | Combines recognized letters into text.                                          |
| 💡 Word Suggestions       | Provides possible word suggestions based on the entered letters.                |
| 🔊 Text-to-Speech         | Converts generated text into speech.                                            |
| 📚 Learn ASL              | Provides an interactive interface for learning ASL signs.                       |
| 🎯 Sign Practice          | Allows users to practice individual signs using the live recognition interface. |
| 📊 Dashboard              | Provides a central interface for navigating the application's features.         |
| 🕘 Recognition History    | Provides access to the application's supported recognition history features.    |
| 🎨 Theme Support          | Supports light and dark themes for a more comfortable user experience.          |
| 📖 How to Use             | Provides instructions to help users understand and operate the application.     |

---

## 🛠️ Technology Stack

### Programming Language

* Python

### Computer Vision

* OpenCV
* MediaPipe Hands

### Machine Learning

* TensorFlow
* Keras
* Multi-Layer Perceptron (MLP)
* NumPy
* Scikit-learn

### Web Application

* Flask
* HTML5
* CSS3
* JavaScript

### Development Tools

* Visual Studio Code
* Git
* GitHub

---

## ⚙️ System Architecture

The system follows a pipeline that processes webcam input and converts recognized hand gestures into meaningful text and speech.

```text
       Webcam Input
            |
            v
      OpenCV Video Feed
            |
            v
   MediaPipe Hand Detection
            |
            v
   Hand Landmark Extraction
            |
            v
    Landmark Preprocessing
            |
            v
     Trained MLP Model
            |
            v
     Gesture Recognition
            |
            v
      Recognized Letters
            |
            v
      Sentence Builder
            |
            v
       Word Suggestions
            |
            v
     Text-to-Speech Output
```

The Flask application provides the web interface through which users can access the supported recognition, learning, and text-generation features.

---

## 🧠 How It Works

### 1. Webcam Input

The application accesses the webcam and captures video frames using OpenCV.

### 2. Hand Detection

MediaPipe Hands identifies the user's hand and detects its 21 landmarks.

### 3. Feature Extraction

The system extracts numerical landmark coordinates from the detected hand. The landmark features are passed to the trained recognition model.

### 4. Gesture Classification

The trained MLP model processes the extracted features and predicts the corresponding sign from its supported classes.

### 5. Text Generation

The predicted letters are added to the text output, allowing users to construct words and sentences.

### 6. Word Suggestions

The application provides word or next-letter suggestions to help users complete their intended words.

### 7. Speech Output

The text-to-speech feature converts supported text output into audible speech.

### 8. Web Interface

The Flask-based interface connects the recognition functionality with the application's dashboard, learning pages, and other supported features.

---

## 📂 Project Structure

The project contains the following main files and directories. The exact structure may vary depending on your current version.

```text
ASL-Studio/
│
├── app.py
├── predict_asl_live.py
├── capture_dataset.py
├── train_asl_landmarks.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── base.html
│   └── ...
│
├── static/
│   ├── css/
│   │   └── app.css
│   └── ...
│
├── model/
│   ├── asl_landmarks_mlp.h5
│   └── labels.txt
│
├── dataset/
│   └── ...
│
└── venv/
```

**Note:** This is a representative structure based on the project's known files. Keep your actual filenames and folder structure unchanged if they differ from this example.

---

## 🚀 Installation and Setup

### Prerequisites

Ensure the following are installed on your system:

* Python 3.10 or another Python version compatible with your project's dependencies.
* Git.
* A webcam.
* A modern web browser.

### 1. Clone the Repository

Replace the example repository address with your actual GitHub repository URL.

```bash
https://github.com/waqqazz/asl-studio
```

Navigate to the project directory:

```bash
cd ASL-Studio
```

### 2. Create a Virtual Environment

**Windows:**

```bash
py -3.10 -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv venv
```

Activate it:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

**Important:** Use the Python version and dependency versions supported by your existing project. TensorFlow and MediaPipe compatibility can vary between Python versions and operating systems.

### 4. Verify the Model Files

Check that the trained model and its label file are available in the expected `model/` directory:

```text
model/
├── asl_landmarks_mlp.h5
└── labels.txt
```

If these files are required by your application, ensure they are available before starting recognition.

### 5. Run the Application

Start the Flask application using the command appropriate for your project:

```bash
python app.py
```

Open the local address displayed in the terminal in your browser. For example, if Flask reports that it is running at `http://127.0.0.1:5000`, open that address.

**Note:** The correct startup command and local address depend on the configuration in your `app.py` file.

---

## 📚 Learning and Practicing ASL

The Learn ASL section helps users explore the supported alphabet signs and practice individual gestures.

The learning workflow is:

1. Open the Learn ASL page.
2. Select a letter to view its sign information.
3. Study the hand position and instructions.
4. Select the practice option, if available.
5. Use the live recognition interface to practice the selected sign.

Letters involving movement, such as **J and Z**, may require additional attention because their gestures involve motion rather than a single static hand position.

---

## 📊 Model Information

The recognition system uses a trained **Multi-Layer Perceptron (MLP)** model to classify hand gestures from extracted landmark features.

| Component            | Description                           |
| -------------------- | ------------------------------------- |
| Input                | Webcam video frames                   |
| Hand Detection       | MediaPipe Hands                       |
| Feature Extraction   | Hand landmark coordinates             |
| Classification Model | MLP neural network                    |
| Model Format         | H5                                    |
| Model File           | `asl_landmarks_mlp.h5`                |
| Label File           | `labels.txt`                          |
| Output               | Predicted sign and corresponding text |

The recognition system's performance can vary with lighting, hand positioning, camera quality, and the similarity between gestures.

Actual accuracy figures should be reported using the results measured during model evaluation and testing.

---

## ⚠️ Limitations

* Recognition performance depends on lighting conditions and webcam quality.
* Hand positioning and distance from the camera can affect landmark detection.
* Similar hand gestures may be difficult to distinguish.
* The system recognizes the classes represented by its trained model and is not a universal recognizer for every sign language.
* Dynamic gestures may require motion-aware recognition for reliable classification.
* Word suggestions assist text construction but do not guarantee correct interpretation of the user's intended sentence.

---

## 🔮 Future Improvements

Possible areas for future development include:

* Expanding the recognition dataset.
* Improving recognition across different lighting conditions and users.
* Supporting dynamic gestures and continuous sign sequences.
* Expanding vocabulary and sentence-level interpretation.
* Improving word prediction using language models.
* Supporting additional sign languages.
* Improving accessibility and interface responsiveness.
* Evaluating the model using standardized performance metrics.

---

## 👨‍💻 Project Developer

**Mohammed Waqqas Karani**

Computer Science and Engineering
Mysore College of Engineering and Management, Mysore

**Project Title:** AI-BASED SIGN LANGUAGE RECOGNITION SYSTEM USING DEEP LEARNING

---

## 🙌 Acknowledgements

This project uses open-source technologies and tools, including:

* OpenCV for computer vision.
* MediaPipe for hand landmark detection.
* TensorFlow and Keras for machine learning.
* Flask for web application development.

Thanks to the developers and communities behind these technologies for making their tools available.

---

<div align="center">

### 🖐️ ASL Studio

**Making communication more accessible through technology.**

</div>
