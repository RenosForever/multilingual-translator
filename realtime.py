import queue
import sounddevice as sd
import sys
import json
from vosk import Model, KaldiRecognizer
import argostranslate.package
import argostranslate.translate

# -----------------------------
# 1. Chemin du modèle chinois Vosk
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
# 3. Lister les périphériques audio
# -----------------------------
print("\n🎧 Périphériques audio disponibles :")
print(sd.query_devices())

device_id = int(input("\n👉 Entre l'ID du périphérique 'CABLE Output' : "))

# -----------------------------
# 4. Charger le modèle de traduction Argos (zh → en)
# -----------------------------
# argostranslate.package.install_from_path("chemin/translate-zh_en-1_9.argosmodel")
print("📦 Chargement du modèle de traduction...")
installed_languages = argostranslate.translate.get_installed_languages()
source_lang = next(filter(lambda x: x.code == "zh", installed_languages))
target_lang = next(filter(lambda x: x.code == "en", installed_languages))
translation = source_lang.get_translation(target_lang)

# -----------------------------
# 5. Écoute, transcription et traduction en temps réel
# -----------------------------
with sd.RawInputStream(samplerate=16000, blocksize=8000,
                       device=device_id, dtype='int16',
                       channels=1, callback=callback):
    print("\n🚀 Transcription + Traduction en temps réel (WhatsApp → Vosk → Argos)...")
    print("❌ Ctrl+C pour arrêter.\n")
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            chinese_text = result.get("text", "")
            if chinese_text != "":
                translated_text = translation.translate(chinese_text)
                print(f"➡️ CHINESE: {chinese_text}")
                print(f"   ENGLISH: {translated_text}")
        else:
            partial = json.loads(rec.PartialResult())
            if partial.get("partial", "") != "":
                print("...", partial["partial"])
