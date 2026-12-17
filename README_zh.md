# unitree-university-lab-grant-boq-estimator

**零依赖 Python 3.9+ 高校与具身智能实验室基金采购 BOQ 预算核验 CLI：覆盖 `G1 EDU + Dex3-1`、`Go2 EDU`、`H1-2` 选型边界、备电与 `UN38.3` 危包空运预算、遥操数采硬件与机复宝 48 项二手替代测算。**

[English README](README.md) · [中英对照预算规则](https://guma-robots.github.io/unitree-university-lab-grant-boq-estimator/) · [GitHub Pages 文档](docs/LAB_BOQ_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator) · [机复宝二手 48 项验机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator)

---

## 不虚构目录价原则

本工具绝不在代码内写死任何虚构目录价。每条 BOQ 预算行仅支持两种透明口径：
1. `pricing_mode: "custom_quote_only"`（`unit_price_usd: null`）：未取得正式形式发票（Proforma）前保留待询价标记，不混入数值合计。
2. `pricing_mode: "user_quote"`：仅汇总实验团队自己填入的真实供应商报价或占位预算，并可并行对比机复宝 48 项二手科研整机方案的设备节省额度。

---

## 核心核验门禁

1. **科研版本与用途边界**：当要求底层 `SDK2` 科研二开时，自动拦下误填的 `Air` / `Standard` / `Pro`；同时明标 `H1-2` / `H2` 面向科研与工业测试，严禁作为商演跳舞机型申报。
2. **`UN38.3` >300 Wh 空运与关税预留**：检测到高能量电池未列 `freight_and_un383_crating_usd` 时拒收，提示 Class 9 危包及 `PI965 <= 30% SoC` 规定。
3. **备电与交期校验**：每台主机少于 1 块备电时预警；申报交期短于最小清关验机周数时拒收。
4. **基金上限与 48 项二手对照**：按 `设备 + 关税VAT + UN38.3运费 + 调试预备金` 校验 `grant_cap_usd`，测算可替换机型的设备节省。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-university-lab-grant-boq-estimator.git
cd unitree-university-lab-grant-boq-estimator

# 运行内置高校基金演示清单（含合成草案数字与 custom_quote_only 数采套件）
PYTHONPATH=src python3 -m unitree_lab_boq.cli demo

# 核验通过样例与超预算/非 EDU 拒收样例
PYTHONPATH=src python3 -m unitree_lab_boq.cli audit examples/university_g1_go2_grant_pass.json --json
PYTHONPATH=src python3 -m unitree_lab_boq.cli audit examples/unpriced_air_overcap_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 正式报价与 48 项二手科研交付

- **鼓马机器人（GUMA Robots）全新 EDU 科研打包与工坊演示**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator)
- **机复宝（JiFuBao）48 项验机二手科研整机估价**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-university-lab-grant-boq-estimator)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`
