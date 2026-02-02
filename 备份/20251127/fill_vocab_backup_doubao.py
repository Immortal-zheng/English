#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
断点续跑版：从 vocab3500.json 读取，仅补齐 phonetic + example
每次更新自动保存进度到 userdata/fill_progress.json
"""

import os, json, time, requests, sys

# ====== 配置 ======
API_KEY = "e72d64e4-4b72-4f0d-961c-e1c6eedf151c"
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
MODEL = "doubao-seed-1-6-251015"

PROJECT_ROOT = "/Users/immortal/Downloads/英语单词web"
INPUT_FILE = os.path.join(PROJECT_ROOT, "vocab3500.json")
PROGRESS_FILE = os.path.join(PROJECT_ROOT, "userdata", "fill_progress.json")

MAX_TOKENS = 5_000_000
SAFE_MARGIN = 100_000
AVG_TOKENS_PERREQ = 320
SLEEP_SEC = 2.5

# ====== 基础函数 ======
def load_json(path):
    if not os.path.exists(path): return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(obj, path):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

def load_progress(path):
    """Load resume file robustly and normalize to a dict structure.
    Accepts historical formats like a bare list ["word", ...].
    Returns: {"done": [...], "used_tokens": int, "updated": int}
    """
    if not os.path.exists(path):
        return {"done": [], "used_tokens": 0, "updated": 0}
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        # Corrupted or empty file -> start fresh
        return {"done": [], "used_tokens": 0, "updated": 0}

    # Historical format: a list of done words
    if isinstance(data, list):
        return {"done": data, "used_tokens": 0, "updated": 0}

    # Normal dict format; ensure keys exist
    if isinstance(data, dict):
        data.setdefault("done", [])
        data.setdefault("used_tokens", 0)
        data.setdefault("updated", 0)
        return data

    # Unknown type -> reset
    return {"done": [], "used_tokens": 0, "updated": 0}

def ask_doubao(word):
    prompt = f"""请为英语单词“{word}”补全以下 JSON 数据，严格返回 JSON：
{{
  "phonetic": "英式或美式音标，若不确定可留空",
  "example": "一个简洁自然的英文例句，不使用专有名词",
  "translation": "例句的中文翻译"
}}"""
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"}
    payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}]}
    r = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    r.raise_for_status()
    content = r.json()["choices"][0]["message"]["content"]
    beg, end = content.find("{"), content.rfind("}")
    if beg == -1 or end == -1:
        return {"phonetic": "", "example": "", "translation": ""}
    try:
        return json.loads(content[beg:end + 1])
    except Exception:
        return {"phonetic": "", "example": "", "translation": ""}

def is_bad(s):
    s = s or ""
    if not isinstance(s, str):
        return True
    return (s.strip() == "") or ("unauthorized" in s.lower()) or ("error" in s.lower())

# ====== 主逻辑 ======
def main():
    if not os.path.exists(INPUT_FILE):
        print(f"❌ 找不到文件 {INPUT_FILE}")
        sys.exit(1)

    vocab_list = load_json(INPUT_FILE)
    if not isinstance(vocab_list, list):
        print("❌ vocab3500.json 的结构不是数组，请确认文件格式是否为 [ { ... }, ... ]")
        sys.exit(1)

    progress = load_progress(PROGRESS_FILE)
    done = set(progress.get("done", []))
    used_tokens = progress.get("used_tokens", 0)
    updated = progress.get("updated", 0)

    # 要处理的词（仅补充真正缺失的 phonetic 或 example，避免重复更新已有数据）
    words_to_fill = [
        (i, entry) for i, entry in enumerate(vocab_list)
        if entry.get("word") not in done and (
            not entry.get("phonetic") or not entry.get("example")
        )
    ]

    print(f"🔎 待补全 {len(words_to_fill)} 个词（已完成 {len(done)}）")

    for idx, (i, entry) in enumerate(words_to_fill, 1):
        if used_tokens + AVG_TOKENS_PERREQ > MAX_TOKENS - SAFE_MARGIN:
            print("🛑 接近 Token 上限，安全退出。")
            break

        w = entry.get("word", "")
        print(f"[{idx}/{len(words_to_fill)}] {w} ... ", end="")
        try:
            res = ask_doubao(w)
        except Exception as e:
            print(f"网络错误：{e}")
            time.sleep(SLEEP_SEC)
            continue

        ph, ex, zh = res.get("phonetic", ""), res.get("example", ""), res.get("translation", "")
        if ph or ex:
            if not entry.get("phonetic"): entry["phonetic"] = ph
            if is_bad(entry.get("example")) and ex:
                entry["example"] = f"{ex}（{zh}）" if zh else ex
            vocab_list[i] = entry
            updated += 1
            done.add(w)
            used_tokens += AVG_TOKENS_PERREQ
            print("✅ 已补齐")
        else:
            print("❌ 跳过")

        # 保存进度
        progress = {"done": list(done), "used_tokens": used_tokens, "updated": updated}
        save_json(progress, PROGRESS_FILE)
        save_json(vocab_list, INPUT_FILE)

        time.sleep(SLEEP_SEC)

    print(f"\n🎉 任务完成，已补齐 {updated} 个词")
    print(f"📊 累计使用约 {used_tokens} tokens")
    print(f"💾 断点保存位置：{PROGRESS_FILE}")

if __name__ == "__main__":
    main()