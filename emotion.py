import streamlit as st
from deepface import DeepFace
import numpy as np
import cv2
import matplotlib.pyplot as plt
from PIL import Image
import os
import tempfile
import pandas as pd

# -----------------------------
# Utility Functions
# -----------------------------
def analyze_emotion(image):
    """Analyze emotions from an image using DeepFace."""
    try:
        analysis = DeepFace.analyze(image, actions=['emotion'], enforce_detection=False)
        return analysis[0]['emotion']
    except Exception as e:
        st.error(f"Error analyzing image: {e}")
        return None


def display_emotions(emotions: dict):
    """Show detected emotions with bar chart."""
    if emotions:
        detected_emotion = max(emotions, key=emotions.get)
        st.success(f"**Dominant Emotion:** {detected_emotion}")

        # Plot probabilities
        fig, ax = plt.subplots()
        ax.bar(emotions.keys(), emotions.values(), color="skyblue")
        ax.set_title("Emotion Probabilities")
        ax.set_ylabel("Confidence (%)")
        st.pyplot(fig)

        # Option to download results
        df = pd.DataFrame(list(emotions.items()), columns=["Emotion", "Confidence"])
        st.download_button("📥 Download Results", df.to_csv(index=False), "emotions.csv", "text/csv")
    else:
        st.warning("No emotions detected.")


# -----------------------------
# Streamlit App
# -----------------------------
st.set_page_config(page_title="Emotion Recognition App", page_icon="😊", layout="wide")

st.title("😊 Emotion Recognition App")
st.markdown("Detect emotions from **images, videos, or webcam** using Deep Learning (DeepFace).")

# Sidebar
st.sidebar.title("Options")
input_type = st.sidebar.radio("Select Input Type", ("Image", "Video", "Webcam"))

# -----------------------------
# Image Analysis
# -----------------------------
if input_type == "Image":
    uploaded_image = st.file_uploader("Upload an Image", type=['jpg', 'png', 'jpeg'])
    if uploaded_image:
        image = Image.open(uploaded_image)
        st.image(image, caption="Uploaded Image", use_column_width=True)

        emotions = analyze_emotion(np.array(image))
        display_emotions(emotions)

# -----------------------------
# Video Analysis
# -----------------------------
elif input_type == "Video":
    uploaded_video = st.file_uploader("Upload a Video", type=['mp4', 'avi', 'mov'])
    frame_rate = st.sidebar.slider("Frame Rate (analyze every Nth frame)", 10, 100, 50)

    if uploaded_video:
        with tempfile.NamedTemporaryFile(delete=False) as temp_video:
            temp_video.write(uploaded_video.read())
            temp_video_path = temp_video.name

        st.video(temp_video_path)
        captures = cv2.VideoCapture(temp_video_path)
        stframe = st.empty()

        frame_count = 0
        while captures.isOpened():
            ret, frame = captures.read()
            if not ret:
                break
            frame_count += 1

            if frame_count % frame_rate == 0:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                emotions = analyze_emotion(frame_rgb)

                if emotions:
                    detected_emotion = max(emotions, key=emotions.get)
                    cv2.putText(frame, detected_emotion, (10, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                else:
                    cv2.putText(frame, "No Emotion", (10, 40),
                                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

                stframe.image(frame, channels="BGR", use_column_width=True)

        captures.release()
        os.remove(temp_video_path)

# -----------------------------
# Webcam Analysis
# -----------------------------
elif input_type == "Webcam":
    st.info("Click 'Start' to use your webcam.")
    run = st.checkbox("Start Webcam")

    if run:
        cam = cv2.VideoCapture(0)
        stframe = st.empty()

        while run:
            ret, frame = cam.read()
            if not ret:
                st.error("Failed to capture frame.")
                break

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            emotions = analyze_emotion(frame_rgb)

            if emotions:
                detected_emotion = max(emotions, key=emotions.get)
                cv2.putText(frame, detected_emotion, (10, 40),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            stframe.image(frame, channels="BGR", use_column_width=True)

        cam.release()
