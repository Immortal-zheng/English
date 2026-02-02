import json
import re
from docx import Document
from random import choice

# === 文件路径 ===
WORD_FILE = "高考英语大纲3500词（word版）43页.docx"
PHONETIC_FILE = "gaokao_3500_words_with_phonetic.json"
OUTPUT_FILE = "gaokao_3500_words_full.json"

# === 加载带音标 JSON ===
with open(PHONETIC_FILE, "r", encoding="utf-8") as f:
    phonetic_data = json.load(f)
phonetic_map = {w["word"].strip().lower(): w.get("phonetic", "") for w in phonetic_data}

# === 读取 Word 文档 ===
doc = Document(WORD_FILE)
lines = []
for para in doc.paragraphs:
    text = para.text.strip()
    if text:
        lines.append(text)

# === 提取“英文单词 + 中文释义” ===
entries = []
for line in lines:
    match = re.match(r"^([A-Za-z\-']+)\s*(.*)", line)
    if not match:
        continue
    word = match.group(1).strip()
    rest = match.group(2).strip()
    # 过滤无中文的行
    if not re.search(r"[\u4e00-\u9fff]", rest):
        continue
    meaning = re.sub(r"^[—\-:：\s]+", "", rest)
    entries.append({"word": word, "meaning_zh": meaning})

# === 生成自然美式例句 ===
templates = [
    "I'm gonna use {w} in my essay tomorrow.",
    "She didn’t expect to hear the word {w} today.",
    "It's kinda easy to remember {w} if you practice.",
    "You’ll sound more fluent when you use {w} naturally.",
    "People often use {w} in daily conversations.",
    "The teacher asked us to make a sentence with {w}.",
    "He really needs to learn what {w} means.",
    "Sometimes I forget how to spell {w}.",
    "We talked about the word {w} in class yesterday.",
    "Mastering {w} makes your English way better."
]

def make_example(word):
    temp = choice(templates)
    return temp.replace("{w}", word)

# === 合并音标与例句 ===
final = []
seen = set()
for e in entries:
    w = e["word"]
    key = w.lower()
    if key in seen:
        continue
    seen.add(key)
    final.append({
        "word": w,
        "phonetic": phonetic_map.get(key, ""),
        "meaning_zh": e["meaning_zh"],
        "example": make_example(w),
        "length": len(w)
    })

# === 导出 JSON ===
with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(final, f, ensure_ascii=False, indent=2)

print(f"✅ 已生成 {len(final)} 个单词，文件：{OUTPUT_FILE}")