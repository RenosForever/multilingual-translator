import queue
import sounddevice as sd
import sys
import json
from vosk import Model, KaldiRecognizer
import argostranslate.package
import argostranslate.translate
from langdetect import detect

# -----------------------------
# 1. Chemin des modèles Vosk par langue
# -----------------------------
vosk_models = {
    "zh": "./models/vosk-model-small-cn-0.22",
    "fr": "./models/vosk-model-small-fr-0.22",
    "en": "./models/vosk-model-small-en-us-0.15"
}

# -----------------------------
# 2. Choix de la paire de traduction
# -----------------------------
print("Choisissez la langue source : (zh/fr/en)")
source_choice = input("Source: ").strip()
print("Choisissez la langue cible : (zh/fr/en)")
target_choice = input("Cible: ").strip()

if source_choice == target_choice:
    print("❌ La source et la cible doivent être différentes")
    sys.exit(1)

# -----------------------------
# 3. Chargement du modèle Vosk correspondant
# -----------------------------
print(f"📦 Chargement du modèle Vosk pour {source_choice}...")
model = Model(vosk_models[source_choice])
rec = KaldiRecognizer(model, 16000)

# -----------------------------
# 4. File d'attente audio
# -----------------------------
q = queue.Queue()
def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

# -----------------------------
# 5. Lister les périphériques audio
# -----------------------------
print("\n🎧 Périphériques audio disponibles :")
print(sd.query_devices())
device_id = int(input("\n👉 ID du périphérique 'CABLE Output' : "))

# -----------------------------
# 6. Chargement des modèles ArgosTranslate
# -----------------------------
print("📦 Chargement des langues Argos...")
installed_languages = argostranslate.translate.get_installed_languages()
source_lang = next(filter(lambda x: x.code == source_choice, installed_languages))
target_lang = next(filter(lambda x: x.code == target_choice, installed_languages))
translation = source_lang.get_translation(target_lang)

# -----------------------------
# 7. Boucle d'écoute et traduction
# -----------------------------
with sd.RawInputStream(samplerate=16000, blocksize=8000,
                       device=device_id, dtype='int16',
                       channels=1, callback=callback):
    print("\n🚀 Transcription + Traduction en temps réel...")
    print("❌ Ctrl+C pour arrêter.\n")
    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            original_text = result.get("text", "")
            if original_text:
                translated_text = translation.translate(original_text)
                print(f"➡️ {source_choice.upper()}: {original_text}")
                print(f"   {target_choice.upper()}: {translated_text}")
        else:
            partial = json.loads(rec.PartialResult())
            if partial.get("partial", ""):
                print("...", partial["partial"])
