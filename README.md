# Lisa Voice Assistant

A simple, voice-activated assistant named Lisa with a US female voice. It supports:
- Wake word activation ("Lisa")
- Current weather and forecast (Open-Meteo, no API key)
- Online updates/news (RSS feeds)
- Opening websites and apps

## Setup

1. Create and activate a Python environment.
2. Install dependencies:

   pip install -r requirements.txt

3. Optional: download a Vosk model for offline speech recognition and set the path:

   https://alphacephei.com/vosk/models

   Update config.json -> speech.vosk_model_path

If no Vosk model is configured, Lisa will use Google Speech Recognition via SpeechRecognition (internet required).

## Run

python lisa.py

## Desktop UI

The PyQt desktop interface auto-starts listening and still requires the wake word.

python lisa_ui.py

## New Modular Assistant

The full LISA system with modular architecture:

python main.py

## Example Commands

- "Lisa, what is the weather in New York"
- "Lisa, weather"
- "Lisa, latest news"
- "Lisa, open youtube.com"
- "Lisa, open chrome"
- "Lisa, what time is it"

## Configuration

Edit config.json to set:
- wake word
- default location
- voice preferences
- RSS feeds
- app mappings
