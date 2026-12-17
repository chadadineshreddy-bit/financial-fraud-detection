# Dataset Documentation — PaySim Synthetic Financial Transactions

## 1. Dataset Source
- **Dataset Name:** PaySim — *Synthetic Financial Datasets for Fraud Detection*
- **Kaggle Source:** https://www.kaggle.com/datasets/ealaxi/paysim1
- **Expected Raw Filename:** `PS_20174392719_1491204439457_log.csv`
- **Local Staging Path:** `data/raw/PS_20174392719_1491204439457_log.csv`

---

## 2. Dataset Description
PaySim is a synthetic financial transaction dataset generated using an agent-based mobile money simulator calibrated against aggregated real-world financial transaction logs. Each record represents a single financial transaction along with originator/destination account identifiers, pre- and post-transaction balances, simulated fraud ground-truth labels, and legacy rule-alert flags.

> **Simulation Notice:** All transactions and fraud labels (`isFraud`, `isFlaggedFraud`) in PaySim represent **simulated fraud scenarios**, not real-world banking customer records.

---

## 3. Dataset Dimensions
- **Expected & Observed Column Count:** `11` columns
- **Observed Local Dimensions:** **`6,362,620` rows × `11` columns** (`1,007.05 MB` deep memory usage with optimized Pandas dtypes; `493,534,783` bytes on disk).
- **Execution Source:** Verified in [notebooks/01_data_understanding.ipynb](../notebooks/01_data_understanding.ipynb).

---

## 4. Column Definitions & Data Types

| # | Column Name | Pandas Read Dtype | Target SQL Type | Description |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `step` | `int32` | `INT` | Unit of simulated time (`1` step = `1` hour of simulation). |
| 2 | `type` | `category` | `VARCHAR(20)` | Transaction channel (`CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER`). |
| 3 | `amount` | `float64` | `DECIMAL(18, 2)` | Transaction monetary value in simulated local currency. |
| 4 | `nameOrig` | `string` | `VARCHAR(32)` | Unique identifier of the originating customer account. |
| 5 | `oldbalanceOrg` | `float64` | `DECIMAL(18, 2)` | Originator account balance immediately before the transaction. |
| 6 | `newbalanceOrig` | `float64` | `DECIMAL(18, 2)` | Originator account balance immediately after the transaction. |
| 7 | `nameDest` | `string` | `VARCHAR(32)` | Unique identifier of the recipient account (customer `C*` or merchant `M*`). |
| 8 | `oldbalanceDest` | `float64` | `DECIMAL(18, 2)` | Recipient account balance immediately before the transaction. |
| 9 | `newbalanceDest` | `float64` | `DECIMAL(18, 2)` | Recipient account balance immediately after the transaction. |
| 10 | `isFraud` | `int8` | `TINYINT` | Simulated fraud ground-truth label (`1` = simulated fraudulent agent behavior, `0` = legitimate). |
| 11 | `isFlaggedFraud` | `int8` | `TINYINT` | Legacy rule-based alert indicator (`1` = flagged as illegal/high-value attempt, `0` = not flagged). |

---

## 5. Transaction Type Explanation
PaySim models five mobile-money transaction channels:
- **`PAYMENT`**: Customer payment to a merchant (`M*` destination).
- **`TRANSFER`**: Peer-to-peer funds transfer from one customer account to another (`C*` destination).
- **`CASH_OUT`**: Withdrawal of funds from a customer account into cash via an agent.
- **`CASH_IN`**: Deposit of cash into a customer account via an agent.
- **`DEBIT`**: Account debit transaction to a connected financial service/bank account.

---

## 6. Fraud Label Explanation
- **`isFraud` (`0` or `1`):** Indicates transactions executed by simulated malicious agents designed to compromise customer accounts, drain funds via transfers, and cash out.
- **`isFlaggedFraud` (`0` or `1`):** Represents a simplistic legacy detection control in the simulator that flags unusually large transfer attempts exceeding a static threshold. Comparing `isFlaggedFraud` against `isFraud` highlights rule-coverage blind spots and unflagged financial exposure.

---

## 7. Data Quality Observations
- **Local Empirical Audit (`01_data_understanding.ipynb` / `src/data_validation.py`):**
  - **Missing Values & Duplicates:** `0` missing values across all 11 columns; `0` exact duplicate rows; `0` negative amounts or negative balances; `16` zero-amount transactions.
  - **Merchant Accounts (`M*`):** `2,151,495` transactions target merchant destination accounts (`PAYMENT`), where PaySim does not track recipient balances (`oldbalanceDest = 0`, `newbalanceDest = 0`).
  - **Balance Arithmetic Variances:** `3,779,503` originator balance mismatches and `1,163,527` non-merchant destination balance mismatches exist due to PaySim simulation mechanics; raw values are preserved intact.

---

## 8. Dataset Limitations
1. **Synthetic Behavior:** Simulated agent rules cannot fully mirror every nuance of real-world bank fraud or evolving attacker adaptation.
2. **Merchant Opacity:** Missing balance tracking for `M*` accounts limits destination-side balance analysis on `PAYMENT` transactions.
3. **Severe Class Imbalance:** Simulated fraud represents a tiny minority of records, requiring rate, exposure (`SUM(amount)`), and capture-rate metrics rather than raw accuracy.
4. **Static Simulation Window:** Represents a bounded simulated period rather than continuous real-time production streams.

---

## 9. How to Stage the Dataset Locally
1. Visit https://www.kaggle.com/datasets/ealaxi/paysim1 and download the dataset archive.
2. Extract `PS_20174392719_1491204439457_log.csv`.
3. Place the CSV file inside:
   ```text
   financial-fraud-detection/data/raw/PS_20174392719_1491204439457_log.csv
   ```
4. Do not modify or overwrite the raw file; run `notebooks/01_data_understanding.ipynb` in read-only mode.
