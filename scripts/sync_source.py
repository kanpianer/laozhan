#!/usr/bin/env python3
"""Sync the 老站 (noble) + 机场 (airport) categories from kanpianer/jk.bxkp.org into this site.

Source of truth for the site list: links-map.json in kanpianer/jk.bxkp.org,
entries with category in ("noble", "airport"), excluding anchor entries.
Curated details (founding year, packages, announcement, contacts) live in
data/details.json and are maintained by the periodic AI verification.
Only sites whose >4-year operation is verified are published; the rest are
listed in data/pending.json so nothing unverified reaches the page.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_URL = "https://raw.githubusercontent.com/kanpianer/jk.bxkp.org/main/links-map.json"
ANCHOR_SLUGS = {"old"}
MIN_YEARS = 4
DATA_START = "/* LAOZHAN_DATA_START */"
DATA_END = "/* LAOZHAN_DATA_END */"


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def fetch_source(source_file: str | None) -> dict:
    if source_file:
        return json.loads(Path(source_file).read_text(encoding="utf-8"))
    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "laozhan-sync"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def clean_name(title: str) -> str:
    """Source titles carry recommendation markers (!/#); strip them for display."""
    return title.lstrip("!#").strip()


def is_verified(detail: dict, today: date) -> bool:
    if not detail.get("yearsVerified"):
        return False
    founded_date = detail.get("foundedDate")
    if founded_date:
        try:
            return date.fromisoformat(founded_date) <= today - timedelta(days=365 * MIN_YEARS + 1)
        except ValueError:
            return False
    founded = detail.get("foundedYear")
    return isinstance(founded, int) and today.year - founded > MIN_YEARS


def recheck_at(detail: dict) -> str | None:
    """下次复核日期：该机场运营满 4 年之日（站长 2026-12-29 规则，取代半年复核）。
    已核实的运营时间信息记在 details 的 foundedDate/foundedYear/verifiedAt；
    foundedDate 精确到日 -> 满 4 年次日；只有年份 -> foundedYear+5 年 1 月 1 日
    （与发布规则 today.year-foundedYear>4 对齐）；创立时间未知 -> None，
    等有新证据时再核实。details 显式 recheckAt 优先。"""
    if detail.get("recheckAt"):
        return detail["recheckAt"]
    founded_date = detail.get("foundedDate")
    if founded_date:
        try:
            d = date.fromisoformat(founded_date)
        except ValueError:
            return None
        try:
            return date(d.year + MIN_YEARS, d.month, d.day).fromordinal(
                date(d.year + MIN_YEARS, d.month, d.day).toordinal() + 1).isoformat()
        except ValueError:  # 2 月 29 日创立
            return date(d.year + MIN_YEARS, 3, 1).isoformat()
    founded = detail.get("foundedYear")
    if isinstance(founded, int):
        return date(founded + MIN_YEARS + 1, 1, 1).isoformat()
    return None


# 站长指定排序：Miaona、rancho、魔戒、狗狗加速、MESL、EdNovas云、白月光、Bitz Net、薯条、CitrusLab、FTQ 居中；
# 未列出的新站排在最后（保持数据源顺序）。
SITE_ORDER = ['glados', 'tag', 'oix', 'cmy', 'jms', 'ba', 'easy', 'godetia', 'wgc', 'miao', 'rancho', 'mj', 'gg', 'mesl', 'edn', 'st', 'bitz', 'byg', 'cl', 'ftq', 'cherry', 'mie', 'kjx', 'yzhx', 'maying', 'an', 'nexitally', 'amytelecom', 'flowercloud']


def build(source: dict, details: dict, today: date) -> tuple[dict, list[dict]]:
    sites, pending = [], []
    for slug, entry in source.items():
        if entry.get("category") not in ("noble", "airport") or slug in ANCHOR_SLUGS:
            continue
        detail = details.get(slug, {})
        site = {
            "slug": slug,
            "name": detail.get("name") or clean_name(entry.get("title", slug)),
            # 访问/购买走家宽导航短链 jiakuan.link/<slug>；简介里的官网显示真实官网。
            # 站长手工收录站可在 details 里指定 visitUrl（短链或官网）。
            "visitUrl": detail.get("visitUrl") or f"https://jiakuan.link/{slug}",
            "officialUrl": detail.get("officialUrl"),
            "foundedYear": detail.get("foundedYear"),
            "foundedDate": detail.get("foundedDate"),
            "predecessor": detail.get("predecessor"),
            "entitySince": detail.get("entitySince"),
            "intro": detail.get("intro", ""),
            "packages": detail.get("packages", []),
            "announcement": detail.get("announcement"),
            "contacts": detail.get("contacts", {}),
            "verifiedAt": detail.get("verifiedAt"),
        }
        if is_verified(detail, today):
            sites.append(site)
        else:
            pending.append(
                {
                    "slug": slug,
                    "name": site["name"],
                    "foundedYear": detail.get("foundedYear"),
            "foundedDate": detail.get("foundedDate"),
            "predecessor": detail.get("predecessor"),
            "entitySince": detail.get("entitySince"),
                    "reason": detail.get("pendingReason", "运营年限未核实到 4 年以上"),
                    # 上次核实的运营时间信息保留；满 4 年后再复核。
                    "checkedAt": detail.get("verifiedAt"),
                    "recheckAt": recheck_at(detail),
                }
            )
    # 站长手工收录、不在数据源名单里的机场（details 中 manual=true）。
    for slug, detail in details.items():
        if slug in source or not detail.get("manual"):
            continue
        site = {
            "slug": slug,
            "name": detail.get("name", slug),
            "visitUrl": detail.get("visitUrl") or detail.get("officialUrl"),
            "officialUrl": detail.get("officialUrl"),
            "foundedYear": detail.get("foundedYear"),
            "foundedDate": detail.get("foundedDate"),
            "predecessor": detail.get("predecessor"),
            "entitySince": detail.get("entitySince"),
            "intro": detail.get("intro", ""),
            "packages": detail.get("packages", []),
            "announcement": detail.get("announcement"),
            "contacts": detail.get("contacts", {}),
            "verifiedAt": detail.get("verifiedAt"),
        }
        if is_verified(detail, today):
            sites.append(site)
        else:
            pending.append(
                {
                    "slug": slug,
                    "name": site["name"],
                    "foundedYear": detail.get("foundedYear"),
                    "foundedDate": detail.get("foundedDate"),
                    "predecessor": detail.get("predecessor"),
                    "entitySince": detail.get("entitySince"),
                    "reason": detail.get("pendingReason", "运营年限未核实到 4 年以上"),
                    "checkedAt": detail.get("verifiedAt"),
                    "recheckAt": recheck_at(detail),
                }
            )
    rank = {slug: i for i, slug in enumerate(SITE_ORDER)}
    sites.sort(key=lambda s: (rank.get(s["slug"], len(rank)), s["foundedYear"] or 9999, s["name"]))
    return {"updatedAt": today.isoformat(), "sites": sites}, pending


def inject_into_index(payload: dict) -> None:
    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    block = (
        f"{DATA_START}\n"
        f"const LAOZHAN_DATA = {json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('<', chr(92) + 'u003c')};\n"
        f"{DATA_END}"
    )
    pattern = re.compile(re.escape(DATA_START) + r".*?" + re.escape(DATA_END), re.S)
    if not pattern.search(html):
        raise SystemExit("index.html: LAOZHAN_DATA markers not found")
    index.write_text(pattern.sub(lambda _: block, html, count=1), encoding="utf-8")


def check_generated() -> int:
    """Offline consistency check: embedded page data must equal data/sites.json."""
    sites = load_json(ROOT / "data" / "sites.json", None)
    pending = load_json(ROOT / "data" / "pending.json", None)
    if sites is None or pending is None:
        print("missing generated data files", file=sys.stderr)
        return 1
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    match = re.search(r"const LAOZHAN_DATA = (\{.*?\});\n/\* LAOZHAN_DATA_END \*/", html, re.S)
    if not match or json.loads(match.group(1)) != sites:
        print("index.html embedded data != data/sites.json; run sync_source.py", file=sys.stderr)
        return 1
    overlap = {s["slug"] for s in sites["sites"]} & {p["slug"] for p in pending}
    if overlap:
        print(f"slugs both published and pending: {sorted(overlap)}", file=sys.stderr)
        return 1
    print(f"ok: {len(sites['sites'])} published, {len(pending)} pending, embedded data consistent")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-file", help="read links-map.json from a local file instead of GitHub")
    parser.add_argument("--check", action="store_true", help="fail if generated files would change")
    args = parser.parse_args(argv)

    if args.check:
        return check_generated()

    today = date.today()
    source = fetch_source(args.source_file)
    details = load_json(ROOT / "data" / "details.json", {})
    payload, pending = build(source, details, today)
    existing = load_json(ROOT / "data" / "sites.json", {})
    if existing.get("sites") == payload["sites"] and existing.get("updatedAt"):
        payload["updatedAt"] = existing["updatedAt"]

    outputs = {
        ROOT / "data" / "sites.json": json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        ROOT / "data" / "pending.json": json.dumps(pending, ensure_ascii=False, indent=2) + "\n",
    }
    inject_into_index(payload)
    for path, text in outputs.items():
        tmp = path.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(path)
    print(f"published {len(payload['sites'])} sites, {len(pending)} pending verification")
    for item in pending:
        print(f"  pending: {item['slug']} {item['name']} — {item['reason']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
