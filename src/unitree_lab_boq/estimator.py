"""Pure-Python university robotics grant BOQ verifier (no invented catalog pricing)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional


ROBOT_CATEGORIES = {"humanoid", "quadruped", "dexterous_hand", "battery_pack", "teleop_daq", "spares_shipping"}
NON_EDU_EDITIONS = {"air", "standard", "pro"}
RESEARCH_ONLY_PLATFORMS = {"h1", "h1_2", "h2", "h2_x"}

DEFAULT_DEMO_BOQ: Dict[str, Any] = {
    "proposal_id": "univ_embodied_grant_demo_2026",
    "institution": "Department of Robotics Engineering",
    "currency": "USD",
    "grant_cap_usd": 120000.0,
    "import_duty_and_vat_pct": 12.0,
    "freight_and_un383_crating_usd": 2400.0,
    "commissioning_reserve_pct": 5.0,
    "semester_lead_weeks": 8,
    "min_required_lead_weeks": 4,
    "require_lowlevel_sdk2": True,
    "intended_use": "manipulation_and_locomotion_research",
    "items": [
        {
            "sku": "g1_edu_unit",
            "category": "humanoid",
            "edition": "edu",
            "qty": 1,
            "pricing_mode": "user_quote",
            "unit_price_usd": 20000.0,
            "quote_source": "synthetic_grant_draft_replace_with_rfq",
            "preowned_eligible": True,
            "preowned_unit_price_usd": 16000.0,
            "battery_wh": 432.0,
            "spare_batteries_included": 2,
        },
        {
            "sku": "dex3_1_hand_pair",
            "category": "dexterous_hand",
            "edition": "edu",
            "qty": 1,
            "pricing_mode": "user_quote",
            "unit_price_usd": 5000.0,
            "quote_source": "synthetic_grant_draft_replace_with_rfq",
            "preowned_eligible": False,
        },
        {
            "sku": "go2_edu_plus_mid360",
            "category": "quadruped",
            "edition": "edu",
            "qty": 2,
            "pricing_mode": "user_quote",
            "unit_price_usd": 10000.0,
            "quote_source": "synthetic_grant_draft_replace_with_rfq",
            "preowned_eligible": True,
            "preowned_unit_price_usd": 8000.0,
            "battery_wh": 295.0,
            "spare_batteries_included": 2,
        },
        {
            "sku": "teleop_vr_daq_capture_kit",
            "category": "teleop_daq",
            "edition": "edu",
            "qty": 1,
            "pricing_mode": "custom_quote_only",
            "unit_price_usd": None,
            "preowned_eligible": False,
        },
    ],
}


@dataclass(frozen=True)
class LineEstimate:
    """Evaluated single BOQ line with user-quoted and optional 48-pt pre-owned values."""

    sku: str
    category: str
    qty: int
    pricing_mode: str
    new_line_usd: Optional[float]
    preowned_alt_line_usd: Optional[float]


@dataclass(frozen=True)
class BoqFinding:
    """Single deterministic BOQ compliance or procurement finding."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class BoqReport:
    """Structured grant BOQ verification report."""

    proposal_id: str
    currency: str
    status: str
    robot_unit_count: int
    spare_battery_count: int
    custom_quote_only_items: int
    quoted_equipment_usd: float
    duty_vat_usd: float
    freight_un383_usd: float
    reserve_usd: float
    quoted_grand_total_usd: float
    preowned_equipment_alt_usd: float
    preowned_savings_usd: float
    lines: List[LineEstimate]
    findings: List[BoqFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["lines"] = [asdict(line) for line in self.lines]
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_nonneg(value: Any, field_name: str, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field_name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{field_name} must be finite (got {value!r})")
    if allow_zero and num < 0.0:
        raise ValueError(f"{field_name} must be >= 0")
    if not allow_zero and num <= 0.0:
        raise ValueError(f"{field_name} must be > 0")
    return num


def estimate_lab_boq(manifest: Dict[str, Any]) -> BoqReport:
    """Validate grant BOQ quantities, SDK2 EDU scope, UN38.3 freight, and 48-pt savings."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    proposal_id = str(manifest.get("proposal_id") or "unnamed_grant_boq").strip()
    currency = str(manifest.get("currency") or "USD").strip().upper()

    grant_cap = _finite_nonneg(manifest.get("grant_cap_usd"), "grant_cap_usd", allow_zero=False)
    duty_pct = _finite_nonneg(manifest.get("import_duty_and_vat_pct", 0.0), "import_duty_and_vat_pct")
    freight_usd = _finite_nonneg(manifest.get("freight_and_un383_crating_usd", 0.0), "freight_and_un383_crating_usd")
    reserve_pct = _finite_nonneg(manifest.get("commissioning_reserve_pct", 0.0), "commissioning_reserve_pct")
    lead_weeks = _finite_nonneg(manifest.get("semester_lead_weeks", 6), "semester_lead_weeks")
    min_lead_weeks = _finite_nonneg(manifest.get("min_required_lead_weeks", 4), "min_required_lead_weeks")

    raw_items = manifest.get("items")
    if not isinstance(raw_items, list) or len(raw_items) == 0:
        raise ValueError("items must be a non-empty list")

    req_sdk2 = bool(manifest.get("require_lowlevel_sdk2", True))
    intended_use = str(manifest.get("intended_use") or "research").strip().lower()

    findings: List[BoqFinding] = []
    lines: List[LineEstimate] = []

    robot_units = 0
    spare_batteries = 0
    custom_quote_items = 0
    quoted_equip_total = 0.0
    preowned_equip_total = 0.0
    cao_high_wh_detected = False

    for idx, raw in enumerate(raw_items):
        if not isinstance(raw, dict):
            raise ValueError(f"items[{idx}] must be an object")
        sku = str(raw.get("sku") or "").strip()
        category = str(raw.get("category") or "").strip().lower()
        edition = str(raw.get("edition") or "edu").strip().lower()
        pricing_mode = str(raw.get("pricing_mode") or "custom_quote_only").strip().lower()
        if not sku:
            raise ValueError(f"items[{idx}].sku must be non-empty")
        if category not in ROBOT_CATEGORIES:
            raise ValueError(f"items[{idx}].category {category!r} must be one of {sorted(ROBOT_CATEGORIES)}")
        if pricing_mode not in {"user_quote", "custom_quote_only"}:
            raise ValueError(f"items[{idx}].pricing_mode must be 'user_quote' or 'custom_quote_only'")

        qty_num = _finite_nonneg(raw.get("qty"), f"items[{idx}].qty", allow_zero=False)
        if int(qty_num) != qty_num:
            raise ValueError(f"items[{idx}].qty must be an integer")
        qty = int(qty_num)

        # Boundary checks: EDU vs Air/Pro, and H1-2/H2 research vs stage dance
        if category in {"humanoid", "quadruped"}:
            robot_units += qty
            spare_raw = raw.get("spare_batteries_included", 0)
            spare_batteries += int(_finite_nonneg(spare_raw, f"items[{idx}].spare_batteries_included"))
            wh_raw = raw.get("battery_wh")
            if wh_raw is not None:
                wh = _finite_nonneg(wh_raw, f"items[{idx}].battery_wh", allow_zero=False)
                if wh > 300.0:
                    cao_high_wh_detected = True

            if req_sdk2 and edition in NON_EDU_EDITIONS:
                findings.append(
                    BoqFinding(
                        code="NON_EDU_SKU_IN_SDK2_GRANT",
                        severity="REJECT",
                        message=f"Line '{sku}' specifies edition='{edition}' while require_lowlevel_sdk2=True.",
                        remediation="Switch BOQ line to EDU edition (Go2 EDU / G1 EDU) for Orin NX & low-level SDK2.",
                    )
                )

            sku_norm = sku.lower()
            if any(tag in sku_norm for tag in RESEARCH_ONLY_PLATFORMS) and "stage" in intended_use:
                findings.append(
                    BoqFinding(
                        code="RESEARCH_PLATFORM_MISAPPLIED_TO_STAGE_DANCE",
                        severity="REJECT",
                        message=f"Line '{sku}' is an industrial/research platform, not a commercial stage-dance unit.",
                        remediation="Use G1/R1 for commercial show choreography; keep H1-2/H2 scoped to lab research or inspection.",
                    )
                )
        elif category == "battery_pack":
            spare_batteries += qty
            wh_raw = raw.get("battery_wh")
            if wh_raw is not None and _finite_nonneg(wh_raw, f"items[{idx}].battery_wh", allow_zero=False) > 300.0:
                cao_high_wh_detected = True

        # Pricing: never invent phantom prices when custom_quote_only
        raw_price = raw.get("unit_price_usd")
        new_line: Optional[float] = None
        preowned_line: Optional[float] = None

        if pricing_mode == "custom_quote_only" and raw_price is None:
            custom_quote_items += 1
        else:
            if raw_price is None:
                raise ValueError(f"items[{idx}] with pricing_mode='user_quote' must provide unit_price_usd")
            unit_price = _finite_nonneg(raw_price, f"items[{idx}].unit_price_usd", allow_zero=False)
            new_line = round(unit_price * qty, 2)
            quoted_equip_total += new_line

            if bool(raw.get("preowned_eligible", False)):
                alt_unit = raw.get("preowned_unit_price_usd")
                if alt_unit is not None:
                    alt_val = _finite_nonneg(alt_unit, f"items[{idx}].preowned_unit_price_usd", allow_zero=False)
                    preowned_line = round(alt_val * qty, 2)
                else:
                    disc = _finite_nonneg(raw.get("preowned_savings_pct", 20.0), f"items[{idx}].preowned_savings_pct")
                    if disc > 80.0:
                        raise ValueError(f"items[{idx}].preowned_savings_pct exceeds 80%")
                    preowned_line = round(new_line * (1.0 - disc / 100.0), 2)
            else:
                preowned_line = new_line

            preowned_equip_total += preowned_line

        lines.append(
            LineEstimate(
                sku=sku,
                category=category,
                qty=qty,
                pricing_mode=pricing_mode,
                new_line_usd=new_line,
                preowned_alt_line_usd=preowned_line,
            )
        )

    if custom_quote_items > 0:
        findings.append(
            BoqFinding(
                code="CUSTOM_QUOTE_REQUIRED_ITEMS",
                severity="WARN",
                message=f"{custom_quote_items} BOQ line(s) are 'custom_quote_only' and excluded from numerical subtotal.",
                remediation="Request formal vendor proforma quote via lllrobots.com / robotandpet.com before final grant lock.",
            )
        )

    if cao_high_wh_detected:
        if freight_usd <= 0.0:
            findings.append(
                BoqFinding(
                    code="MISSING_UN383_CAO_FREIGHT_BUDGET",
                    severity="REJECT",
                    message="Pack >300 Wh detected (UN3480/UN3481 Cargo Aircraft Only / Class 9 DG) with zero freight budget.",
                    remediation="Allocate dedicated UN38.3 DG crating and air-freight budget line in grant proposal.",
                )
            )
        else:
            findings.append(
                BoqFinding(
                    code="UN383_CAO_CRATING_REMINDER",
                    severity="WARN",
                    message="Pack >300 Wh requires Class 9 UN38.3 DG packing list and <=30% SoC if shipped standalone (PI965).",
                    remediation="Confirm EXW/CIF/DDP DG forwarding clearance with GUMA Robots / JiFuBao prior to semester kickoff.",
                )
            )

    if robot_units > 0 and spare_batteries < robot_units:
        findings.append(
            BoqFinding(
                code="INSUFFICIENT_SPARE_BATTERIES",
                severity="WARN",
                message=f"Only {spare_batteries} spare batteries budgeted across {robot_units} robot units (<1 spare per unit).",
                remediation="Budget at least 1 spare battery per robot to prevent lab downtime between recharge cycles.",
            )
        )

    if lead_weeks < min_lead_weeks:
        findings.append(
            BoqFinding(
                code="INSUFFICIENT_SEMESTER_LEAD_TIME",
                severity="REJECT",
                message=f"Procurement lead time {lead_weeks:.1f} weeks is below minimum {min_lead_weeks:.1f} weeks.",
                remediation="Allow 4-8 weeks for QA, UN38.3 air freight, and customs clearance, or inspect ready pre-owned stock.",
            )
        )

    duty_vat = round(quoted_equip_total * (duty_pct / 100.0), 2)
    reserve = round(quoted_equip_total * (reserve_pct / 100.0), 2)
    grand_total = round(quoted_equip_total + duty_vat + freight_usd + reserve, 2)
    savings = round(max(0.0, quoted_equip_total - preowned_equip_total), 2)

    if grand_total > grant_cap:
        findings.append(
            BoqFinding(
                code="OVER_GRANT_CAP",
                severity="REJECT",
                message=f"Quoted total {grand_total:,.2f} {currency} exceeds grant cap {grant_cap:,.2f} {currency}.",
                remediation="Substitute eligible units with 48-point pre-owned JiFuBao units or trim optional lines.",
            )
        )
    elif grand_total > grant_cap * 0.90:
        findings.append(
            BoqFinding(
                code="HIGH_CAP_UTILIZATION",
                severity="WARN",
                message=f"Quoted total uses {grand_total / grant_cap * 100:.1f}% of grant cap; customs FX changes may breach cap.",
                remediation="Keep >=10% headroom or lock DDP landed proforma invoice before grant submission.",
            )
        )

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return BoqReport(
        proposal_id=proposal_id,
        currency=currency,
        status=status,
        robot_unit_count=robot_units,
        spare_battery_count=spare_batteries,
        custom_quote_only_items=custom_quote_items,
        quoted_equipment_usd=round(quoted_equip_total, 2),
        duty_vat_usd=duty_vat,
        freight_un383_usd=round(freight_usd, 2),
        reserve_usd=reserve,
        quoted_grand_total_usd=grand_total,
        preowned_equipment_alt_usd=round(preowned_equip_total, 2),
        preowned_savings_usd=savings,
        lines=lines,
        findings=findings,
    )
