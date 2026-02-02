# enrich_phonetic.py
# 用途：读取 gaokao_3500_words.json，使用 dictionaryapi.dev 批量获取 phonetic（美式优先），并输出 gaokao_3500_words_with_phonetic.json
# 运行：python3 enrich_phonetic.py

import json, time, requests
from pathlib import Path

IN_FILE = Path("gaokao_3500_words.json")
OUT_FILE = Path("gaokao_3500_words_with_phonetic.json")

if not IN_FILE.exists():
    print("ERROR: 请先运行 convert_docx_to_json.py 生成 gaokao_3500_words.json")
    raise SystemExit(1)

data = json.loads(IN_FILE.read_text(encoding='utf-8'))

def get_phonetic(word):
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    try:
        r = requests.get(url, timeout=8)
        if not r.ok:
            return ""
        j = r.json()
        # j is a list; try top-level 'phonetic', else phonetics array
        if isinstance(j, list) and j:
            if j[0].get("phonetic"):
                return j[0].get("phonetic")
            phs = j[0].get("phonetics", [])
            # prefer phonetic entries that have 'text' and (optionally) 'audio'
            for p in phs:
                if p.get("text"):
                    return p.get("text")
        return ""
    except Exception as e:
        return ""

print("开始批量查询音标（每请求间隔 0.2s，避免被限流）...")
for i, entry in enumerate(data):
    word = entry.get("word")
    # 如果已有 phonetic 跳过
    if entry.get("phonetic"):
        continue
    phon = get_phonetic(word)
    if phon:
        entry["phonetic"] = phon
        print(f"[{i+1}/{len(data)}] {word} -> {phon}")
    else:
        print(f"[{i+1}/{len(data)}] {word} -> (未找到)")
    time.sleep(0.2)  # polite pause

OUT_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
print(f"✅ 完成，已保存到 {OUT_FILE.resolve()}")