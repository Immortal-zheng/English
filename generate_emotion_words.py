#!/usr/bin/env python3
import argparse
import json
import re
import sys


KEYWORDS = [
    "开心", "高兴", "快乐", "愉快", "兴奋", "激动", "满意", "喜欢", "热爱", "爱",
    "感激", "感谢", "感恩", "赞美", "称赞", "赞扬", "夸奖",
    "生气", "愤怒", "恼火", "气愤", "暴怒", "烦躁", "讨厌", "憎恨", "厌恶",
    "拒绝", "拒斥", "抱歉", "道歉", "后悔", "遗憾",
    "伤心", "难过", "悲伤", "沮丧", "失望", "灰心",
    "害怕", "恐惧", "担心", "焦虑", "紧张", "不安",
    "惭愧", "羞愧", "尴尬", "嫉妒", "羡慕", "骄傲", "自豪",
    "惊讶", "震惊", "惊喜",
]

BLACKLIST = {
    "fan",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate emotion expression words JSON from vocab.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json")
    parser.add_argument("--out", default="情绪表达.json")
    args = parser.parse_args()

    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    kw_re = re.compile("|".join(sorted(set(map(re.escape, KEYWORDS)), key=len, reverse=True)))

    selected = []
    seen = set()
    for entry in vocab:
        if not isinstance(entry, dict):
            continue
        word = str(entry.get("word", "")).strip()
        if not word:
            continue
        meaning = str(entry.get("meaning_zh", ""))
        if kw_re.search(meaning):
            key = word.lower()
            if key in BLACKLIST:
                continue
            if key not in seen:
                seen.add(key)
                selected.append(entry)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(selected)} items to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
