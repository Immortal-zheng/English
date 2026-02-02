#!/usr/bin/env python3
import argparse
import json
import re
import sys


NOUN_RE = re.compile(r"(^|[；;\n\r\t\s])n\.?|名词")


KEYWORDS = [
    # family/people
    "家庭", "家人", "父", "母", "爸", "妈", "儿子", "女儿", "妻", "夫", "丈夫", "妻子",
    "朋友", "同学", "老师", "学生", "孩子", "婴儿", "男孩", "女孩",
    # body
    "身体", "头", "眼", "耳", "鼻", "嘴", "手", "脚", "腿", "胳膊", "心", "血", "皮肤", "胃",
    "牙", "脸", "发", "头发",
    # clothes
    "衣", "裤", "鞋", "袜", "帽", "裙", "口袋", "外套", "衬衫", "T恤", "衣服",
    # food/drink
    "食", "饭", "菜", "肉", "鱼", "牛奶", "面包", "鸡蛋", "汤", "水果", "蔬菜",
    "苹果", "香蕉", "茶", "咖啡", "水", "饮料", "果汁", "糖", "盐",
    # home
    "家", "房", "屋", "卧室", "客厅", "厨房", "浴室", "卫生间", "床", "桌", "椅", "沙发",
    "门", "窗", "灯", "钥匙",
    # school/work
    "学校", "教室", "课", "作业", "考试", "书", "本子", "笔", "铅笔", "橡皮", "纸", "电脑",
    # transport
    "交通", "车", "汽车", "公交", "地铁", "火车", "飞机", "船", "自行车", "路", "站", "票",
    # time
    "时间", "年", "月", "日", "天", "周", "星期", "早", "晚", "今天", "明天", "昨天", "小时", "分钟",
    # places
    "城市", "村", "乡村", "公园", "商店", "超市", "市场", "医院", "银行", "邮局", "餐馆", "饭店", "酒店",
    # animals
    "动物", "猫", "狗", "鸟", "鱼", "马", "牛", "羊", "猪", "鸡", "鸭",
    # weather/nature
    "天气", "雨", "雪", "风", "云", "太阳", "月亮", "星", "温度",
    # entertainment
    "运动", "球", "篮球", "足球", "网球", "游戏", "音乐", "电影", "电视", "照片",
    # money/shopping
    "钱", "价格", "钱币", "信用卡", "卡", "钱包", "礼物", "电话", "手机", "邮件", "信",
]

# Remove too-broad single-char keyword to reduce noise
KEYWORDS = [k for k in KEYWORDS if k != "人"]
KEYWORD_RE = re.compile("|".join(sorted(set(map(re.escape, KEYWORDS)), key=len, reverse=True)))


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_noun(entry):
    return bool(NOUN_RE.search(str(entry.get("meaning_zh", ""))))


def keyword_score(entry):
    return len(KEYWORD_RE.findall(str(entry.get("meaning_zh", ""))))


def fill_score(entry):
    score = 0
    if str(entry.get("example", "")).strip():
        score += 2
    word = str(entry.get("word", ""))
    ln = len(word)
    if ln <= 4:
        score += 2
    elif ln <= 6:
        score += 1
    return score, ln, word.lower()


def main():
    parser = argparse.ArgumentParser(description="Generate common nouns JSON from vocab.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json")
    parser.add_argument("--out", default="常用名词.json")
    parser.add_argument("--target", type=int, default=800)
    args = parser.parse_args()

    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    nouns = [e for e in vocab if isinstance(e, dict) and is_noun(e)]

    primary = [e for e in nouns if keyword_score(e) > 0]
    primary_words = {e.get("word") for e in primary if e.get("word")}

    selected = list(primary)
    if args.target and len(selected) < args.target:
        remaining = [e for e in nouns if e.get("word") not in primary_words]
        remaining.sort(key=lambda e: (-fill_score(e)[0], fill_score(e)[1], fill_score(e)[2]))
        selected.extend(remaining[: args.target - len(selected)])

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(selected)} items to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
