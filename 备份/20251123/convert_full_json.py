import json
import re
from docx import Document
from random import choice

# === 文件路径（改成你自己的路径） ===
WORD_FILE = "高考英语大纲3500词（word版）43页.docx"
PHONETIC_FILE = "gaokao_3500_words_with_phonetic.json"
OUTPUT_FILE = "gaokao_3500_words_full.json"

# === 1. 读取带音标的JSON ===
with open(PHONETIC_FILE, "r", encoding="utf-8") as f:
    phonetic_data = json.load(f)
phonetic_map = {w["word"].lower(): w.get("phonetic", "") for w in phonetic_data}

# === 2. 读取Word文档 ===
doc = Document(WORD_FILE)

text_lines = []
for para in doc.paragraphs:
    line = para.text.strip()
    if line:
        text_lines.append(line)

# === 3. 从文本中提取“英文单词 + 中文释义” ===
word_pattern = re.compile(r"^[A-Za-z][A-Za-z\-\']*\b")
entries = []

for line in text_lines:
    match = word_pattern.match(line)
    if not match:
        continue
    word = match.group().strip()
    meaning_zh = line[len(word):].strip(" ：:—- \t")
    if meaning_zh and re.search(r"[\u4e00-\u9fff]", meaning_zh):  # 确保有中文
        entries.append({"word": word, "meaning_zh": meaning_zh})

# === 4. 自动生成例句 ===
templates = [
    "I use {w} every day in my life.",
    "He decided to {w} after thinking twice.",
    "Learning the word {w} makes English easier.",
    "She often says '{w}' in her daily conversation.",
    "It's important to remember the meaning of {w}.",
    "You can hear the word {w} in many movies.",
    "They tried to {w}, but it wasn’t easy.",
    "Many students find {w} a difficult word to spell.",
    "If you know {w}, you sound more fluent in English.",
    "My teacher asked me to write a sentence using {w}."
]

def make_example(word):
    temp = choice(templates)
    return temp.replace("{w}", word)

# === 5. 合并音标、例句、长度 ===
final_data = []
for e in entries:
    w = e["word"]
    final_data.append({
        "word": w,
        "phonetic": phonetic_map.get(w.lower(), ""),
        "meaning_zh": e["meaning_zh"],
        "example": make_example(w),
        "length": len(w)
    })

# === 6. 保存JSON ===
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(final_data, f, ensure_ascii=False, indent=2)

print(f"✅ 成功生成 {len(final_data)} 个词条，输出文件：{OUTPUT_FILE}")