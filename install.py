# import argostranslate.package
# argostranslate.package.install_from_path("C:/Users/E6470/Downloads/translate-zh_en-1_9.argosmodel")

import argostranslate.package

paths = [
    "C:/Users/E6470/Downloads/translate-en_fr-1_9.argosmodel",
    "C:/Users/E6470/Downloads/translate-fr_en-1_9.argosmodel",
]

for i in paths:
    argostranslate.package.install_from_path(i)
    print(f"✅ Installé : {i}")


import argostranslate.translate

langs = argostranslate.translate.get_installed_languages()
for lang in langs:
    print(lang.code, "-", lang.name)
