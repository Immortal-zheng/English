# convert_docx_to_json.py
# 用途：把 Word 文档中提取出单词条，生成 gaokao_3500_words.json（phonetic 字段为空）
# 运行：python3 convert_docx_to_json.py

import re, json
from docx import Document
from pathlib import Path

DOCX_FILE = "高考英语大纲3500词（word版）43页.docx"  # 若不同请修改
OUT_JSON = "gaokao_3500_words.json"

def load_lines(docx_path):
    doc = Document(docx_path)
    lines = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if t:
            lines.append(t)
    return lines

def extract_entries(lines):
    entries = []
    seen = set()
    chinese_re = re.compile(r'[\u4e00-\u9fff]+')
    word_token_re = re.compile(r"\b[A-Za-z'\-]{2,}\b")

    for line in lines:
        # 按常见分隔符拆分（若一行包含多个词）
        parts = re.split(r"\s{2,}|；|;|\t|,", line)
        for p in parts:
            p = p.strip()
            if not p: continue
            # 如果有中英文混排，优先提取首个英文单词 + 后半段中文释义
            if chinese_re.search(p) and re.search(r'[A-Za-z]', p):
                m = re.search(r"\b([A-Za-z'\-]{2,})\b", p)
                if m:
                    word = m.group(1)
                    meaning = p[chinese_re.search(p).start():].strip() if chinese_re.search(p) else ""
                    key = word.lower()
                    if key not in seen:
                        seen.add(key)
                        entries.append({"word": word, "phonetic": "", "meaning_zh": meaning, "example": "", "length": len(word)})
                continue
            # 否则，如果这段本身就是单个英文单词
            if re.fullmatch(r"[A-Za-z'\-]{2,}", p):
                word = p
                key = word.lower()
                if key not in seen:
                    seen.add(key)
                    entries.append({"word": word, "phonetic": "", "meaning_zh": "", "example": "", "length": len(word)})
                continue
            # 最后尝试提取首个英文 token
            m = word_token_re.search(p)
            if m:
                word = m.group(0)
                key = word.lower()
                if key not in seen:
                    seen.add(key)
                    # try to get chinese if present
                    meaning = ""
                    if chinese_re.search(p):
                        meaning = p[chinese_re.search(p).start():].strip()
                    entries.append({"word": word, "phonetic": "", "meaning_zh": meaning, "example": "", "length": len(word)})
    return entries

def main():
    docx = Path(DOCX_FILE)
    if not docx.exists():
        print(f"ERROR: 找不到 {DOCX_FILE}，请把脚本与 Word 文件放在同一文件夹或修改脚本路径。")
        return
    lines = load_lines(str(docx))
    entries = extract_entries(lines)
    # 去重与排序（按字母）
    entries_unique = {e['word'].lower(): e for e in entries}
    result = sorted(entries_unique.values(), key=lambda x: x['word'].lower())
    Path(OUT_JSON).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"✅ 已生成 {OUT_JSON}，共 {len(result)} 个词条（phonetic 字段为空）")

if __name__ == "__main__":
    main()