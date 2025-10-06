from langdetect import detect

text = "我 喜欢 学习 中文"
lang = detect(text)
print(lang)