@NAME@ – Quick guide
======================================

Transcribes audio and video files locally on this computer (no cloud) and saves the
result as text (.txt) and/or PDF.

Formats:           mp3, aac, m4a, wav, flac, ogg, opus, wma, amr, mp4, mkv, webm, mov,
                   avi, m4v, ts, 3gp
Spoken languages:  German, French, English, Luxembourgish, automatic detection

How it works
------------
1. Drag files into the window or click "Add …".
2. Choose the spoken language, model and output; optionally turn on timestamps and
   speaker detection.
3. "Start transcription". The result is saved next to the original file or in the chosen
   output folder. Existing files are never overwritten.

Good to know
------------
- On first use the program downloads the chosen Whisper model once (large-v3, for
  example, is about 3.1 GB). After that everything works offline.
- Luxembourgish: if you choose "Luxembourgish", the program automatically uses the model
  fine-tuned by the Zenter fir d'Lëtzebuerger Sprooch (ZLS).
- NVIDIA graphics card: Settings → GPU acceleration → "Download GPU package" (once,
  about 1.3 GB). Then set "Processor" to "Automatic".
- Interface language: Settings → "User interface language" (11 languages).

From your phone (Android app "@REMOTE@")
-------------------------------------------------------
1. Settings → Remote access (Android) … → "Turn on remote access".
2. Click "Allow through Windows Firewall" and confirm the Windows prompt.
3. "Show QR code" and scan the code in the app.
At home the connection runs directly over Wi-Fi, on the go over Tailscale (same account on
PC and phone). The PC has to be on and the program has to be running; the same window has
"Start with Windows" and "Prevent sleep mode" for that.
Texts for recordings from the phone are saved in Documents\Transkriptor unless an output
folder is set. The program deletes the recordings it received the next time it starts.

Storage locations
-----------------
Settings:     %APPDATA%\@DATADIR@\settings.json
Models, GPU:  %LOCALAPPDATA%\@DATADIR@\

The program writes no log files and sends no data. It connects to the internet only to
download models (huggingface.co) and, if you ask for it, the GPU package (pypi.org).
Remote access is turned off by default.
