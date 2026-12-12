# YogAI: Your Futuristic Yoga Instructor

### ECE 480 Senior Design Project | Michigan State University | Team 9

YogAI is a robotic yoga assistant designed to help users improve their yoga posture through real-time pose detection and verbal feedback. The system combines computer vision, machine learning, wireless robot movement, and text-to-speech technology to create an interactive yoga experience.

The robot can be repositioned using a wireless controller, allowing users to adjust the camera's viewing angle while performing different yoga poses.

## Project Overview

YogAI consists of two main subsystems:

**1. Robot Movement Control**

A mobile robotic platform uses an Arduino Uno and two DC motors for movement. A Radiolink wireless controller allows the user to maneuver the robot and adjust its position for better camera visibility.

**2. Yoga Pose Detection and Feedback**

A camera captures the user's movements and sends the video to a laptop running Python-based posture detection software. The system analyzes body landmarks, identifies yoga poses, evaluates alignment, and provides corrective verbal instructions.

## Key Features

- Real-time yoga pose detection using MediaPipe and OpenCV
- Posture analysis based on body landmarks and joint angles
- Machine learning-based pose classification
- Personalized verbal feedback using Microsoft Edge Text-to-Speech
- Varied coaching instructions to reduce repetitive feedback
- Progress-based feedback that recognizes posture improvements
- Wireless robot movement controlled by an RC transmitter
- Automatic generation of detailed yoga session reports

## Supported Yoga Poses

The system supports four yoga poses:

1. Downward-Facing Dog (Adho Mukha Svanasana)
2. Plank Pose (Phalakasana)
3. Goddess Pose (Utkata Konasana)
4. Tree Pose (Vrikshasana)

## Hardware Components

- Arduino Uno microcontroller
- Two DC motors
- Radiolink wireless transmitter and receiver
- FPV camera and wireless video transmission system
- USB video capture device
- Laptop for posture detection and feedback processing
- Mobile robotic platform

** Caution of touching transmitter for camera when system is powered, it gets very hot!

## Software and Technologies

The software is developed primarily in Python using:

- **OpenCV:** Captures and processes live video
- **MediaPipe:** Identifies human body landmarks
- **NumPy:** Performs numerical calculations
- **Machine Learning:** Classifies yoga poses using trained models
- **Edge TTS:** Generates natural-sounding verbal feedback
- **Python:** Integrates pose detection, correction logic, audio feedback, and session reporting

## System Operation

1. The user positions the robot using the wireless RC controller.
2. The camera captures live video of the user performing a yoga pose.
3. The video is processed on a laptop using OpenCV and MediaPipe.
4. Body landmarks and joint angles are analyzed to classify the pose.
5. The system identifies posture errors and generates corrective feedback.
6. Edge TTS converts the feedback into spoken instructions.
7. The system monitors posture improvements and adjusts feedback accordingly.
8. At the end of the session, a detailed performance report is generated.

## Project Files

| File | Description |
|---|---|
| `live_detection.py` | Main program for live pose detection and feedback |
| `recommendations.py` | Generates posture correction recommendations |
| `calc_angles.py` | Calculates body joint angles |
| `landmarks.py` | Processes body landmark information |
| `detailreport.py` | Generates detailed yoga session reports |
| `models/` | Contains trained pose classification models |
| `poses_dataset/` | Contains yoga pose datasets |
| `requirements-mac.txt` | Python dependencies for macOS |

## Running the Software

### 1. Clone the repository

```bash
git clone <https://github.com/vasilev3-star/YogAI-Yoga-Posture-Detection-and-Correction>
cd <README.md>
```

### 2. Create a Python virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements-mac.txt
```

### 4. Start the program

```bash
python -u live_detection.py
```

Ensure that a compatible camera is connected and accessible to the program.

## Engineering Challenges

Several challenges were encountered throughout development:

- Integrating independent robot movement and posture detection subsystems
- Establishing reliable camera input and video capture
- Improving pose detection consistency under different viewing angles
- Reducing delays associated with AI-generated verbal feedback
- Preventing repetitive or excessive coaching instructions
- Implementing responsive, natural-sounding text-to-speech feedback
- Integrating session reporting with the live detection program

The initial feedback implementation experimented with Google's Gemini API. However, API delays and inconsistent availability affected real-time performance. The system was subsequently updated to use locally selected feedback messages with Edge TTS for speech generation.

## Future Improvements

Potential improvements include:

- Supporting additional yoga poses
- Improving recognition accuracy under different camera angles
- Developing a dedicated graphical user interface
- Adding automated camera positioning
- Expanding session reporting and performance analysis

## Team and Acknowledgments

Developed by Team 9 as part of ECE 480 Senior Design at Michigan State University.

**Project Sponsor:** D-Cypher Lab

## License

This project is distributed under the MIT License. See the `LICENSE` file for details.
