
from google import genai
from google.genai.errors import ServerError
import random
import os
import time

# Gemini API setup
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

# Different styles to make feedback sound natural
feedback_styles = [
    "Give a short, friendly instruction like a yoga teacher.",
    "Give a gentle correction with encouragement.",
    "Give a calm, supportive instruction focusing on alignment.",
    "Give direct, helpful feedback without unnecessary compliments.",
    "Give an encouraging correction that sounds conversational.",
    "Give a simple coaching tip using everyday language."
]


def generate_feedback(pose_name, correction, recent_messages=None):
    if client is None:
        raise RuntimeError("GEMINI_API_KEY is not set")
    recent_messages = recent_messages or []
    history = "\n".join(f"- {m}" for m in recent_messages[-8:]) or "None"
    style = random.choice(feedback_styles)

    prompt = f"""
    You are a friendly, experienced yoga instructor
    helping a beginner improve their posture.

    Current yoga pose: {pose_name}
    Detected posture correction: {correction}

    Feedback style: {style}
    Recent things already spoken:
    {history}

    Instructions:
    - Speak naturally like a real yoga instructor.
    - Keep your response between 10 and 30 words.
    - Focus only on the detected correction.
    - Do not invent additional posture problems.
    - Vary your sentence structure and wording.
    - Sometimes begin with encouragement.
    - Sometimes give the correction directly.
    - Avoid copying any recent messages or recycling their opening phrases.
    - Avoid unnecessary praise when only an error is known.
    - Give one actionable tip, not multiple commands.
    - Do not recommend painful movements.
    - Do not mention AI, cameras, or software.
    - Return only the spoken feedback.
    """

    for attempt in range(3):
        try:
            print(
                f"Contacting Gemini (attempt {attempt + 1}/3)...",
                flush=True
            )

            response = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )

            if response.text:
                return response.text.strip()

            print("Gemini returned an empty response.")
            return correction

        except ServerError as e:
            if e.code != 503:
                raise

            print("Gemini server is busy.", flush=True)

            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    print("Using backup feedback.")
    return correction


if __name__ == "__main__":
    print("Testing Gemini feedback...", flush=True)

    feedback = generate_feedback(
        "Tree Pose",
        "Raise your right arm higher."
    )

    print("Gemini Feedback:", feedback)
