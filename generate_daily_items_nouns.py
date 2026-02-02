#!/usr/bin/env python3
import argparse
import json
import re
import sys


NOUN_RE = re.compile(r"(^|[；;\n\r\t\s])n\.?|名词")


DAILY_ITEM_KEYWORDS = [
    # furniture / home
    "床", "被子", "枕头", "床单", "被套", "枕套", "书桌", "桌子", "椅子", "沙发", "衣柜",
    "书柜", "书架", "房门", "门锁", "窗户", "窗帘", "地毯", "地板", "台灯", "电灯", "镜子",
    "闹钟", "时钟", "钟表", "钥匙", "垃圾桶",
    # appliances / electronics
    "电视", "冰箱", "洗衣机", "空调", "电风扇", "微波炉", "电饭锅", "吹风机",
    "电脑", "笔记本电脑", "鼠标", "键盘", "手机", "平板", "耳机", "音箱",
    "充电器", "插座", "插头", "数据线",
    # stationery / study
    "书本", "本子", "笔记本", "铅笔", "钢笔", "圆珠笔", "记号笔", "橡皮", "尺子",
    "剪刀", "胶水", "胶带", "纸张", "信封", "书包",
    # bathroom / cleaning
    "毛巾", "牙刷", "牙膏", "肥皂", "洗发水", "沐浴露", "洗手液", "梳子",
    "刷子", "拖把", "扫把",
    # utensils / containers
    "杯子", "水杯", "碗", "盘子", "筷子", "勺子", "叉子", "刀叉", "锅", "平底锅", "盆", "桶",
    # clothing / accessories
    "衣服", "外套", "裤子", "裙子", "鞋子", "袜子", "帽子", "围巾", "手套",
    # other daily items
    "雨伞", "眼镜", "钱包", "钥匙扣", "背包", "行李箱",
]

DAILY_ITEM_WORDS = {
    "bed", "pillow", "quilt", "blanket", "sheet", "bedding",
    "desk", "table", "chair", "sofa", "cupboard", "wardrobe", "shelf",
    "door", "window", "curtain", "carpet", "floor", "lamp", "light",
    "mirror", "clock", "key", "lock", "trash", "bin", "basket",
    "tv", "television", "fridge", "refrigerator", "washing", "washer", "air-conditioner", "airconditioner",
    "fan", "microwave", "cooker", "dryer", "computer", "laptop", "mouse", "keyboard",
    "phone", "telephone", "mobile", "cellphone", "smartphone", "tablet", "earphone", "headphone", "speaker",
    "charger", "battery", "socket", "plug", "cable",
    "book", "notebook", "pencil", "pen", "eraser", "ruler", "scissors", "glue", "tape", "paper", "envelope", "backpack",
    "towel", "toothbrush", "toothpaste", "soap", "shampoo", "shower", "comb", "brush", "mop", "broom",
    "cup", "bowl", "plate", "chopsticks", "spoon", "fork", "knife", "pot", "pan", "basin", "bucket",
    "clothes", "clothing", "coat", "pants", "trousers", "skirt", "shoes", "socks", "hat", "scarf", "gloves",
    "umbrella", "glasses", "wallet", "suitcase", "bag",
}

BLACKLIST = {"call", "charge"}


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def is_noun(entry):
    return bool(NOUN_RE.search(str(entry.get("meaning_zh", ""))))


def main():
    parser = argparse.ArgumentParser(description="Generate daily items nouns JSON from vocab.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json")
    parser.add_argument("--food", default="食物类名词.json")
    parser.add_argument("--out", default="日常用品名词.json")
    args = parser.parse_args()

    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    food_words = set()
    try:
        food = load_json(args.food)
        if isinstance(food, list):
            for item in food:
                if isinstance(item, dict):
                    w = str(item.get("word", "")).strip().lower()
                    if w:
                        food_words.add(w)
    except FileNotFoundError:
        pass

    kw_re = re.compile("|".join(sorted(set(map(re.escape, DAILY_ITEM_KEYWORDS)), key=len, reverse=True)))

    selected = []
    seen = set()
    for entry in vocab:
        if not isinstance(entry, dict) or not is_noun(entry):
            continue
        word = str(entry.get("word", "")).strip()
        if not word:
            continue
        key = word.lower()
        if key in food_words or key in BLACKLIST:
            continue
        meaning = str(entry.get("meaning_zh", ""))
        if kw_re.search(meaning) or key in DAILY_ITEM_WORDS:
            if key not in seen:
                seen.add(key)
                selected.append(entry)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"Wrote {len(selected)} items to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
