#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 vocab_backup.json 中的补全字段（phonetic, example, translation）
同步写入 vocab3500.json，保持 vocab3500 为全量可加载词库。
"""

import json, os
import time
import requests

ROOT = "/Users/immortal/Downloads/英语单词web"
BACKUP = os.path.join(ROOT, "userdata", "vocab_backup.json")
FULL = os.path.join(ROOT, "vocab3500.json")

API_KEY = "e72d64e4-4b72-4f0d-961c-e1c6eedf151c"
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
MODEL = "doubao-seed-1-6-251015"

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def query_doubao(word):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    prompt = f"请为单词 {word} 生成一个 JSON 格式的结果，包含 phonetic、example、translation 三个字段"
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }
    for attempt in range(3):
        try:
            resp = requests.post(API_URL, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
            result = json.loads(content)
            return {
                "phonetic": result.get("phonetic", "").strip(),
                "example": result.get("example", "").strip(),
                "translation": result.get("translation", "").strip()
            }
        except Exception as e:
            print(f"⚠️ 查询单词 {word} 第 {attempt+1} 次出错: {e}")
            time.sleep(3)
    print(f"⏩ 跳过单词 {word}（连续超时或失败）")
    return {}

def main():
    backup = load_json(BACKUP)
    vocab = load_json(FULL)

    custom = backup.get("customWords", {})

    updated = 0
    vocab_dict = {item["word"]: item for item in vocab if "word" in item}

    for w, cdata in custom.items():
        if w not in vocab_dict:
            continue
        v = vocab_dict[w]
        changed = False

        for k in ("phonetic", "example", "translation"):
            if cdata.get(k) and (not v.get(k) or v[k] != cdata[k]):
                v[k] = cdata[k]
                changed = True
        if changed:
            updated += 1

    # 自动补全缺失字段
    completed = 0
    for w, v in vocab_dict.items():
        need_query = False
        for k in ("phonetic", "example", "translation"):
            if not v.get(k):
                need_query = True
                break
        if not need_query:
            continue

        result = query_doubao(w)
        if not result:
            continue

        changed = False
        for k in ("phonetic", "example", "translation"):
            if not v.get(k) and result.get(k):
                v[k] = result[k]
                changed = True
        if changed:
            completed += 1
        time.sleep(2)

    save_json(list(vocab_dict.values()), FULL)
    print(f"✅ 已同步 {updated} 个单词到 {os.path.basename(FULL)}")
    print(f"✅ 共补全 {completed} 个单词")

if __name__ == "__main__":
    main()