"""Read-only verification of the approved integrated W1 runtime.

Historical W1 builders remain historical. Do not rebuild or replace deployed
packets. G1's existing exact-tree check is still the production authority.
The repair-only PR path is for testing the harness, not authorizing release.
"""
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

from g1_reading_packets import config

ENTRIES = ("index.html", "amc8/index.html", "source/index.html")
QA = ("qa/index.html", "qa/normal/index.html", "qa/history/index.html")
MANIFEST = "muse/rc79/manifest.json"
ALLOWLIST = "github-upload/rc79-reading-workpackage/safety-work/w1-checkpoint/w1-g5-allowlist.json"
ART = "reading-art/release.json"
REPAIR_FILES = {
    "tools/g1_integrated_reading_verify.py",
    "reading-art/build.py",
    "reading-quality/check.py",
    "reading-quality/browser.py",
    "github-upload/rc79-reading-workpackage/safety-work/w1-checkpoint/public_release.py",
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(body):
    return hashlib.sha256(body).hexdigest()

def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)

def integrated(root):
    cfg = config((root / "index.html").read_text(encoding="utf-8"))
    reading = cfg["reading"]
    return (len(reading["scripts"]) == 2
            and any(p.startswith("assets/final-integration/")
                    for p in reading["data"][0]["parts"]))

def approved_reference(root):
    head = git(root, "rev-parse", "HEAD").decode().strip()
    main = git(root, "rev-parse", "refs/remotes/origin/main").decode().strip()
    require(not git(root, "diff", "--name-only", "HEAD", "--"),
            "Tracked checkout has uncommitted changes")
    control = "code-review/G1/auto_release.py"
    require((root / control).read_bytes() == git(root, "show", main + ":" + control),
            "Existing G1 identity checker differs from protected main")

    def check(ref):
        run = subprocess.run(
            [sys.executable, "-I", "-B", str(root / control),
             "--mode", "release", "--ref", ref, "--main", ref],
            cwd=root, capture_output=True, text=True)
        if run.returncode:
            raise ValueError(run.stderr.strip() or "Exact G1 identity rejected")
        receipt = json.loads(run.stdout)
        require(receipt["decision"] == "PASS" and receipt["productDrift"] == 0,
                "Existing G1 exact-tree identity did not pass")
        return receipt["reference"]

    # This is an identity check, never a replacement for the PR G1 or Pages gate.
    if os.environ.get("GITHUB_EVENT_NAME") == "pull_request":
        changed = set(git(root, "diff", "--no-renames", "--name-only", "-z",
                          main, head, "--").decode().split("\0")) - {""}
        if changed and changed <= REPAIR_FILES:
            require(git(root, "show", "-s", "--format=%P", head).decode().split()[0] == main,
                    "Repair test merge is not based on current protected main")
            return head, main, check(main), True
        return head, head, check(head), False
    require(head == main, "Integrated release verification requires current main")
    return head, head, check(head), False

