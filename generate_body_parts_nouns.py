#!/usr/bin/env python3
import argparse
import json
import re
import sys


NOUN_RE = re.compile(r"(^|[；;\n\r\t\s])n\.?|名词")


BODY_KEYWORDS = [
    "身体", "头部", "脑袋", "头发", "脸部", "面部", "眼睛", "眼球", "耳朵", "鼻子",
    "嘴巴", "牙齿", "喉咙", "脖子", "颈部", "肩膀", "胳膊", "手臂", "手指",
    "手掌", "指甲", "胸部", "胸膛", "背部", "腰部", "肚子", "腹部", "肠胃",
    "心脏", "肺部", "血液", "皮肤", "骨头", "骨骼", "腿部", "膝盖", "脚踝", "脚趾",
]


BODY_WORDS = {
    "body", "head", "hair", "face", "eye", "ear", "nose", "mouth", "tooth", "teeth",
    "throat", "neck", "shoulder", "arm", "hand", "finger", "nail",
    "chest", "back", "waist", "belly", "stomach", "heart", "lung", "blood", "skin",
    "leg", "knee", "foot", "toe", "brain", "bone",
}

BLACKLIST = {"constitution", "square"}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_noun(entry):
    return bool(NOUN_RE.search(str(entry.get("meaning_zh", ""))))


def main():
    parser = argparse.ArgumentParser(description="Generate body parts nouns JSON from vocab.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json")
    parser.add_argument("--out", default="身体部位名词.json")
    parser.add_argument("--exclude", action="append", default=[], help="exclude word list json (repeatable)")
    args = parser.parse_args()

    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    exclude_words = set()
    for path in args.exclude:
        try:
            data = load_json(path)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        w = str(item.get("word", "")).strip().lower()
                        if w:
                            exclude_words.add(w)
        except FileNotFoundError:
            continue

    kw_re = re.compile("|".join(sorted(set(map(re.escape, BODY_KEYWORDS)), key=len, reverse=True)))

    selected = []
    seen = set()
    for entry in vocab:
        if not isinstance(entry, dict) or not is_noun(entry):
            continue
        word = str(entry.get("word", "")).strip()
        if not word:
            continue
        key = word.lower()
        if key in exclude_words or key in BLACKLIST:
            continue
        meaning = str(entry.get("meaning_zh", ""))
        if kw_re.search(meaning) or key in BODY_WORDS:
            if key not in seen:
                seen.add(key)
                selected.append(entry)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(selected)} items to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
