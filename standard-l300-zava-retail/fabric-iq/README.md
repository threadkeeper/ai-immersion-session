# Standard L300 Fabric IQ Lab — Zava Retail

- **Scenario:** **Zava Retail** (hundreds of physical stores + e-commerce platform) unifying siloed batch + real-time data into a governed **Fabric IQ** intelligence layer [1].
- **Executive Hook (CEO April):** *"Don't tell me about yesterday's stock outs — tell me before they happen."*
- **Self-Contained:** Reproduces all **15 entities** and **5 exercises** of Microsoft's official L300 Fabric IQ TechLab directly on your own Fabric tenant — **no Skillable VM or external `.whl` file required**.

---

## 5-Exercise L300 Flow

| Exercise | Artifact | What You Demonstrate |
|---|---|---|
| **Ex 01 · Workspace** | Fabric Portal | Create a Fabric workspace (e.g. `ws-zava-retail-fabric-iq`) attached to your active **F-SKU capacity** |
| **Ex 02 · Lakehouse & Eventhouse** | [`00_generate_zava_retail_data.ipynb`](./notebooks/00_generate_zava_retail_data.ipynb)<br>[`01_load_zava_eventhouse_telemetry.ipynb`](./notebooks/01_load_zava_eventhouse_telemetry.ipynb) | Create schema-enabled **`Retail_Lakehouse`** (15 Delta tables in `dbo`) + **`Retail_Eventhouse`** KQL database (`forecasts`, `demand_signals`, `inventories`, `shipments`, `stores`) |
| **Ex 03 · Retail Ontology** | [`02_create_zava_retail_ontology.ipynb`](./notebooks/02_create_zava_retail_ontology.ipynb) | Build **`Retail_Ontology`** and its backing **Fabric Graph** via Fabric REST API — binding core retail entities & relationships once |
| **Ex 04 · Fabric Data Agent** | [`ai-instructions.md`](./data-agent/ai-instructions.md)<br>[`test-prompts.md`](./data-agent/test-prompts.md) | Create **`Retail_DataAgent`** grounded on `Retail_Ontology` with the official Microsoft retail instructions and run natural-language queries |
| **Ex 05 · Operations Agent** | [`test-prompts.md`](./data-agent/test-prompts.md) + Cell 4 of `01_load_zava_eventhouse_telemetry.ipynb` | Configure **`Zava_Forecast_Ops_Agent`** monitoring `forecasts` in Eventhouse to fire **Critical / High Risk** low-confidence alerts into **Microsoft Teams** |

---

## 15 Zava Retail Entities Created

- **Master & Geography:** `regions`, `stores`, `warehouses`, `product_categories`, `products`, `customers`, `carriers`
- **Transactions & Promotions:** `orders`, `order_lines`, `promotions`, `returns`
- **Supply Chain & Real-Time Signals:** `inventories`, `shipments`, `demand_signals`, `forecasts`

---

## Quick Demo Checklist

1. Create schema-enabled Lakehouse **`Retail_Lakehouse`** → attach to `00_generate_zava_retail_data.ipynb` → **Run all**.
2. Create Eventhouse **`Retail_Eventhouse`** → paste Query URI into `01_load_zava_eventhouse_telemetry.ipynb` → run **Cells 1–3** *(keep **Cell 4** ready to inject a live Critical low-confidence forecast anomaly during the demo)*.
3. Attach `Retail_Lakehouse` to `02_create_zava_retail_ontology.ipynb` → **Run all** → wait for **`Retail_Ontology`** Graph build to reach **Ready**.
4. Create & publish **`Retail_DataAgent`** using [`data-agent/ai-instructions.md`](./data-agent/ai-instructions.md) and test with [`data-agent/test-prompts.md`](./data-agent/test-prompts.md).
5. Create **`Zava_Forecast_Ops_Agent`** using the business goal & rules in [`data-agent/test-prompts.md`](./data-agent/test-prompts.md), then run **Cell 4** to fire a live **Teams** alert.

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Fabric IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Fabric-IQ)
2. [Microsoft Learn — Fabric IQ Overview & Ontology Documentation](https://learn.microsoft.com/fabric/iq/overview)