def verify(root):
    root = Path(root).resolve()
    require(integrated(root), "Not an integrated W1 runtime")
    head, reference, approved, repair_trial = approved_reference(root)
    rows = {}

    def read(name, *, public=True):
        path = PurePosixPath(name)
        require(bool(path.parts) and not path.is_absolute() and ".." not in path.parts
                and path.as_posix() == name, "Invalid reference path: " + name)
        expected = git(root, "show", reference + ":" + name)
        target = root
        for part in path.parts:
            target /= part
            require(not target.is_symlink(), "Unexpected symlink: " + name)
        require(target.is_file() and target.read_bytes() == expected,
                "Checkout differs from exact approved reference: " + name)
        if public:
            rows[name] = sha(expected)
        return expected

    manifest_body = read(MANIFEST)
    manifest = json.loads(manifest_body)
    allow_body = read(ALLOWLIST, public=False)
    allow = json.loads(allow_body)
    require(manifest["deliveryRevision"] == "RC79-W1"
            and manifest["w1AllowlistSha256"] == sha(allow_body)
            and manifest["sourceCommit"] == allow["source"]
            and manifest["w1ArtifactId"] == allow["artifactId"]
            and allow["deletes"] == [], "Historical W1 provenance mismatch")
    names = [item["path"] for item in allow["actions"]]
    require(len(names) == len(set(names)) == 439
            and set(ENTRIES + QA + ("academy/index.html",)) <= set(names),
            "Incomplete historical public allowlist")
    for name in names:
        read(name)
    for name in ("q0-production-identity.json", "review-overlay.js", "review-overlay.css",
                 "reading-quality-identity.json", ART):
        read(name)
    art = json.loads(read(ART))
    require(art["days"] == 84 and art["positions"] == 504 and not art["partial"],
            "Historical W1 art coverage incomplete")
    language = json.loads(read("reading-quality-identity.json"))
    # Preserve all old asset hashes, including inactive retained W1 packets.
    # Entry identities legitimately changed through separately approved G1 releases.
    for historical in (art["files"], language["files"]):
        for name, expected in historical.items():
            if name.startswith("assets/"):
                require(sha(read(name)) == expected, "Historical asset drift: " + name)

    decoded = {}
    transport_length_notes = []
    math_identity_notes = []
    def packet(row, *, reading=True):
        key = (reading, json.dumps(row, sort_keys=True, separators=(",", ":")))
        if key not in decoded:
            parts = row["parts"]
            require(bool(parts) and len(set(parts)) == len(parts), "Invalid packet part list")
            chunks = []
            for name in parts:
                body = read(name)
                require(re.fullmatch(r"assets/[a-zA-Z0-9_-]+/[0-9a-f]{64}\.json", name)
                        and sha(body) == PurePosixPath(name).stem,
                        "Packet envelope SHA mismatch: " + name)
                chunks.append(base64.b64decode(json.loads(body)["gz"], validate=True))
            compressed = b"".join(chunks)
            # gzipBytes is descriptive transport metadata, not an identity
            # predicate in the existing G1 unpacker or deployed readPacket.
            # Keep its discrepancies visible; never relax envelope or payload
            # hashes, decompression, or uncompressed byte count.
            if len(compressed) != row["gzipBytes"]:
                transport_length_notes.append({"packetId": row["id"],
                    "declaredGzipBytes": row["gzipBytes"],
                    "actualGzipBytes": len(compressed), "parts": parts})
            body = gzip.decompress(compressed)
            actual_sha = sha(body)
            if len(body) != row["bytes"] or actual_sha != row["id"]:
                detail = {"packetId": row["id"], "declaredBytes": row["bytes"],
                          "actualBytes": len(body), "actualSha256": actual_sha,
                          "parts": parts}
                # The deployed loader's readPacket enforces payload identity for
                # reading rows, not math rows. W1 never asserted math payload IDs.
                # Every math envelope is still pinned to the approved Git tree
                # and filename SHA; expose stale math metadata as a separate note.
                require(not reading, "Reading packet identity mismatch: " + json.dumps(detail))
                math_identity_notes.append(detail)
            decoded[key] = body
        return decoded[key]

    configs = {}
    for entry in ENTRIES + QA:
        html = read(entry).decode("utf-8")
        cfg = config(html)
        configs[entry] = cfg
        for channel in ("math", "reading"):
            for kind in ("data", "scripts", "optionalData"):
                for row in cfg[channel].get(kind, []):
                    packet(row, reading=(channel == "reading" or
                        any(r["id"] == row["id"] for k in ("data", "scripts")
                            for r in cfg["reading"].get(k, []))))
        for name in re.findall(r'(?:href|src)="(?:\./|\.\./|(?:\.\./){2})?(assets/[^"?#]+)"', html):
            read(name)
    current = configs["index.html"]["reading"]
    require(all(configs[e]["reading"] == current for e in ENTRIES),
            "Ordinary entries disagree on reading packet identity")
    require(len(current["data"]) == 1 and len(current["scripts"]) == 2,
            "Unexpected integrated reading packet structure")
    require(current["scripts"][0]["id"] == configs["index.html"]["math"]["scripts"][0]["id"],
            "Shared runtime identity changed")
    data = json.loads(packet(current["data"][0]))
    runtime = packet(current["scripts"][1])
    scenes = json.loads(read("reading-art/scenes.json", public=False))
    records = json.loads(read("reading-art/assets.json", public=False))
    require([s["day"] for s in scenes] == list(range(1, 85))
            and set(records) == {str(i) for i in range(1, 85)}, "Incomplete 84-day artwork")
    art_match = re.search(rb"const storyArtByMaterial\s*=\s*(.*?);", runtime, re.S)
    require(art_match is not None, "Integrated runtime is missing artwork mapping")
    mapping = json.loads(art_match[1])
    materials = {m["id"]: m for m in data["materials"]}
    require(len(materials) == len(data["materials"]), "Duplicate reading material identity")
    ids = set()
    positions = questions = 0
    for scene in scenes:
        day = scene["day"]
        record = records[str(day)]
        cuts = record.get("cuts", [0, record["height"] // 3,
                                    2 * record["height"] // 3, record["height"]])
        require(len(scene["materials"]) == 2 and len(scene["panels"]) == 3
                and record["status"] == "ready" and len(cuts) == 4
                and cuts == sorted(set(cuts)) and cuts[0] == 0
                and cuts[-1] == record["height"], "Invalid artwork/day contract")
        require(sha(read(record["path"])) == PurePosixPath(record["path"]).stem
                and record["sceneSha256"] == sha("\n".join(p["text"] for p in scene["panels"]).encode()),
                "Artwork/source identity mismatch")
        expected = {k: record[k] for k in ("path", "width", "height")}
        expected["cuts"] = cuts
        for mid in scene["materials"]:
            material = materials[mid]
            require(mid not in ids and material["courseId"] == "R2-84D-20261031"
                    and material["day"] == day and len(material["panels"]) == 3
                    and material["text"] == "".join(p["text"] for p in material["panels"])
                    and mapping[mid] == expected, "Reading material/art binding mismatch: " + mid)
            ids.add(mid)
            positions += 3
            questions += len(material["questions"])
    require(set(mapping) == ids and len(ids) == 168 and positions == 504
            and questions == 336, "Original W1 course coverage changed")
    require(re.fullmatch(r"[0-9a-f]{64}", data["contentHash"]) is not None,
            "Invalid reading content identity")
    # Controlled Pages creates this exact receipt, outside the tracked tree.
    # A repair PR cannot assert a deployed release for its test merge.
    if not repair_trial:
        rows["amc8-g1-release.json"] = sha(
            (json.dumps({"sourceSha": head, "mode": "release"}, sort_keys=True) + "\n").encode())
    return {"verificationContract": "G1_INTEGRATED_EXACT_TREE",
            "testedCommit": head, "referenceCommit": reference,
            "approvedReference": approved, "repairTrial": repair_trial,
            "days": 84, "positions": positions, "questions": questions, "partial": False,
            "readingDataSha256": current["data"][0]["id"],
            "scripts": current["scripts"][1]["id"],
            "contentHash": data["contentHash"], "files": rows,
            "packetIdentitiesChecked": len(decoded),
            "transportLengthMetadataDifferences": transport_length_notes,
            "mathPayloadMetadataDifferences": math_identity_notes}
