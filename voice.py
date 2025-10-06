import pyttsx3

# Initialisation du moteur TTS
engine = pyttsx3.init()

# Lister toutes les voix disponibles
voices = engine.getProperty('voices')
print("Voices disponibles :")
for i, voice in enumerate(voices):
    print(f"{i}: {voice.name} ({voice.id})")

# Choisir une voix (modifie l'index selon celle que tu préfères)
voice_index = int(input("Choisis l'index de la voix à utiliser : "))
engine.setProperty('voice', voices[voice_index].id)

# Ajuster la vitesse (mots par minute)
engine.setProperty('rate', 150)

# Ajuster le volume (0.0 à 1.0)
engine.setProperty('volume', 1.0)

# Texte de test
texte = input("Tape un texte à lire à voix haute : ")
engine.say(texte)

# Exécuter la lecture
engine.runAndWait()
