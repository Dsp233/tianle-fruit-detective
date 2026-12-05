"""R1.1 C #177/#183: guard board heading and clarify the legacy reading scenario."""
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from g1_reading_packets import ENTRIES, compact, config, pack, replace_config, sha, unpack

FILES = (*ENTRIES, "qa/index.html", "qa/normal/index.html")
OLD_TITLE = "<h3>${esc(t.context)}</h3>"
NEW_TITLE = "${typeof t.context==='string'&&t.context.trim()?\x60<h3>${esc(t.context)}</h3>\x60:''}"
SAFE_TEXT = (
    ("团团的玩具小车不亮了。","tuán tuán de wán jù xiǎo chē bù liàng le"),
    ("爸爸提醒天乐先别碰电线，只用眼睛观察。","bà ba tí xǐng tiān lè xiān bié pèng diàn xiàn zhǐ yòng yǎn jing guān chá"),
    ("天乐看到连着灯的线头松了，但没有动它。","tiān lè kàn dào lián zhe dēng de xiàn tóu sōng le dàn méi yǒu dòng tā"),
)
Q1_ANSWER = ("连着灯的线", "lián zhe dēng de xiàn")
Q1_PROMPT = ("天乐看到了什么松了？","tiān lè kàn dào le shén me sōng le")
Q1_EXPLANATION = ("原文说连着灯的线头松了，所以选连着灯的线。","yuán wén shuō lián zhe dēng de xiàn tóu sōng le suǒ yǐ xuǎn lián zhe dēng de xiàn")
Q2_PROMPT = ("天乐要把看到的情况告诉爸爸。哪一句有原文依据？","tiān lè yào bǎ kàn dào de qíng kuàng gào su bà ba nǎ yī jù yǒu yuán wén yī jù")
Q2_OPTIONS = (
    ("车灯的灯罩裂了", "chē dēng de dēng zhào liè le"),
    ("车轮掉下来了", "chē lún diào xià lái le"),
    ("连着灯的线头松了", "lián zhe dēng de xiàn tóu sōng le"),
)
Q2_EXPLANATION = ("天乐确实看到了松动的线头。把看到的情况告诉爸爸，不碰电线，请大人处理。","tiān lè què shí kàn dào le sōng dòng de xiàn tóu bǎ kàn dào de qíng kuàng gào su bà ba bù pèng diàn xiàn qǐng dà rén chǔ lǐ")


def registered_text(row, pins):
    s, syllables = row
    it = iter(syllables.split())
    aligned = [next(it) if re.fullmatch(r"[\u3400-\u9fff]", c) else "" for c in s]
    assert next(it, None) is None
    pins[s] = aligned
    return s


def walk(node):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def reading(body):
    original = json.loads(body)
    data = copy.deepcopy(original)
    m, = (x for x in walk(data["diagnostics"]) if x.get("id") == "DX-W01-F3-S")
    assert [q["id"] for q in m["questions"]] == ["DX-W01-F3-S-Q1", "DX-W01-F3-S-Q2"]
    assert [q["answer"] for q in m["questions"]] == [0, 2]
    pins = data["pinyinTexts"]
    paragraphs = [registered_text(x, pins) for x in SAFE_TEXT]
    for panel, text in zip(m["panels"], paragraphs, strict=True):
        panel["text"] = text
    m["text"] = "".join(paragraphs)
    pins[m["text"]] = sum((pins[p] for p in paragraphs), [])
    q1, q2 = m["questions"]
    q1.update(prompt=registered_text(Q1_PROMPT, pins), explanation=registered_text(Q1_EXPLANATION, pins),
              evidence=[registered_text(Q1_ANSWER, pins)])
    q2.update(prompt=registered_text(Q2_PROMPT, pins), explanation=registered_text(Q2_EXPLANATION, pins),
              options=[registered_text(row, pins) for row in Q2_OPTIONS], evidence=[paragraphs[-1]])
    assert q1["options"][0] in m["text"] and q2["options"][2] in m["text"]
    data["compatibility"] = {**data["compatibility"],
        "changedMaterialIds": list(dict.fromkeys([*data["compatibility"].get("changedMaterialIds", []), m["id"]]))}
    if "R2-D046-EXTRA" not in data["compatibility"]["changedMaterialIds"]:
        data["compatibility"]["fromContentHash"] = original["contentHash"]
    data["contentHash"] = sha(compact({k: data[k] for k in ("materials", "lessons", "diagnostics", "courseScope")}))
    data["pinyinHash"] = sha(compact(pins))
    for k in original:
        if k not in ("diagnostics", "pinyinTexts", "compatibility", "contentHash", "pinyinHash"):
            assert data[k] == original[k], k
    return compact(data)


def math(body):
    s = body.decode()
    begin = s.index("function invariantBoard(t)")
    end = s.index("\nfunction ", begin + len("function invariantBoard(t)"))
    block = s[begin:end]
    assert block.count(OLD_TITLE) == 2
    out = (s[:begin] + block.replace(OLD_TITLE, NEW_TITLE) + s[end:]).encode()
    subprocess.run(["node", "--check", "-"], input=out, check=True)
    return out


def build(root):
    read = lambda p: (root / p).read_bytes()
    write = lambda p, b: (root / p).write_bytes(b)
    memo = {}
    for filename in FILES:
        html = read(filename).decode()
        c = config(html)
        for group, key, fix in (("math", "scripts", math), ("reading", "data", reading)):
            rows = c[group][key]
            changed = 0
            for i, row in enumerate(rows):
                body = unpack(row, read)
                if (b"function invariantBoard(t)" not in body if group == "math" else row.get("key") != "__AMC8_READING_DATA"):
                    continue
                changed += 1
                if row["id"] not in memo:
                    after = fix(body)
                    memo[row["id"]] = pack(after, "final-integration", write, kind=row["kind"], key=row.get("key"))
                    assert unpack(memo[row["id"]], read) == after
                rows[i] = memo[row["id"]]
            assert changed == 1, (filename, group, changed)
        write(filename, replace_config(html, c).encode())
    print(json.dumps({old: new["id"] for old,new in memo.items()}, indent=2))


if __name__ == "__main__":
    build(ROOT)
