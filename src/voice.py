import speech_recognition as sr
import pyttsx3
import threading

class VoiceHandler:

    def __init__(self):
        # Text To Speech engine
        self.engine = pyttsx3.init()

        # Speech Recognizer
        self.recognizer = sr.Recognizer()

    # ---------------------------
    # 🔊 TEXT TO SPEECH
    # ---------------------------
    def speak(self, text):
        """
        Convert text to speech
        """
        try:
            print(f"🔊 Speaking: {text}")
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print("Speech Error:", e)

    # ---------------------------
    # 🎤 SPEECH TO TEXT
    # ---------------------------
    def listen(self, timeout=8):
        """
        Listen from microphone and return text
        """

        try:
            with sr.Microphone() as source:
                print("🎤 Listening... Speak now")

                # Reduce background noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)

                # Listen with timeout
                audio = self.recognizer.listen(source, timeout=timeout)

            # Convert speech to text using Google API
            text = self.recognizer.recognize_google(audio)

            print("📝 You said:", text)

            return text.lower()

        except sr.WaitTimeoutError:
            print("⏳ Timeout: No speech detected")
            return None

        except sr.UnknownValueError:
            print("❌ Could not understand audio")
            return None

        except sr.RequestError as e:
            print("❌ Google API Error:", e)
            return None

        except Exception as e:
            print("❌ Error:", e)
            return None

    # ---------------------------
    # 🔁 SPEAK + LISTEN
    # ---------------------------
    def speak_and_listen(self, prompt):
        """
        Speak a prompt first, then listen
        """
        self.speak(prompt)
        return self.listen()

    # ---------------------------
    # 🚀 ASYNC SPEAK (Optional for Streamlit)
    # ---------------------------
    def speak_async(self, text):
        """
        Speak without blocking UI
        Useful for Streamlit apps
        """
        thread = threading.Thread(target=self.speak, args=(text,))
        thread.start()