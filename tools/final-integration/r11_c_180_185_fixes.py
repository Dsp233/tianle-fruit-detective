"""Build a scoped R1.1 C #180/#185 candidate from the exact main baseline."""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from g1_reading_packets import ENTRIES, compact, config, pack, replace_config, sha, unpack

BASE_CSS = "assets/final-integration/31b1f72dc997745fc67683d8bc2ee522c9e16deab204e606a33b6d0e64dcec10.css"
DATA = "5b5b1a5865e6f344b0a41439c7d88b2fde457c09d9682d7fd3896630912e1077"
OLD = "如果停止条件改为“当前数大于 10”，其余不变，需要执行几次？"
NEW = "如果改为“当前数不超过 10 就加 3，当前数大于 10 就停止”，需要执行几次？"
PINYIN = "rú guǒ gǎi wéi dāng qián shù bù chāo guò jiù jiā dāng qián shù dà yú jiù tíng zhǐ xū yào zhí xíng jǐ cì"
CSS = '\n/* C #180: use the submit label foreground for visible pinyin. */\n.rd-app button.rd-primary[data-action="rdSubmit"]:enabled .rd-pinyin{color:inherit}\n'


def build(root):
    def read(path):
        return (root / path).read_bytes()

    def write(path, body):
        (root / path).write_bytes(body)

    baseline_html = {name: read(name).decode() for name in ENTRIES}
    cfg = config(baseline_html[ENTRIES[0]])
    old, = (row for row in cfg["reading"]["data"] if row["id"] == DATA)
    source = json.loads(unpack(old, read))
    revised = copy.deepcopy(source)
    original, = (m for m in source["materials"] if m["id"] == "R2-D046-EXTRA")
    target, = (m for m in revised["materials"] if m["id"] == original["id"])
    question, = (q for q in target["questions"] if q["id"] == "R2-S46-X")
    assert question["prompt"] == question["sourceQuestion"]["prompt"] == OLD
    assert question["options"][question["answer"]] == "4 次"
    assert "当前数还小于 10，就加 3" in target["text"]
    question["prompt"] = question["sourceQuestion"]["prompt"] = NEW
    syllables = iter(PINYIN.split())
    revised["pinyinTexts"][NEW] = [
        next(syllables) if re.fullmatch(r"[\u3400-\u9fff]", c) else "" for c in NEW
    ]
    assert next(syllables, None) is None
    revised["compatibility"] = {
        **source["compatibility"], "fromContentHash": source["contentHash"],
        "changedMaterialIds": [target["id"]],
        "policy": "Retain events and archive only affected sessions under the existing reading upgrade rules.",
    }
    revised["contentHash"] = sha(compact({
        k: revised[k] for k in ("materials", "lessons", "diagnostics", "courseScope")
    }))
    revised["pinyinHash"] = sha(compact(revised["pinyinTexts"]))
    for k in source:
        if k not in ("materials", "pinyinTexts", "compatibility", "contentHash", "pinyinHash"):
            assert source[k] == revised[k], k
    content = compact(revised)
    packet = pack(content, "final-integration", write, kind=old["kind"], key=old["key"])
    assert unpack(packet, read) == content
    css = read(BASE_CSS) + CSS.encode()
    css_path = f"assets/final-integration/{sha(css)}.css"
    write(css_path, css)
    for name, html in baseline_html.items():
        entry = config(html)
        assert entry["reading"]["data"].count(old) == 1 and html.count(BASE_CSS) == 1
        entry["reading"]["data"] = [packet if d == old else d for d in entry["reading"]["data"]]
        write(name, replace_config(html, entry).replace(BASE_CSS, css_path).encode())
    steps = [1]
    while steps[-1] <= 10:
        steps.append(steps[-1] + 3)
    assert steps == [1, 4, 7, 10, 13]
    print(json.dumps({"question": question["id"], "steps": steps, "answerIndex": question["answer"],
                      "css": css_path, "readingData": packet["id"], "entries": ENTRIES}))


if __name__ == "__main__":
    build(ROOT)
