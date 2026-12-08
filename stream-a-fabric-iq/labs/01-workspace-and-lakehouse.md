# Exercise 01: Create Your Fabric Workspace, Lakehouse & Contoso Pharma Dataset

**Estimated Time:** 15 minutes  
**Goal:** Establish a governed Microsoft Fabric workspace on the shared Fabric capacity, create a schema-enabled Lakehouse, and populate 7 operational Contoso Pharma Delta tables using a PySpark notebook.

---

## Step 1: Open Your Fabric Workspace

1. In your **InPrivate / Incognito** browser, go to [app.fabric.microsoft.com](https://app.fabric.microsoft.com) and sign in with your attendee account (`hackuser<NN>@contosopharma.onmicrosoft.com`).
2. Select **Workspaces** in the left navigation rail.
3. Open your pre-provisioned workspace: **`ws-pharma-<NN>-fabric-iq`**.
   - *(Optional: If you prefer creating a fresh workspace, select **+ New workspace**, name it `ws-pharma-<NN>-fabric-iq`, expand **Advanced**, choose **Fabric capacity**, and select **Apply**.)*

---

## Step 2: Create a Schema-Enabled Lakehouse

1. Inside your workspace, click **+ New item** → select **Lakehouse**.
2. Name the Lakehouse: **`Contoso_Pharma_Lakehouse`**.
3. Ensure **Lakehouse schemas (Preview / GA)** is **checked** so tables live cleanly under the `dbo` schema (required for our Ontology data bindings).
4. Click **Create** and wait ~15 seconds until the Lakehouse explorer opens.

---

## Step 3: Import and Run the Data Generation Notebook

1. Return to your workspace (`ws-pharma-<NN>-fabric-iq`).
2. Click **Import** → **Notebook** → **From this computer**.
3. Browse to your cloned repo and select:
   ```
   stream-a-fabric-iq/notebooks/00_generate_pharma_data.ipynb
   ```
4. Open the imported notebook **`00_generate_pharma_data`**.
5. In the left Explorer pane inside the notebook, click **+ Add data items** → **Existing data sources** → select **`Contoso_Pharma_Lakehouse`** and attach it as the default Lakehouse.
6. Click **Run all** on the top toolbar.

---

## Step 4: Verify Your Delta Tables

After the notebook completes (~45–90 seconds):

1. Open **`Contoso_Pharma_Lakehouse`** and expand **Tables → dbo**.
2. Confirm all **8 tables** appear:
   - `manufacturing_site` (5 rows)
   - `product` (8 rows)
   - `production_batch` (1,500 rows — 1,497 Released, 2 Quarantined, 1 UnderInvestigation)
   - `distribution_hub` (5 rows — 3 above 80% utilization)
   - `shipment` (10,000 rows — including 3 active cold-chain temperature excursions: `SHP-9002`, `SHP-9005`, `SHP-9009`)
   - `hospital_customer` (200 rows)
   - `customer_order` (100,000 rows — 5 active orders directly affected by excursions)
   - `data_verification` (dynamically computed row counts & excursion audit check)
3. Click **`data_verification`** to preview the row counts and verify there are **3 active cold-chain excursions** and **3 non-released batches** (`Quarantined` / `UnderInvestigation`).

---

## ✅ Exercise 01 Checklist
- [ ] Signed into `ws-pharma-<NN>-fabric-iq` on Fabric capacity
- [ ] Created schema-enabled `Contoso_Pharma_Lakehouse`
- [ ] Ran `00_generate_pharma_data` and verified all 7 domain tables + `data_verification`

➡️ **Next:** [Exercise 02: Eventhouse & Real-Time Cold-Chain Telemetry](./02-eventhouse-and-realtime.md)
