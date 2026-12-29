#!/usr/bin/env python3
"""Validate data/details.json before it is published.

Rules: every published site must have verified >4-year operation, every
package cycle needs a CNY price (converted when the official price is in
another currency), traffic must declare its scope, and URLs must be http(s).
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCOPES = {"monthly", "total", "unlimited"}


def is_url(value) -> bool:
    return isinstance(value, str) and value.startswith(("https://", "http://"))


def validate(details: dict, today: date | None = None) -> list[str]:
    today = today or date.today()
    errors: list[str] = []
    for slug, detail in details.items():
        where = f"{slug}"
        if not isinstance(detail.get("yearsVerified"), bool):
            errors.append(f"{where}: yearsVerified must be a boolean")
        if detail.get("foundedDate") and detail.get("foundedYear"):
            try:
                if date.fromisoformat(detail["foundedDate"]).year != detail["foundedYear"]:
                    errors.append(f"{where}: foundedDate year != foundedYear")
            except ValueError:
                errors.append(f"{where}: foundedDate is not an ISO date")
        if detail.get("yearsVerified"):
            founded = detail.get("foundedYear")
            founded_date = detail.get("foundedDate")
            ok = False
            if founded_date:
                try:
                    from datetime import timedelta

                    ok = date.fromisoformat(founded_date) <= today - timedelta(days=365 * 4 + 1)
                except ValueError:
                    ok = False
            elif isinstance(founded, int):
                ok = today.year - founded > 4
            if not ok:
                errors.append(f"{where}: yearsVerified but founding {founded_date or founded!r} is not >4 years ago")
            if not detail.get("foundedEvidence"):
                errors.append(f"{where}: yearsVerified without foundedEvidence")
        if detail.get("officialUrl") and not is_url(detail["officialUrl"]):
            errors.append(f"{where}: officialUrl is not http(s)")
        for plan in detail.get("packages", []):
            if not plan.get("name"):
                errors.append(f"{where}: package without name")
            if not plan.get("cycles"):
                errors.append(f"{where}/{plan.get('name')}: package without cycles")
            for cycle in plan.get("cycles", []):
                label = f"{where}/{plan.get('name')}/{cycle.get('label') or cycle.get('months')}"
                if isinstance(cycle.get("priceCNY"), bool) or not isinstance(cycle.get("priceCNY"), (int, float)) or cycle["priceCNY"] < 0:
                    errors.append(f"{label}: priceCNY missing or not positive")
                if cycle.get("currency") not in (None, "CNY"):
                    if not cycle.get("price"):
                        errors.append(f"{label}: foreign-currency cycle without original price")
                    if not cycle.get("fxRate") or not cycle.get("fxDate"):
                        errors.append(f"{label}: foreign-currency cycle without fxRate/fxDate")
                if cycle.get("trafficScope") not in SCOPES:
                    errors.append(f"{label}: trafficScope must be one of {sorted(SCOPES)}")
                if cycle.get("trafficScope") != "unlimited" and (
                    isinstance(cycle.get("trafficGB"), bool)
                    or not isinstance(cycle.get("trafficGB"), (int, float))
                    or cycle["trafficGB"] <= 0
                ):
                    errors.append(f"{label}: trafficGB must be positive")
                if cycle.get("months") is not None and (
                    not isinstance(cycle["months"], (int, float)) or cycle["months"] <= 0
                ):
                    errors.append(f"{label}: months must be positive (fractions allowed for day-based cycles) or null")
        for plan in detail.get("packages", []):
            if plan.get("sourceUrl") and not is_url(plan["sourceUrl"]):
                errors.append(f"{where}/{plan.get('name')}: sourceUrl is not http(s)")
        announcement = detail.get("announcement")
        if announcement and announcement.get("url") and not is_url(announcement["url"]):
            errors.append(f"{where}: announcement url is not http(s)")
        contacts = detail.get("contacts", {})
        for key in ("telegramChannel", "telegramGroup", "support"):
            if contacts.get(key) and not is_url(contacts[key]):
                errors.append(f"{where}: contacts.{key} is not http(s)")
        email = contacts.get("email")
        if email and not re.fullmatch(r"[^@\s?&]+@[^@\s?&]+\.[^@\s?&]+", email):
            errors.append(f"{where}: contacts.email looks invalid")
        if not isinstance(contacts.get("backupUrls", []), list):
            errors.append(f"{where}: contacts.backupUrls must be a list")
        for url in contacts.get("backupUrls", []) if isinstance(contacts.get("backupUrls", []), list) else []:
            if not is_url(url):
                errors.append(f"{where}: backupUrl {url!r} is not http(s)")
    return errors


def main() -> int:
    details = json.loads((ROOT / "data" / "details.json").read_text(encoding="utf-8"))
    errors = validate(details)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    published = sum(1 for d in details.values() if d.get("yearsVerified"))
    print(f"ok: {len(details)} sites in details, {published} verified >4 years")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
