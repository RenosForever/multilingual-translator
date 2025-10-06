import queue
import sounddevice as sd
import sys
import json
from vosk import Model, KaldiRecognizer

# -----------------------------
# 1. Chemin du modèle chinois
# Télécharge "vosk-model-small-cn-0.22" et décompresse-le
# depuis https://alphacephei.com/vosk/models
# -----------------------------
model_path = "./models/vosk-model-small-cn-0.22"

print("📦 Chargement du modèle...")
model = Model(model_path)
rec = KaldiRecognizer(model, 16000)

# -----------------------------
# 2. File d'attente audio
# -----------------------------
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

# -----------------------------
# 3. Lister les périphériques audio disponibles
# -----------------------------
print("\n🎧 Périphériques audio disponibles :")
print(sd.query_devices())

# 👉 Trouve le numéro correspondant à "CABLE Output (VB-Audio Virtual Cable)"
device_id = int(input("\n👉 Entre l'ID du périphérique 'CABLE Output' : "))

# -----------------------------
# 4. Lancer l'écoute et transcription
# -----------------------------
with sd.RawInputStream(samplerate=16000, blocksize=8000,
                       device=device_id, dtype='int16',
                       channels=1, callback=callback):
    print("\n🚀 Transcription en temps réel (WhatsApp → Vosk)...")
    print("❌ Ctrl+C pour arrêter.\n")
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            if result.get("text", "") != "":
                print("➡️", result["text"])  # Transcription finale
        else:
            partial = json.loads(rec.PartialResult())
            if partial.get("partial", "") != "":
                print("...", partial["partial"])  # Transcription en cours
