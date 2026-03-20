import speech_recognition as sr
import pyttsx3
import datetime
import logging
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)

recognizer = sr.Recognizer()
recognizer.dynamic_energy_threshold = True


def speak(text: str) -> None:
    log.info("Assistant: %s", text)
    engine = pyttsx3.init('sapi5')
    engine.setProperty('rate', 175)
    engine.setProperty('volume', 0.9)
    engine.setProperty('voice', engine.getProperty('voices')[1].id)
    engine.say(text)
    engine.runAndWait()
    engine.stop()


def listen(timeout: int = 6, phrase_limit: int = 6) -> str:
    with sr.Microphone() as source:
        print("\n🎙  Listening …")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(
                source, timeout=timeout, phrase_time_limit=phrase_limit)
        except sr.WaitTimeoutError:
            log.debug("No speech detected within timeout.")
            return ""

    try:
        command = recognizer.recognize_google(audio)
        log.info("You said: %s", command)
        return command.lower()
    except sr.UnknownValueError:
        log.debug("Speech not understood.")
        return ""
    except sr.RequestError as e:
        log.error("Google STT request failed: %s", e)
        speak("I'm having trouble reaching the speech service. Please check your internet.")
        return ""


def _matches(command: str, *keywords: str) -> bool:
    return any(kw in command for kw in keywords)


def handle_greeting(command: str) -> bool:
    if _matches(command, "hello", "hi", "hey"):
        hour = datetime.datetime.now().hour
        if hour < 12:
            greeting = "Good morning, Abdelrahman! How can I help you?"
        elif hour < 18:
            greeting = "Good afternoon, Abdelrahman! What can I do for you?"
        else:
            greeting = "Good evening, Abdelrahman! How can I assist?"
        speak(greeting)
        return True
    return False


def handle_identity(command: str) -> bool:
    if _matches(command, "your name", "who are you", "what are you"):
        speak("I'm your personal voice assistant, always here to help.")
        return True
    return False


def handle_time(command: str) -> bool:
    if _matches(command, "time", "what time"):
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {now}.")
        return True
    return False


def handle_date(command: str) -> bool:
    if _matches(command, "date", "today", "what day"):
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {today}.")
        return True
    return False


def handle_joke(command: str) -> bool:
    if _matches(command, "joke", "make me laugh", "funny"):
        speak("Why don't scientists trust atoms? Because they make up everything! HAHAHAHAHAHAHAHAHAHAHAHAHAHAHAHAHAHAHA")
        return True
    return False


def handle_how_are_you(command: str) -> bool:
    if _matches(command, "how are you", "how do you feel", "are you okay"):
        speak("I'm running at full power and ready to assist you!")
        return True
    return False


def handle_exit(command: str) -> bool:
    """Returns True when the assistant should stop."""
    if _matches(command, "stop", "exit", "quit", "bye", "goodbye", "shut down"):
        speak("Goodbye, Abdelrahman. Take care!")
        return True
    return False


HANDLERS = [
    handle_greeting,
    handle_identity,
    handle_time,
    handle_date,
    handle_gina,
    handle_joke,
    handle_how_are_you,
]


def main() -> None:
    speak("Assistant is ready. How can I help you?")
    unknown_count = 0

    while True:
        command = listen()

        if not command:
            unknown_count += 1
            if unknown_count >= 3:
                speak("I didn't catch anything. I'm still here whenever you need me.")
                unknown_count = 0
            continue

        unknown_count = 0

        if handle_exit(command):
            break

        handled = any(handler(command) for handler in HANDLERS)

        if not handled:
            speak(
                f"I heard '{command}', but I'm not sure how to help with that yet.")


if __name__ == "__main__":
    main()
