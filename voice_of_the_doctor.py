import os
from gtts import gTTS
import elevenlabs
from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
load_dotenv()

import subprocess
import platform

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

def play_audio_platform_agnostic(filepath):
    try:
        if platform.system() == "Windows":
            # Use startsound.exe for Windows for more reliable async playback
            # or just 'start' command for basic playback. Media.SoundPlayer.PlaySync() blocks.
            # Using 'start "" "filepath.mp3"' is often simpler for basic autoplay
            subprocess.Popen(['start', '', filepath], shell=True)
            # If you want it to block (wait for playback to finish), use PlaySync()
            # subprocess.run(['powershell', '-c', f'(New-Object Media.SoundPlayer "{filepath}").PlaySync()'], shell=True)

        elif platform.system() == "Darwin":  # macOS
            subprocess.Popen(["afplay", filepath]) # Use Popen for non-blocking

        else:  # Linux and others (requires aplay, mpg123, or other audio player installed)
            # 'xdg-open' for desktop environments is more general
            # If you need specific commands, check your system's default audio player
            try:
                subprocess.Popen(["xdg-open", filepath])
            except FileNotFoundError:
                print("Warning: xdg-open not found. Trying 'aplay' or 'mpg123' if available.")
                try:
                    subprocess.Popen(["aplay", filepath]) # For WAV
                except FileNotFoundError:
                    try:
                        subprocess.Popen(["mpg123", filepath]) # For MP3, requires mpg123
                    except FileNotFoundError:
                        print("Error: No suitable audio player found for Linux. Install aplay or mpg123.")

    except Exception as e:
        print(f"Error playing audio: {e}")


def text_to_speech_with_gtts(text, output_filepath):
    language = 'en'
    audioobject = gTTS(text=text, lang=language, slow=False)
    audioobject.save(output_filepath)
    print(f"gTTS audio saved to {output_filepath}")

    # Autoplay is placed after saving
    play_audio_platform_agnostic(output_filepath)


def text_to_speech_with_elevenlabs(input_text, output_filepath):
    if not ELEVENLABS_API_KEY:
        print("Error: ELEVENLABS_API_KEY environment variable not set.")
        print("Please set your Eleven Labs API key or ensure .env is loaded correctly.")
        return

    try:
        client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
        audio = client.text_to_speech.convert(
            text=input_text,
            voice_id="JBFqnCBsd6RMkjVDRZzb",
            output_format="mp3_22050_32",
            model_id="eleven_multilingual_v2"
        )
        elevenlabs.save(audio, output_filepath)
        print(f"ElevenLabs audio saved to {output_filepath}")

        # Autoplay is placed immediately after saving
        play_audio_platform_agnostic(output_filepath)

    except elevenlabs.api.error.APIError as e:
        print(f"ElevenLabs API Error: {e}")
        print("Please check your API key, subscription, and request parameters.")
    except Exception as e:
        print(f"An unexpected error occurred with ElevenLabs: {e}")


if __name__ == "__main__":
    # --- gTTS Usage ---
    gtts_input_text = "Hello, this is a test of the text-to-speech functionality using gTTS. This is Autoplay test."
    gtts_output_filepath = "gtts_voice_test.mp3"
    text_to_speech_with_gtts(gtts_input_text, gtts_output_filepath)

    print("-" * 30) # Separator

    elevenlabs_input_text = "This is a test of the text-to-speech functionality using ElevenLabs. Autoplay test."
    elevenlabs_output_filepath = "elevenlabs_voice_test.mp3"

    text_to_speech_with_elevenlabs(elevenlabs_input_text, elevenlabs_output_filepath)

    print("\nScript finished.")