# Voice Assistant (Advanced)
Install: `pip install SpeechRecognition pyttsx3 pyaudio requests` (Linux also: `sudo apt install portaudio19-dev espeak`).
Run: `python voice_assistant.py` (microphone) or `python voice_assistant.py --text` (typed commands).

Features: greeting, time/date, web search, intent detection from free-form sentences (fuzzy matching),
email via smtplib, timed reminders with audible alert, live weather (OpenWeatherMap), Q&A (local
`knowledge_base.json` then Wikipedia), custom commands (`custom_commands.json` or say "add a custom command").

Env vars: `OPENWEATHER_API_KEY`; for email use a TEST account: `EMAIL_ADDRESS`, `EMAIL_PASSWORD` (Gmail app password), optional `SMTP_HOST`, `SMTP_PORT`.

## Privacy
- Microphone audio is sent to Google's free Web Speech API by `recognize_google` for transcription; nothing is stored locally.
- Weather requests send the city name to OpenWeatherMap; Q&A sends the topic to Wikipedia.
- Email credentials are read from environment variables only and never written to disk.
- Custom commands are stored in plain text in `custom_commands.json`.
