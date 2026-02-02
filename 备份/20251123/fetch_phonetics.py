import requests
import pandas as pd
import time

# === 文件设置 ===
INPUT_FILE = "高考英语3500词分类版.xlsx"
OUTPUT_FILE = "高考英语3500词_带音标.xlsx"
LOG_FILE = "missing_phonetics.txt"

def fetch_phonetic(word, retry=2):
    """从免费词典API获取音标"""
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    for attempt in range(retry):
        try:
            res = requests.get(url, timeout=5)
            if res.status_code != 200:
                time.sleep(0.5)
                continue
            data = res.json()
            return data[0].get("phonetic", "")
        except Exception:
            time.sleep(1)
    return ""

# === 主程序 ===
df = pd.read_excel(INPUT_FILE)
df["音标"] = ""
df["单词长度"] = df["单词"].apply(lambda x: len(str(x)))

missing = []

for i, word in enumerate(df["单词"]):
    print(f"[{i+1}/{len(df)}] 🔍 {word} ...", end=" ")
    phonetic = fetch_phonetic(word)
    if phonetic:
        df.at[i, "音标"] = phonetic
        print(f"✅ {phonetic}")
    else:
        print("❌ 未找到")
        missing.append(word)
    time.sleep(0.3)

# === 保存结果 ===
df.to_excel(OUTPUT_FILE, index=False)
with open(LOG_FILE, "w", encoding="utf-8") as f:
    f.write("\n".join(missing))

print(f"\n✅ 全部完成！结果保存在：{OUTPUT_FILE}")
print(f"⚠️ 无音标单词数量：{len(missing)}，记录在：{LOG_FILE}")