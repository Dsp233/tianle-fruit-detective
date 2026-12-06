"""C #184: replace four sentence-specific readings; leave text and answers unchanged."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from g1_reading_packets import ENTRIES, compact, config, pack, replace_config, sha, unpack

FIXES = (
    ("R-D040-M", 3, "得到", "de", "dé"),
    ("R-D022-S2", 1, "只是", "zhī", "zhǐ"),
    ("R-D062-S1", 0, "地点", "de", "dì"),
    ("DX-W11-F3-M", None, "两种种子袋", "zhòng", "zhǒng"),
)


def build(root):
    read = lambda p: (root / p).read_bytes()
    write = lambda p, b: (root / p).write_bytes(b)
    entries = {name: read(name).decode() for name in ENTRIES}
    row, = (r for r in config(entries[ENTRIES[0]])["reading"]["data"] if r.get("key") == "__AMC8_READING_DATA")
    data = json.loads(unpack(row, read))
    def records(node):
        if isinstance(node, dict):
            if "id" in node:
                yield node
            for value in node.values():
                yield from records(value)
        elif isinstance(node, list):
            for value in node:
                yield from records(value)
    index = {m["id"]: m for m in records(data) if "title" in m and "questions" in m}
    result = []
    for material, question, target, before, after in FIXES:
        m = index[material]
        text = m["title"] if question is None else m["questions"][question]["explanation"]
        assert text.count(target) == 1
        i = text.index(target) + (1 if question is None else 0)
        pins = data["pinyinTexts"][text]
        assert len(text) == len(pins) and pins[i] == before
        pins[i] = after
        result.append({"material": material, "text": text, "index": i, "from": before, "to": after})
    data["pinyinHash"] = sha(compact(data["pinyinTexts"]))
    body = compact(data)
    new = pack(body, "final-integration", write, kind=row["kind"], key=row["key"])
    assert unpack(new, read) == body
    for name, html in entries.items():
        entry = config(html)
        assert entry["reading"]["data"].count(row) == 1
        entry["reading"]["data"] = [new if r == row else r for r in entry["reading"]["data"]]
        write(name, replace_config(html, entry).encode())
    print(json.dumps({"fixes": result, "old": row["id"], "new": new["id"]}, ensure_ascii=False))


if __name__ == "__main__":
    build(ROOT)
