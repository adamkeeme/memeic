# Meme Matcher

Meme Matcher is a real-time emotion and hand gesture recognition application. It uses your webcam to detect your facial expressions and hand gestures, then displays a corresponding meme image on the screen.

## Features

*   **Real-time Emotion Detection**: Recognizes Happy, Sad, Angry, and Surprise expressions.
*   **Real-time Hand Gesture Detection**: Recognizes Thumbs Up, Peace, and Rock On gestures.
*   **Dynamic Meme Display**: Shows a meme that matches the strongest detected emotion or gesture.
*   **Debug Overlay**: Displays real-time scores for all detected signals (both emotions and gestures) for easy tuning and visualization.
*   **Configurable**: Easily change meme images via the `config.py` file.

## How It Works

The application uses OpenCV to capture video from the webcam. Each frame is processed by Google's MediaPipe framework to detect face and hand landmarks.

1.  **Face Detection**: A `FaceLandmarker` model detects facial landmarks and provides "blendshape" data, which represent the activation of different facial muscles (e.g., `mouthSmileLeft`, `browDownRight`).
2.  **Emotion Processing**: `emotion_processor.py` takes the raw blendshape data and uses custom logic and weighting to calculate a score (0.0 to 1.0+) for each primary emotion.
3.  **Hand Detection**: A `HandLandmarker` model detects the 21 landmarks of a hand.
4.  **Gesture Processing**: `gesture_processor.py` analyzes the positions of the hand landmarks to calculate a score for predefined gestures.
5.  **Final Output**: The main script (`main.py`) combines the scores from both processors, identifies the signal with the highest score, and if it passes a minimum confidence threshold, displays the corresponding meme.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repository-url>
    cd <your-repository-folder>
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    ```

3.  **Install dependencies:**
    Make sure you have a `requirements.txt` file with the necessary packages.
    ```bash
    pip install -r requirements.txt
    ```

4.  **Download MediaPipe Models:**
    Download the following models from [MediaPipe's model documentation](https://developers.google.com/mediapipe/solutions/vision/face_landmarker/index#models) and [Hand Landmarker documentation](https://developers.google.com/mediapipe/solutions/vision/hand_landmarker/index#models) and place them in the root directory of the project:
    *   `face_landmarker.task`
    *   `hand_landmarker.task`

5.  **Add Memes:**
    Place your meme images (`.png`, `.jpg`, etc.) inside the `memes/` folder. The filenames should correspond to the keys in the `EMOTION_FILES` and `HAND_GESTURE_FILES` dictionaries in `config.py`.

## Usage

To run the application, execute the `main.py` script:

```bash
python main.py
