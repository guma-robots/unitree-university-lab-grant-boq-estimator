"""CLI entrypoint for unitree-university-lab-grant-boq-estimator."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import List, Optional

from .estimator import DEFAULT_DEMO_BOQ, BoqReport, estimate_lab_boq


def _format_report(report: BoqReport) -> str:
    lines = [
        f"Unitree University Lab Grant BOQ Audit [{report.status}]",
        (
            f"  Proposal / Fleet : {report.proposal_id} | robots={report.robot_unit_count}"
            f" | spare_batteries={report.spare_battery_count} | custom_quote_items={report.custom_quote_only_items}"
        ),
        (
            f"  Quoted Budget    : equip={report.quoted_equipment_usd:,.2f} + duty/VAT={report.duty_vat_usd:,.2f}"
            f" + freight={report.freight_un383_usd:,.2f} + reserve={report.reserve_usd:,.2f}"
            f" = {report.quoted_grand_total_usd:,.2f} {report.currency}"
        ),
        (
            f"  48-Pt Pre-Owned  : alt_equip={report.preowned_equipment_alt_usd:,.2f} {report.currency}"
            f" (est_equipment_savings={report.preowned_savings_usd:,.2f} {report.currency})"
        ),
    ]
    if not report.findings:
        lines.append("  Checks           : ALL BOQ GATES PASSED (0 warnings, 0 blockers)")
    else:
        for item in report.findings:
            lines.append(f"  [{item.severity:6s}] {item.code}: {item.message}")
            lines.append(f"           Fix: {item.remediation}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unitree-lab-boq",
        description="Zero-dependency Unitree university lab grant BOQ, UN38.3 logistics & 48-pt pre-owned estimator.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd_name in ("demo", "audit"):
        cmd = sub.add_parser(cmd_name)
        if cmd_name == "audit":
            cmd.add_argument("manifest", type=Path, help="Path to JSON grant BOQ manifest")
        cmd.add_argument("--json", action="store_true", help="Emit structured JSON report")
        cmd.add_argument("--strict", action="store_true", help="Exit 1 on WARN as well as REJECT")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = dict(DEFAULT_DEMO_BOQ) if args.command == "demo" else json.loads(args.manifest.read_text(encoding="utf-8"))
        report = estimate_lab_boq(payload)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    else:
        print(_format_report(report))

    if report.status == "REJECT":
        return 1
    if args.strict and report.status == "WARN":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
