# unitree-university-lab-grant-boq-estimator

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator)
> **Custom Dev & Shanghai Showroom**: [**University Lab Procurement & DAQ Center Dev**](https://www.lllrobots.com/daq.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r66&utm_campaign=unitree-university-lab-grant-boq-estimator)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree G1 EDU / Go2 EDU / Dex3 / LiDAR lab kits *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | Structured grant BOQ & accessory configurator (custom quote only) |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ grant BOQ budget verifier for Unitree `G1 EDU + Dex3-1`, `Go2 EDU`, `H1-2`, spare batteries & `UN38.3` air-freight allowances, teleop `DAQ` rigs, and 48-point inspected pre-owned alternatives.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual BOQ Rules](https://guma-robots.github.io/unitree-university-lab-grant-boq-estimator/) · [GitHub Pages Guide](docs/LAB_BOQ_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator) · [JiFuBao Pre-Owned Lab Units](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator)

---


<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/g1-edu-hz-head.webp" alt="Unitree G1 EDU university lab hardware"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/go2-edu-bj-front.webp" alt="Unitree Go2 EDU lab grant hardware"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-university-lab-grant-boq-estimator.git &amp;&amp; cd unitree-university-lab-grant-boq-estimator &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-university-lab-grant-boq-estimator"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->
## No Hardcoded Catalog Prices

This tool never invents or embeds static catalog prices. Every BOQ line uses either:
- `pricing_mode: "custom_quote_only"` (`unit_price_usd: null`), keeping unquoted items strictly outside numeric totals until a formal proforma arrives, or
- `pricing_mode: "user_quote"`, summing the exact vendor quote or synthetic draft budget entered by your lab and comparing it against an optional `JiFuBao` 48-point inspected pre-owned line.

---

## Checked Grant Proposal Gates

| Gate | Rule Summary | Status |
|---|---|---|
| Research Edition Boundary | Flags `air` / `standard` / `pro` SKUs when `require_lowlevel_sdk2=True`; blocks `h1_2` / `h2` if scoped for commercial stage dance | `REJECT` |
| `custom_quote_only` Guard | Keeps unquoted lines (`null`) transparent as `custom_quote_only_items` without guessing catalog MSRPs | `WARN` |
| `UN38.3` >300 Wh Freight | Requires positive DG crating & Class 9 air-freight allocation when any pack exceeds `300 Wh` | `REJECT` / `WARN` |
| Spares & Lead-Time Buffer | Warns when spare batteries `< robot_unit_count`; rejects when `semester_lead_weeks < min_required_lead_weeks` | `WARN` / `REJECT` |
| Grant Cap & 48-Pt Savings | Verifies `equipment + duty/VAT + UN38.3 freight + reserve <= grant_cap_usd` and computes `preowned_savings_usd` | `PASS` / `WARN` / `REJECT` |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-university-lab-grant-boq-estimator.git
cd unitree-university-lab-grant-boq-estimator

# Run bundled grant demo (synthetic draft quotes + custom_quote_only DAQ kit)
PYTHONPATH=src python3 -m unitree_lab_boq.cli demo

# Audit passing Go2 EDU grant & rejecting Air/over-cap BOQ
PYTHONPATH=src python3 -m unitree_lab_boq.cli audit examples/university_g1_go2_grant_pass.json --json
PYTHONPATH=src python3 -m unitree_lab_boq.cli audit examples/unpriced_air_overcap_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Formal RFQ & 48-Point Pre-Owned Quotes

- **New EDU Lab BOQ, `Dex3-1` & `DAQ Center` Integration (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator)
- **48-Point Inspected Pre-Owned Research Units (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-university-lab-grant-boq-estimator)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
