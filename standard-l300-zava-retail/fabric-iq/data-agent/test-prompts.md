# Zava Retail — Official L300 Validation Prompts & Operations Agent Rules

## 1. Fabric Data Agent (`Retail_DataAgent`) Natural-Language Prompts [1]

1. **Top Customer Revenue (Multi-Hop Traversal):**
   > *"Which customer generated the highest total sales amount?"*
2. **Return Impact on Revenue:**
   > *"Which products are frequently returned and impacting revenue?"*
3. **Regional Performance:**
   > *"Which regions are underperforming in sales?"*
4. **Stockout Risk & Optimization:**
   > *"Which products are at risk of stockout, and how can we optimize inventory to avoid shortages?"*
5. **Top Performing Stores:**
   > *"Which stores have the highest number of orders?"*
6. **Returns vs. Available Inventory (Foundry IQ Cross-Over Prompt):**
   > *"Which products are driving high return volumes that are impacting available inventory levels, and how should inventory planning be adjusted?"*

---

## 2. Fabric Operations Agent (`Zava_Forecast_Ops_Agent`) Configuration [1]

### Business Goal
- Detect low-confidence and unreliable demand forecasts before stockouts occur.
- Identify sudden demand spikes or drops in near real time.
- Ensure timely and accurate forecast availability across Zava stores and warehouses.
- Support proactive inventory and supply planning.

### Agent Instructions (Paste Into Operations Agent)
```text
Monitor the forecasts table in Eventhouse to evaluate forecast accuracy, detect anomalies in demand predictions, and track forecast confidence scores.
Provide structured alerts with recommended actions.

Table: forecasts
Rules:
- If confidenceScore < 0.65:
  Classify the Risk Level as "Critical", generate an immediate alert, and indicate "Low Confidence Forecast".
- If confidenceScore >= 0.65 and confidenceScore < 0.80:
  Classify the Risk Level as "High Risk", generate a proactive alert, and indicate "Average Confidence Forecast".
- If confidenceScore >= 0.80:
  Classify the Risk Level as "Normal" and do not generate any alert.

Alert Requirements:
For each Critical or High Risk event, send a Microsoft Teams alert including:
- Product ID and Store / Region
- Forecasted Demand vs. Current Available Stock
- Confidence Score and Risk Level
- Alert Message (e.g., Low Confidence Forecast / Demand Spike / Stockout Risk)
- Recommended Replenishment Action
```

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Fabric IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Fabric-IQ)
