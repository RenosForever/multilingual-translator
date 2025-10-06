import queue
import sounddevice as sd
import sys
import json
from vosk import Model, KaldiRecognizer
import argostranslate.package
import argostranslate.translate
from langdetect import detect
import pyttsx3
from llama_cpp import Llama

# -----------------------------
# 1. Configuration initiale
# -----------------------------
vosk_models = {
    "zh": "./models/vosk-model-small-cn-0.22",
    "fr": "./models/vosk-model-small-fr-0.22",
    "en": "./models/vosk-model-small-en-us-0.15"
}

# Initialisation du moteur vocal
engine = pyttsx3.init()
engine.setProperty('rate', 165)

# Chargement du modèle local (LLM)
print("📦 Chargement du modèle Llama local...")
llm = Llama(model_path="./models/llama-3.1.gguf")  # adapte selon ton modèle

# -----------------------------
# 2. Chargement des modèles Argos
# -----------------------------
print("📦 Chargement des langues Argos...")
installed_languages = argostranslate.translate.get_installed_languages()

def get_translation(src, tgt):
    try:
        src_lang = next(filter(lambda x: x.code == src, installed_languages))
        tgt_lang = next(filter(lambda x: x.code == tgt, installed_languages))
        return src_lang.get_translation(tgt_lang)
    except StopIteration:
        print(f"⚠️ Modèle de traduction {src}->{tgt} introuvable.")
        return None

# -----------------------------
# 3. Initialisation de Vosk
# -----------------------------
print("\n🎧 Périphériques audio disponibles :")
print(sd.query_devices())
device_id = int(input("\n👉 ID du périphérique 'CABLE Output' : "))

print("📦 Chargement du modèle Vosk EN principal...")
model = Model(vosk_models["en"])  # modèle par défaut
rec = KaldiRecognizer(model, 16000)

q = queue.Queue()
def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    q.put(bytes(indata))

# -----------------------------
# 4. Fonction de réponse intelligente
# -----------------------------
def generate_reply(prompt):
    print("🤖 Génération de la réponse...")
    output = llm(f"Q: {prompt}\nA:", max_tokens=200)
    return output["choices"][0]["text"].strip()

def is_question(text):
    t = text.lower().strip()
    return t.endswith("?") or t.split()[0] in [
        "what", "who", "where", "why", "how", "when",
        "do", "does", "can", "is", "are", "should", "could"
    ]

# -----------------------------
# 5. Écoute et traitement en boucle
# -----------------------------
with sd.RawInputStream(samplerate=16000, blocksize=8000,
                       device=device_id, dtype='int16',
                       channels=1, callback=callback):
    print("\n🚀 Assistant vocal multilingue démarré...")
    print("❌ Ctrl+C pour arrêter.\n")

    while True:
        data = q.get()
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text", "")
            if text:
                detected = detect(text)
                print(f"🈶 Langue détectée : {detected.upper()} | Texte : {text}")

                # Traduire en anglais si besoin
                if detected != "en":
                    translator_to_en = get_translation(detected, "en")
                    if translator_to_en:
                        text_en = translator_to_en.translate(text)
                    else:
                        text_en = text
                else:
                    text_en = text

                # Vérifie si c'est une question
                if is_question(text_en):
                    reply_en = generate_reply(text_en)
                    print(f"💬 Réponse (EN): {reply_en}")

                    # Traduction inverse
                    if detected != "en":
                        translator_back = get_translation("en", detected)
                        if translator_back:
                            reply_local = translator_back.translate(reply_en)
                        else:
                            reply_local = reply_en
                    else:
                        reply_local = reply_en

                    print(f"🗣️ Réponse finale ({detected.upper()}): {reply_local}")
                    engine.say(reply_local)
                    engine.runAndWait()
                else:
                    print("📝 Phrase détectée (pas une question)")
        else:
            partial = json.loads(rec.PartialResult())
            if partial.get("partial", ""):
                print("...", partial["partial"])
