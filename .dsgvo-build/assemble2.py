#!/usr/bin/env python3
"""Assemble dsgvo/dsgvo-agb.md and patch dsgvo/dsgvo-avv-vendors.md."""
import importlib.util
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("collection", ROOT / "tools" / "collection.py")
col = importlib.util.module_from_spec(spec)
sys.modules["collection"] = col
spec.loader.exec_module(col)

UPDATED = "2026-10-30"
AGB = {
    "name": "dsgvo-agb",
    "description": "AGB reviewer for non-SaaS businesses under German law: general terms for classic commerce, online shops and retail, trades, agencies and service companies \u2014 AGB-Kontrolle per \u00a7\u00a7 305-310 BGB, consumer-protection duties where customers are Verbraucher (Button-L\u00f6sung \u00a7 312j BGB, Widerrufsbelehrung \u00a7\u00a7 355-357 BGB, price display per PAngV), delivery, Eigentumsvorbehalt, Gew\u00e4hrleistung and liability clauses, and payment terms including optional Paddle/Stripe/PayPal provider notes. Use whenever the user shares or drafts AGB, shop terms, Lieferbedingungen or service terms for a non-SaaS business. For SaaS and subscription-software terms use the companion skill dsgvo-agb-saas.",
    "relations": "dsgvo-agb-saas, dsgvo-avv-vendors, dsgvo-impressum-dse, support-legal-compliance-checker",
    "metadata": {
        "category": "dsgvo",
        "display-name": "AGB (Allgemeine Gesch\u00e4ftsbedingungen)",
        "source-file": "dsgvo/dsgvo-agb.md",
        "updated": UPDATED,
        "color": "#4338CA",
        "vibe": "Terms that match how the business actually delivers, checked clause by clause.",
    },
}
PAYMENT_PATH = "references/payment-prozessoren.md"
PAYMENT_ANCHOR = col.resource_anchor(PAYMENT_PATH)


def clean_prose(text: str) -> str:
    lines = [line.rstrip(" \t") for line in text.splitlines()]
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines) + "\n"


def assemble_agb() -> None:
    base = ROOT / ".dsgvo-build" / "dsgvo-agb"
    body = clean_prose((base / "body.md").read_text(encoding="utf-8"))
    res_dir = base / "resources"
    res_files = sorted(p for p in res_dir.rglob("*") if p.is_file())
    links, blocks = [], []
    for f in res_files:
        rel = f.relative_to(res_dir).as_posix()
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        blocks.append(col.render_resource(rel, text))
        links.append((rel, col.resource_anchor(rel)))
    listing = "".join(f"- [`{rel}`](#{anchor})\n" for rel, anchor in links)
    tail = ('\n<a id="embedded-resources"></a>\n\n## Embedded resources\n\n'
            + "Each fenced block below is a complete UTF-8 resource, not a summary. The block metadata "
              "supports integrity checks and explicit scratch-directory materialization. Edit resource "
              "contents only deliberately; then use `reseal` and inspect the diff.\n\n"
            + listing + "\n" + "\n".join(blocks))
    if len(AGB["description"]) > 1024:
        raise SystemExit(f"description too long: {len(AGB['description'])}")
    items = AGB["relations"].split(", ")
    assert items == sorted(set(items)), "relations not sorted"
    header = col.render_header(AGB)
    out = ROOT / "dsgvo" / "dsgvo-agb.md"
    out.write_text(header + "\n" + body + tail, encoding="utf-8", newline="\n")
    print(f"wrote dsgvo/dsgvo-agb.md ({len(res_files)} resources)")


def patch_avv() -> None:
    target = ROOT / "dsgvo" / "dsgvo-avv-vendors.md"
    text = target.read_text(encoding="utf-8")
    snippet = clean_prose((ROOT / ".dsgvo-build" / "dsgvo-avv-vendors" / "avv-body-snippet.md").read_text(encoding="utf-8"))
    res_text = (ROOT / ".dsgvo-build" / "dsgvo-avv-vendors" / "resources" / PAYMENT_PATH).read_text(encoding="utf-8").rstrip("\n")

    # 1. body snippet before the Disclaimer section
    marker = "\n## Disclaimer\n"
    assert text.count(marker) == 1, "Disclaimer marker"
    text = text.replace(marker, "\n" + snippet + marker)

    # 2. listing entry after the drittlandtransfer line
    list_line = "- [`references/drittlandtransfer.md`](#resource-6430edabe690ee49)\n"
    assert text.count(list_line) == 1, "listing line"
    text = text.replace(list_line, list_line + f"- [`{PAYMENT_PATH}`](#{PAYMENT_ANCHOR})\n")

    # 3. resource block appended after the last resource block
    block = (f'\n<a id="{PAYMENT_ANCHOR}"></a>\n\n### `{PAYMENT_PATH}`\n\n'
             + col.RESOURCE_START
             + '{"path":"%s","encoding":"utf-8","bytes":0,"sha256":"0"}' % PAYMENT_PATH
             + col.RESOURCE_END + "\n````markdown\n" + res_text + "\n````\n")
    if not text.endswith("\n"):
        text += "\n"
    text = text + block
    target.write_text(text, encoding="utf-8", newline="\n")
    print("patched dsgvo/dsgvo-avv-vendors.md (snippet + resource block)")


if __name__ == "__main__":
    assemble_agb()
    patch_avv()
