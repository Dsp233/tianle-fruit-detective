"""Verify a GitHub test merge against the accepted release or rollback tree."""

import argparse
import json
import re
import subprocess


REFERENCE = "1ffdc58e6c748434efba37f1b7b1556156694923"
# Independently validated #86 after #88; exact frozen product-tree identity.
APPROVED_G1 = "76709a9058bf4e940dadabcf5f13e2c4603e666b"
# Proposed exact successor identities. Activate only after integration acceptance.
APPROVED_M = "cd34e02035d7bc62cbde9a4a39b1a0dac7492709"
APPROVED_W2 = "2a94f29d5f0b47a7c80f503d6479ce5d4332430c"
APPROVED_PF = "6a8b7ea235154223bc78a9961d20d9c77b7ecf20"
APPROVED_R11_C = "27138591a1f8d050abfb66fb3411d8922dfca584"
APPROVED_R11_C_TEACHING = "68411c7a540857f60e2c11f6ac290082799b521d"
APPROVED_R11_C_139 = "095b8ae98c83d8640d7040631e799d3f622d2a4c"
APPROVED_R11_C_142 = "b1387c4e7dac83a0f5ad64b77d8c8879c964538d"
APPROVED_R11_C_145 = "91624bc3ee1432746a105a789e78832b8a55b1a4"
APPROVED_R11_C_148 = "ad53557d0f8c336cb46d9ae42a41aabeb865b232"
APPROVED_R11_C_148_DELTA = "e25796b6b88ad67306432fdf6cdc2722875dba4c"
APPROVED_R11_C_153_154 = "1e1b78511c377dffc496eb4fb2525697b077096b"
APPROVED_R11_C_155 = "1548fdc805c5b1331a5921eda5e9fe73eb59d2b4"
APPROVED_R11_C_160 = "b636d1d342dacee200a2ec07b25a23389be992fd"
APPROVED_R11_C_163_164 = "aca5c43018a24937c7787b8c1ccfd7fa5bdec3b0"
APPROVED_R11_C_167_169 = "46f97e1d19b3699e404076c116e8f785d2dc78ec"
APPROVED_R11_C_170 = "6582bc56a8c2cffbca9b7b08913462d3dee7abb9"
APPROVED_R11_C_167_RETURNED = "d753e541afe454798d3bfb362e013ab6495c3eb5"
APPROVED_R11_C_DEC05 = "f30ea7b37ea882251b1925325af158c1e0eedb7c"
APPROVED_R11_C_DEC06 = "28070a6676ae8afc7db154bcb12888851e3dbb9d"
APPROVED_R11_C_DEC06_FEEDBACK = "e4a5a6db022d3249e31959d7e8a4bbb9010eba34"
APPROVED_R11_C_DEC06_UI = "e6e02f45d0633fa282dccbb22e021faf108be8ed"
APPROVED_R11_C_DEC06_ORDER_AX = "53dc2c89c0ce83485839a8b920f469e1b98b4e47"
APPROVED_R11_C_DEC06_2025_02_AX = "a225ebe1dc73104d815d9c23724e26298a32b5cb"
APPROVED_R11_C_DEC06_IDLE_REVIEW = "dab3aadb38068bc74ff9ee641377b63a901f0f8d"
APPROVED_R11_C_DEC06_DAY84_PINYIN = "5d48b44b97d3602427bcaf60855298a8efa86bbc"
APPROVED_R11_C_DEC06_FOUR_HINT10 = "1c8fae30c1a4175952f7752e865542eb2b734eb6"
APPROVED_R11_C_DEC06_DAY83_CHARACTER = "80a08f5e6078ffce4c227c1a53a2c3d79c0035bf"
APPROVED_R11_C_DEC06_DAY75_PANEL = "b051c41cc2a4088d53a9e5a0d43b0debef56664b"
APPROVED_R11_C_DEC06_RD10_SCOPE = "57cd2075b4e3c206786cf5278bb69d16548708cd"
APPROVED_R11_C_DEC06_RD10_REMAINING_CONTEXT = "0bb980d3cbf75fc8277d6172839b4c3454137d8e"
APPROVED_R11_C_DEC06_VNL_2000_24 = "bd6ebf969fc3bdd6570a73f3b97bbd0a5e78665d"
APPROVED_R11_C_RD19_DAY49_PANEL2 = "6f9577d695af506266f499998f11e7912ee4493a"
APPROVED_R11_C_C03_DAY72_BLANK_CARD = "db2e7c36f22a259c956fc42f61989ad21ff60d9d"
APPROVED_R11_C_C03_DAY29_RESERVE_PINYIN = "4442ec616471cc13fe4b18a56906d97e452e36f7"
APPROVED_R11_C_C03_DAY72_RESERVE_LIGHT_TONE = "68ad506e12c66f8edd478f180d68597284b0f6a5"
APPROVED_R11_C_C03_DAY51_DAY58_LIGHT_TONE = "3fa8fb3bca71afea0365eaaac8f27b1836603dba"
APPROVED_R11_C_C03_DAY64_DAY72_Q3_TONE = "ff774a740174e67e73b87d8ff154bba713f695ac"
APPROVED_R11_C_C03_DAY66_DAY71_LIGHT_TONE = "c89089a56e40934f5db3e992d7cb9ea459eaa227"
APPROVED_R11_C_C03_DAY43_FEEDBACK_LIGHT_TONE = "b1b55c196d3d14ad6c8d4c8be37c84588178177c"
APPROVED_R11_C_FIVE_H2_DOCUMENTED_QA = "8ec6d0dfefd5049312bdbde073d8c8b42a0a5e34"
APPROVED_R11_C_DAY75_READ_DONE_CONTRAST = "f4e86d438dd2f54fb2a7a998e71cc09e2aac71b3"
APPROVED_R11_C_FOUR_EXACT_QA_VARIANT_SOLUTIONS = "be16ac7f44ef7d76a76677024dcc8afab410369b"
APPROVED_R11_C_A0402_ORDINARY_DEMO = "a98266d1291c2473a21031869602dc4a256e90b2"
APPROVED_DAY1_OPTION_ACCESSIBLE_NAME = "7a9fa0f4beb238330d233f3af8437d59abd9cd71"
APPROVED_ORDINARY_REVERSE_DIGITS_SINGLE_H2 = "41001622f5ee1f160097e2869531ec0c05c121d4"
APPROVED_R11_C_READING_PAUSE_KEYBOARD_FOCUS = "21dadfb0b4e79c7ed9b3ea0206ea741e997c6299"
APPROVED_R11_C_ORDINARY_DIGIT_GAP_H2_AFTER_READING_FOCUS = "c8dc8a64a691804ad6f0c42eab6541fef81c28c6"
APPROVED_R11_C_DAY36_EXACT_OPTION_SPEAKER_NAMES = "bcbbd33a323d1b3ee64914d2ebd5800fe4ed1797"
APPROVED_R11_C_REVERSE_DIGITS_FINAL_TWO_H2 = "9c7884db5ebe81bad5c9ba8ae0ad30d3cb626050"
APPROVED_R11_C_READING_PAUSE_PRIMARY_PINYIN_CONTRAST = "239f650161b58fefea48a1408bc4fe5e11b1bf18"
APPROVED_R11_C_C03_R0205_Q16_COMPOSED = "cbdd1a7be49cae6652c09674547f27ebf6cfe452"
APPROVED_R11_C_Q16_DAY3_QUIZ_KEYBOARD_FOCUS = "b24ca2dd4b70d7a3fdfca5d2eba33dcfd21ffde9"
APPROVED_R11_C_Q16_DAY3_DRAFT_FOCUS_I0051_QA_LABEL = "7257230d7b65324649d5f9055957e1db7ec63b35"
APPROVED_R11_C_Q16_DAY3_FEEDBACK_NEXT_I0141_QA = "d409747d829db1cd68b67392f74ca3973f58aeed"
APPROVED_R11_C_Q16_EXACT_G02_SETTLED_KEYBOARD_FOCUS = "33055762bb790332d606f40e6766f1eca8cebbbe"
APPROVED_R11_C_ANGLE_FINAL_NODE_QA = "1e2ff63c94ca4ddc36b55cdc92485ca7cdce497b"
APPROVED_R11_C_SCORE_TRAINING_VARIANT_PROOF = "4bb24c789dd916f1f9feb1979527efdd0e510da8"
APPROVED_R11_C_ORDINARY_WEIGHTED_TERMINAL = "471e14b5194fb4da91af415681d288bf614d033b"
APPROVED_R11_C_HINT10_QA_AREA_SEMIPERIMETER = "9b556ac0701ffc12cd599447bd55d7310712a2b8"
APPROVED_R11_C_HINT10_QA_WITHHELD_SHARE_BORDER_ROW = "ab960a15a0240ce2c674e04bfb70e414b9f3296f"
APPROVED_R11_C_HINT10_QA_FOUR_NODE_RELATIONS = "6a4c1c4bb676f42bc424c923f6ecf119d9eb9494"
APPROVED_SUCCESSORS = (APPROVED_M, APPROVED_W2, APPROVED_PF, APPROVED_R11_C, APPROVED_R11_C_TEACHING, APPROVED_R11_C_139, APPROVED_R11_C_142, APPROVED_R11_C_145, APPROVED_R11_C_148, APPROVED_R11_C_148_DELTA, APPROVED_R11_C_153_154, APPROVED_R11_C_155, APPROVED_R11_C_160, APPROVED_R11_C_163_164, APPROVED_R11_C_167_169, APPROVED_R11_C_170, APPROVED_R11_C_167_RETURNED, APPROVED_R11_C_DEC05, APPROVED_R11_C_DEC06, APPROVED_R11_C_DEC06_FEEDBACK, APPROVED_R11_C_DEC06_UI, APPROVED_R11_C_DEC06_ORDER_AX, APPROVED_R11_C_DEC06_2025_02_AX, APPROVED_R11_C_DEC06_IDLE_REVIEW, APPROVED_R11_C_DEC06_DAY84_PINYIN, APPROVED_R11_C_DEC06_FOUR_HINT10, APPROVED_R11_C_DEC06_DAY83_CHARACTER, APPROVED_R11_C_DEC06_DAY75_PANEL, APPROVED_R11_C_DEC06_RD10_SCOPE, APPROVED_R11_C_DEC06_RD10_REMAINING_CONTEXT, APPROVED_R11_C_DEC06_VNL_2000_24, APPROVED_R11_C_RD19_DAY49_PANEL2, APPROVED_R11_C_C03_DAY72_BLANK_CARD, APPROVED_R11_C_C03_DAY29_RESERVE_PINYIN, APPROVED_R11_C_C03_DAY72_RESERVE_LIGHT_TONE, APPROVED_R11_C_C03_DAY51_DAY58_LIGHT_TONE, APPROVED_R11_C_C03_DAY64_DAY72_Q3_TONE, APPROVED_R11_C_C03_DAY66_DAY71_LIGHT_TONE, APPROVED_R11_C_C03_DAY43_FEEDBACK_LIGHT_TONE, APPROVED_R11_C_FIVE_H2_DOCUMENTED_QA, APPROVED_R11_C_DAY75_READ_DONE_CONTRAST, APPROVED_R11_C_FOUR_EXACT_QA_VARIANT_SOLUTIONS, APPROVED_R11_C_A0402_ORDINARY_DEMO, APPROVED_DAY1_OPTION_ACCESSIBLE_NAME, APPROVED_ORDINARY_REVERSE_DIGITS_SINGLE_H2, APPROVED_R11_C_READING_PAUSE_KEYBOARD_FOCUS, APPROVED_R11_C_ORDINARY_DIGIT_GAP_H2_AFTER_READING_FOCUS, APPROVED_R11_C_DAY36_EXACT_OPTION_SPEAKER_NAMES, APPROVED_R11_C_REVERSE_DIGITS_FINAL_TWO_H2, APPROVED_R11_C_READING_PAUSE_PRIMARY_PINYIN_CONTRAST, APPROVED_R11_C_C03_R0205_Q16_COMPOSED, APPROVED_R11_C_Q16_DAY3_QUIZ_KEYBOARD_FOCUS, APPROVED_R11_C_Q16_DAY3_DRAFT_FOCUS_I0051_QA_LABEL, APPROVED_R11_C_Q16_DAY3_FEEDBACK_NEXT_I0141_QA, APPROVED_R11_C_Q16_EXACT_G02_SETTLED_KEYBOARD_FOCUS, APPROVED_R11_C_ANGLE_FINAL_NODE_QA, APPROVED_R11_C_SCORE_TRAINING_VARIANT_PROOF, APPROVED_R11_C_ORDINARY_WEIGHTED_TERMINAL, APPROVED_R11_C_HINT10_QA_AREA_SEMIPERIMETER, APPROVED_R11_C_HINT10_QA_WITHHELD_SHARE_BORDER_ROW, APPROVED_R11_C_HINT10_QA_FOUR_NODE_RELATIONS)
ROLLBACK = "05f73af21ddf35134bb7c5e598cd75845e82baf2"
REHEARSAL_BASE = "a25e0fbe7857b3b12ab5aef3a8ad6c79d285b78a"
REHEARSAL = "codex/g1-production-gate-rehearsal-20261119"
CONTROL_FILES = {
    ".github/workflows/amc8-production-gate.yml",
    ".github/workflows/amc8-controlled-pages.yml",
    ".github/workflows/g1-bootstrap-integrity.yml",
    "code-review/G1/production_gate.py",
    "code-review/G1/auto_release.py",
    "code-review/G1/test_auto_release.py",
    "code-review/G1/test_production_gate.py",
    "docs/engineering/governance/G1_PRODUCTION_GATE.md",
    "docs/engineering/governance/G1_AUTOMATION_HANDOFF.md",
}


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def changed_paths(base, candidate):
    return set(git("diff", "--no-renames", "--name-only", "-z", base, candidate, "--").split("\0")[:-1])


