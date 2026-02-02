#!/usr/bin/env python3
import argparse
import json
import re
import sys


NOUN_RE = re.compile(r"(^|[；;\n\r\t\s])n\.?|名词")


FOOD_KEYWORDS = [
    "食物", "食品", "饭菜", "米饭", "面条", "面包", "饼干", "蛋糕", "鸡蛋", "牛奶", "酸奶", "奶酪",
    "奶油", "黄油", "冰淇淋", "甜点", "甜食", "零食", "糕点",
    "水果", "蔬菜", "沙拉", "番茄", "土豆", "洋葱", "生菜", "胡萝卜", "黄瓜", "辣椒", "白菜",
    "苹果", "香蕉", "橙子", "葡萄", "草莓", "西瓜", "柠檬", "樱桃", "菠萝", "芒果",
    "牛排", "汉堡", "三明治", "披萨", "香肠", "火腿", "培根", "烤肉", "烧烤", "海鲜", "鱼肉",
    "咖啡", "茶", "果汁", "饮料", "可乐", "啤酒", "葡萄酒", "红酒", "白酒", "饮用水",
    "早餐", "午餐", "晚餐", "早饭", "午饭", "晚饭", "一餐", "餐点", "餐食",
]


FOOD_WORDS = {
    "fish", "meat", "rice", "salt", "sugar", "tea", "wine", "beer", "water", "soup", "milk",
    "bread", "butter", "cheese", "coffee", "egg", "apple", "banana", "fruit", "vegetable",
    "cake", "cookie", "chocolate", "coke", "juice", "noodle", "beef", "pork", "chicken", "lamb",
    "oil", "pepper", "tomato", "potato", "onion", "lettuce", "salad", "sandwich", "hamburger",
    "pizza", "steak", "sausage", "ham", "bacon", "ice-cream", "icecream", "yoghurt", "yogurt",
    "cream", "candy", "biscuit", "dessert", "breakfast", "lunch", "dinner", "brunch",
}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_noun(entry):
    return bool(NOUN_RE.search(str(entry.get("meaning_zh", ""))))


def main():
    parser = argparse.ArgumentParser(description="Generate food nouns JSON from vocab.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json")
    parser.add_argument("--out", default="食物类名词.json")
    args = parser.parse_args()

    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    kw_re = re.compile("|".join(sorted(set(map(re.escape, FOOD_KEYWORDS)), key=len, reverse=True)))

    selected = []
    seen = set()
    for entry in vocab:
        if not isinstance(entry, dict) or not is_noun(entry):
            continue
        word = str(entry.get("word", "")).strip()
        if not word:
            continue
        key = word.lower()
        meaning = str(entry.get("meaning_zh", ""))
        if kw_re.search(meaning) or key in FOOD_WORDS:
            if key not in seen:
                seen.add(key)
                selected.append(entry)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(selected)} items to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
