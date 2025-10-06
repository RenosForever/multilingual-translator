import argostranslate.translate

# Exemple de traduction
text = "欢迎来到中国, 我喜欢学习中文, 中国高校对留学生的录取采取综合评估方式。虽然学术成绩是重要参考，但并非唯一标准。我们最看重的是申请者的学习潜力和与中国教育的匹配度等等。"
translated_text = argostranslate.translate.translate(text, "zh", "en")
print(translated_text)  # Devrait afficher : "Welcome to China"
