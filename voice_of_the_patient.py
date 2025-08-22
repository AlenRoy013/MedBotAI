import logging
import speech_recognition as sr
from pydub import AudioSegment
from io import BytesIO

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def record_audio(file_path, timeout=20,phrase_time_limit=None):
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            logging.info("Recording audio...")
            recognizer.adjust_for_ambient_noise(source)
            logging.info("Please speak now...")

            audio_data = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            logging.info("Audio recorded successfully.")

            wav_data = audio_data.get_wav_data()

            audio_segment = AudioSegment.from_wav(BytesIO(wav_data))
            audio_segment.export(file_path,format="mp3",bitrate="192k")
            logging.info(f"Audio saved to {file_file}")
    except sr.WaitTimeoutError:
        logging.error("Recording timed out. Please try again.")

# --- Wrap this call in the if __name__ == "__main__": block ---
if __name__ == "__main__":
    audio_file = "voice_of_the_patient.mp3"
    record_audio(file_path=audio_file)

    # You'll also need to ensure the Groq transcription part is here if you want to test it directly
    from dotenv import load_dotenv
    from groq import Groq
    load_dotenv()
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    stt_model="whisper-large-v3-turbo"
    transcribed_text = transcribe_with_groq(stt_model, audio_file, GROQ_API_KEY)
    logging.info(f"Transcribed Text: {transcribed_text}")


from dotenv import load_dotenv
import os
from groq import Groq

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

stt_model="whisper-large-v3-turbo"
def transcribe_with_groq(stt_model, audio_file_path, GROQ_API_KEY):
    client = Groq(api_key=GROQ_API_KEY)
    with open(audio_file_path , "rb") as file:
        transcription = client.audio.transcriptions.create(
        file=file,
        model=stt_model,
        language="en"
    )
    return transcription.text