#!/usr/bin/env python3
import argparse
import json
import os
import sys


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def norm_word(value):
    return str(value or "").strip().lower()


def parse_category_arg(arg):
    if "=" not in arg:
        raise ValueError("category must be in NAME=PATH format")
    name, path = arg.split("=", 1)
    name = name.strip()
    path = path.strip()
    if not name or not path:
        raise ValueError("category must be in NAME=PATH format")
    return name, path


def build_tag_map(categories):
    tags_by_word = {}
    for name, path in categories:
        data = load_json(path)
        if not isinstance(data, list):
            raise ValueError(f"category file must be a list: {path}")
        for item in data:
            if not isinstance(item, dict):
                continue
            word = norm_word(item.get("word"))
            if not word:
                continue
            tags_by_word.setdefault(word, set()).add(name)
    return tags_by_word


def merge_tags(entry, new_tags):
    tags = set()
    existing_tags = entry.get("tags")
    if isinstance(existing_tags, list):
        tags.update([str(t).strip() for t in existing_tags if str(t).strip()])
    existing_type = entry.get("type")
    if isinstance(existing_type, str) and existing_type.strip():
        tags.add(existing_type.strip())
    tags.update(new_tags)
    merged = sorted(tags)
    if merged:
        entry["tags"] = merged
        if not (isinstance(existing_type, str) and existing_type.strip()):
            entry["type"] = merged[0]


def main():
    parser = argparse.ArgumentParser(description="Generate a tagged vocab JSON from categories.")
    parser.add_argument("--vocab", default="高考英语3500词汇_20260124修订版.json", help="base vocab json file")
    parser.add_argument("--out", default=None, help="output json file")
    parser.add_argument(
        "--category",
        action="append",
        default=[],
        help="category mapping in NAME=PATH format (repeatable)",
    )
    args = parser.parse_args()

    if not args.category:
        print("No categories provided. Use --category NAME=PATH", file=sys.stderr)
        return 2

    categories = [parse_category_arg(arg) for arg in args.category]
    vocab = load_json(args.vocab)
    if not isinstance(vocab, list):
        print("Vocab file must be a list", file=sys.stderr)
        return 2

    tags_by_word = build_tag_map(categories)

    for entry in vocab:
        if not isinstance(entry, dict):
            continue
        word = norm_word(entry.get("word"))
        new_tags = tags_by_word.get(word)
        if new_tags:
            merge_tags(entry, new_tags)

    out_path = args.out
    if not out_path:
        base, ext = os.path.splitext(args.vocab)
        out_path = f"{base}_tagged{ext or '.json'}"

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(vocab, f, ensure_ascii=False, indent=2)

    print(f"Wrote tagged vocab: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
