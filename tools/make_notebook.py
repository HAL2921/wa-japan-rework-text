# -*- coding: utf-8 -*-
"""Gemini のノートブック（旧 NotebookLM）用に、写した文字のファイルを数十個のソースへまとめる。

使い方: python3 make_notebook.py <写したファイルのフォルダ> <出力フォルダ> <元のコミット> <コミットの日付と件名>

- ノートブックのソースは1個50万語まで、無料の枠では1冊50個まで。1個40万語・9MB 以下になるよう、パス順につなげる。
- 各ファイルの頭に「===== FILE: パス =====」を入れる。中身は改行を LF にそろえるだけで、ほかは変えない。
- 00_index.txt に、どのソースにどのファイルが入っているかを書く。
"""
import os
import sys

LIMIT_WORDS = 400_000
LIMIT_BYTES = 9_000_000
MAX_SOURCES = 50
SMALL_TOP = 100_000  # これより語数の少ない最上位フォルダは misc にまとめる


def read_text(path):
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", "replace")


def main():
    src_dir, out_dir, commit, subject = sys.argv[1:5]
    if os.path.exists(out_dir) and os.listdir(out_dir):
        sys.exit("output folder is not empty: " + out_dir)
    os.makedirs(out_dir, exist_ok=True)

    files = []
    for dp, dn, fn in os.walk(src_dir):
        dn[:] = sorted(d for d in dn if d != ".git")
        for f in sorted(fn):
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, src_dir).replace(os.sep, "/")
            text = read_text(p).replace("\r\n", "\n").replace("\r", "\n")
            files.append((rel, text, len(text.split())))
    files.sort(key=lambda x: x[0])

    def top(rel):
        return rel.split("/")[0] if "/" in rel else "(root)"

    top_words = {}
    for rel, _, w in files:
        top_words[top(rel)] = top_words.get(top(rel), 0) + w

    def group(rel):
        t = top(rel)
        return "misc" if top_words[t] < SMALL_TOP else t

    # 大きすぎる1ファイルは行で分ける
    pieces = []
    for rel, text, w in files:
        if w <= LIMIT_WORDS and len(text.encode("utf-8")) <= LIMIT_BYTES:
            pieces.append((rel, rel, text, w))
            continue
        lines = text.split("\n")
        part, buf, bw, bb = 1, [], 0, 0
        for line in lines:
            lw, lb = len(line.split()), len(line.encode("utf-8")) + 1
            if buf and (bw + lw > LIMIT_WORDS or bb + lb > LIMIT_BYTES):
                pieces.append((rel, f"{rel} (part {part})", "\n".join(buf), bw))
                part, buf, bw, bb = part + 1, [], 0, 0
            buf.append(line)
            bw += lw
            bb += lb
        pieces.append((rel, f"{rel} (part {part})", "\n".join(buf), bw))

    order = []
    for g in [group(p[0]) for p in pieces]:
        if g not in order:
            order.append(g)
    bundles = []
    for g in order:
        cur = None
        for rel, label, text, w in (p for p in pieces if group(p[0]) == g):
            block = f"\n===== FILE: {label} =====\n{text}\n"
            bb = len(block.encode("utf-8"))
            if cur is None or cur["words"] + w > LIMIT_WORDS or cur["bytes"] + bb > LIMIT_BYTES:
                cur = {"group": g, "labels": [], "blocks": [], "words": 0, "bytes": 0}
                bundles.append(cur)
            cur["labels"].append(label)
            cur["blocks"].append(block)
            cur["words"] += w
            cur["bytes"] += bb

    total = len(bundles) + 1
    if total > MAX_SOURCES:
        sys.exit(f"too many sources: {total} > {MAX_SOURCES}")

    def folder(label):
        rel = label.split(" (part ")[0]
        p = rel.split("/")
        return "_".join(p[:2]) if len(p) > 2 else p[0] if len(p) > 1 else "root"

    names = []
    for i, b in enumerate(bundles, 1):
        first, last = folder(b["labels"][0]), folder(b["labels"][-1])
        span = first if first == last else f"{first}--{last}"
        names.append(f"{i:02d}_{span}.txt")

    head = (
        "Hearts of Iron IV mod \"World Ablaze\" (repository World-Ablaze/world-ablaze-beta), branch Japan-Rework.\n"
        f"Commit: {commit}\n{subject}\n"
        "Text files only (no images, sounds, models, map/ or interface/equipmentdesigner/).\n"
        "Each file starts with a line \"===== FILE: <path> =====\". The paths are the real paths in the mod.\n"
    )
    for i, (b, name) in enumerate(zip(bundles, names), 1):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(f"Source {i} of {len(bundles)} ({name}). " + head)
            f.write("".join(b["blocks"]))

    with open(os.path.join(out_dir, "00_index.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("Index of the sources. " + head + "\n")
        for b, name in zip(bundles, names):
            f.write(f"## {name}  ({len(b['labels'])} files, {b['words']} words)\n")
            for label in b["labels"]:
                f.write(f"{label}\n")
            f.write("\n")

    print(f"sources: {total} (index + {len(bundles)}), files: {len(files)}")
    for b, name in zip(bundles, names):
        print(f"{b['words']:8d} words {b['bytes']/1e6:5.1f} MB {len(b['labels']):5d} files  {name}")


if __name__ == "__main__":
    main()
