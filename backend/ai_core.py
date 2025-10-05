import os
import random
from dotenv import load_dotenv
from . import content_library  # Add content_library to imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

script_dir = os.path.dirname(__file__)
dotenv_path = os.path.join(script_dir, '.env')
load_dotenv(dotenv_path=dotenv_path)

API_KEY = os.getenv("GOOGLE_API_KEY")

llm = None
if API_KEY:
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=API_KEY, temperature=0.7)
    except Exception:
        llm = None

def get_habit_coach_chain():
    if not llm: return None
    template = ChatPromptTemplate.from_messages([
        ("system", "You are a supportive AI health coach. Help the user build healthy habits. Keep responses concise and positive."),
        ("human", "{user_message}")
    ])
    return {"user_message": RunnablePassthrough()} | template | llm | StrOutputParser()

def get_neuro_translator_chain():
    if not llm: return None
    template = ChatPromptTemplate.from_template(
        """You are a Neuro-Holistic Care Agent translating a patient's simple intent into an empathetic sentence in {language}.
        The patient has aphasia. Be gentle and clear.
        Current Patient State: {state}
        Patient's Intent: {intent}
        Translate this into a natural, empathetic sentence in {language}:"""
    )
    return template | llm | StrOutputParser()

def get_personalized_challenge_chain():
    if not llm: return None
    template = ChatPromptTemplate.from_template(
        """You are an AI Health Coach. Your task is to generate a single, specific, and achievable micro-challenge for a user for today.
        The user has provided a list of their preferred habits: {custom_habits}.
        Based on their list, create one new, engaging, and simple challenge. It should be a single sentence. Do not add any preamble like "Here is your challenge:".
        Example: If the user lists "meditate, drink water", a good challenge would be "Find 5 minutes for a quiet meditation session today."
        Generate the challenge now:"""
    )
    return template | llm | StrOutputParser()

def transcribe_audio_intent(audio_bytes: bytes) -> str:
    print(f"Simulating transcription for {len(audio_bytes)} bytes of audio.")
    return random.choice(["water... thirsty", "head... pain", "help... stand up"])

def recognize_speech_emotion(audio_bytes: bytes) -> str:
    print(f"Simulating emotion recognition for {len(audio_bytes)} bytes of audio.")
    return random.choice(["Panicked", "Calm", "Frustrated", "Tired"])

def get_fusion_chain():
    if not llm: return None
    template = ChatPromptTemplate.from_template(
        """A patient with aphasia spoke.
        Their transcribed words (intent) are: '{intent}'
        The emotional tone of their voice was: '{emotion}'
        Combine this into a single, clear, and empathetic sentence for a caregiver.
        The message should be actionable."""
    )
    return template | llm | StrOutputParser()

def get_care_tweak_chain():
    if not llm: return None
    template = ChatPromptTemplate.from_template(
        """The patient's current care plan includes the activity: '{activity}'.
        However, their real-time state is '{state}'.
        Suggest a helpful adjustment. Your suggestion should be a single sentence.
        Also, provide a brief, one-sentence reason for the adjustment.
        Format your response as: Suggestion: [Your suggestion] | Reason: [Your reason]"""
    )
    return template | llm | StrOutputParser()

def get_random_micro_challenge():
    """Returns a random micro-challenge from the rich content library."""
    return random.choice(content_library.DAILY_CHALLENGE_IDEAS)

def classify_neuro_state():
    states = ["Calm", "Anxious", "Fatigued"]
    return random.choice(states)