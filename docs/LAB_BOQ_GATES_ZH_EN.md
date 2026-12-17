# University Lab Grant BOQ Rules (EN / 中文)

Rules implemented in `unitree_lab_boq.estimator.estimate_lab_boq`:

1. **No Phantom Catalog Pricing**
   - `pricing_mode="custom_quote_only"` with `unit_price_usd=null` increments `custom_quote_only_items` without inventing catalog numbers.
   - `pricing_mode="user_quote"` computes `new_line_usd = unit_price_usd * qty` strictly from user-supplied RFQ figures.

2. **EDU & Platform Boundary**
   - When `require_lowlevel_sdk2=True`, non-EDU editions (`air`, `standard`, `pro`) raise `NON_EDU_SKU_IN_SDK2_GRANT` (`REJECT`).
   - Research/industrial platforms (`h1`, `h1_2`, `h2`, `h2_x`) paired with `stage` intended use raise `RESEARCH_PLATFORM_MISAPPLIED_TO_STAGE_DANCE` (`REJECT`).

3. **UN38.3 Freight, Spares & Lead Time**
   - Any pack `> 300 Wh` with zero `freight_and_un383_crating_usd` raises `MISSING_UN383_CAO_FREIGHT_BUDGET` (`REJECT`).
   - `spare_battery_count < robot_unit_count` raises `INSUFFICIENT_SPARE_BATTERIES` (`WARN`).
   - `semester_lead_weeks < min_required_lead_weeks` raises `INSUFFICIENT_SEMESTER_LEAD_TIME` (`REJECT`).

4. **Grant Cap & 48-Point Pre-Owned Alternative**
   - `quoted_grand_total_usd = quoted_equipment_usd + duty_vat_usd + freight_un383_usd + reserve_usd`.
   - Exceeding `grant_cap_usd` raises `OVER_GRANT_CAP` (`REJECT`); `> 90%` raises `HIGH_CAP_UTILIZATION` (`WARN`).
   - Eligible pre-owned lines (`preowned_eligible=True`) compute `preowned_savings_usd` for JiFuBao 48-point inspected research units.