def product_drift(reference, candidate):
    return changed_paths(reference, candidate) - CONTROL_FILES


def verify(target, base, head, merge):
    if any(not re.fullmatch(r"[0-9a-f]{40}", sha) for sha in (base, head, merge)):
        raise ValueError("Expected full Git commit SHAs")
    parents = git("show", "-s", "--format=%P", merge).split()
    if parents != [base, head]:
        raise ValueError("Test merge parents differ from this pull request base and head")
    if target == "main":
        control_changes = changed_paths(base, merge) & CONTROL_FILES
        if control_changes:
            raise ValueError("Production control changes require a separately reviewed policy update")
    elif target != REHEARSAL or base != REHEARSAL_BASE:
        raise ValueError("Unexpected rehearsal base")

    # Accept only byte-identical product trees. Engineering policy paths remain
    # separately reviewed; this does not create a general W1 path exemption.
    reference = APPROVED_G1
    action = "release"
    drift = product_drift(APPROVED_G1, merge)
    if drift:
        if not product_drift(REFERENCE, merge):
            reference = REFERENCE
            drift = set()
        elif not product_drift(ROLLBACK, merge):
            reference = ROLLBACK
            action = "rollback" if product_drift(ROLLBACK, base) else "baseline"
            drift = set()
    if drift:
        for successor in APPROVED_SUCCESSORS:
            if not product_drift(successor, merge):
                reference = successor
                drift = set()
                break
    if drift:
        raise ValueError("Changes outside the accepted Git tree: " + ", ".join(sorted(drift)))

    return {"result": "PASS", "action": action, "target": target, "reference": reference, "base": base,
            "head": head, "testMerge": merge, "tree": git("rev-parse", f"{merge}^{{tree}}").strip()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("target", "base", "head", "merge"):
        parser.add_argument("--" + field, required=True)
    args = parser.parse_args()
    try:
        result = verify(args.target, args.base, args.head, args.merge)
    except (ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"AMC8 production gate rejected: {exc}\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
