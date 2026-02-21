---
name: weekly-report-consolidation
description: Full pipeline for weekly work reports: (1) extract from xlsx into a basic Markdown by person and system, (2) produce basic 週報工作檔, (3) use AI to integrate, polish and rewrite into a final 依人員整合潤飾 Markdown. Use when the user asks for 週報彙整、提取週報、產生週報工作檔、AI 潤飾週報、整合潤飾改寫、或 consolidating/polishing weekly reports from Excel.
---

# 週報紀錄彙整與 AI 潤飾 (Weekly Report Pipeline)

## When to use

- User wants to **extract** weekly reports from xlsx and get a **basic** consolidated file.
- User wants a **final** report that is **integrated by person** and **AI-polished** (整合、潤飾、改寫).
- Keywords: 週報彙整、一週工作報告、提取週報、產生基本週報工作檔、透過 AI 整合潤飾改寫、依人員列出週報.

## Agent 執行責任：每次週報彙整必須**依序自動做完階段一、二、三**

當使用者要求**提取週報**或**週報彙整**時，Agent **必須一次依序執行階段一 → 階段二 → 階段三**，不要只做一二再詢問是否做三。

1. **階段一**：在終端機執行提取腳本（`python extract_2025_last_weekly.py [xlsx目錄]` 或 `python scripts/extract_last_weekly.py [xlsx目錄]`），產出 `週報最後一筆_依人員與系統_yyyyMMdd.md`。若無法執行 Python，則回報並改為使用該目錄下**既有**之最新一份同檔名 pattern 的 md，並接續階段二、三。
2. **階段二**：在終端機執行 `python integrate_by_person.py [目錄]`（目錄同階段一），產出 `週報_依人員整合潤飾_yyyyMMdd.md`。若無法執行，則由 Agent 自行解析階段一產出的 md（「一、依人員列出」區段），產出依人員整合的初稿並寫入同檔名。
3. **階段三**：Agent **必須**讀取階段二產出的 `週報_依人員整合潤飾_yyyyMMdd.md`，對每人每系統的內容進行 **AI 潤飾改寫**（改寫文句、修錯與冗贅、條列整理、統一語氣），寫回同一檔案或另存新檔，並回覆使用者最終檔案路徑與摘要。

僅當使用者**明確只要求某一階段**（例如「只要提取」「只要 AI 潤飾」）時，才只執行該階段。

## Full workflow (三階段)

### 階段一：提取週報，產生基本週報工作檔

1. **xlsx 目錄（參數）**：
   - **有傳參數**：在該目錄下尋找 xlsx 週報，輸出的 md 也寫入該目錄。
   - **未傳參數**：使用「執行當下」的當前目錄（`os.getcwd()`，即執行 python 或 skill 時所在目錄）。
2. **來源**：該目錄內所有 `.xlsx`（檔名底線後為員工姓名）。跳過以 `~$` 開頭的 Excel 暫存檔。
3. **xlsx 欄位**（依實際表單調整）：
   - **A**：日期（支援 2025/12/16、2025-12-16、114/12/16 等）。用於找該檔**最新（最晚）日期**，不限年度。
   - **B**：系統別。
   - **D**：工作週報內容（若表單為 C 欄則將腳本 `COL_CONTENT` 改為 2）。同一天可多筆，同一系統別多筆合併為條列。
4. **邏輯**：每檔讀取所有工作表，A 欄可解析為日期的列全部納入；找出該檔**最新（最晚）日期**，保留該日所有筆；同一人員、同一系統別的多筆合併為一條列區塊。
5. **輸出**：`週報最後一筆_依人員與系統_yyyyMMdd.md`（尾端為**執行日** yyyyMMdd，避免覆蓋）。標題「週報彙整（依各檔最新日期）」，說明為「該 xlsx 最新（最晚）日期」之紀錄。

**執行**：由 Agent 在終端機執行（使用者不需手動跑）。指令：`python extract_2025_last_weekly.py` 或 `python extract_2025_last_weekly.py [xlsx目錄]` 或 `python scripts/extract_last_weekly.py [xlsx目錄]`。依賴：`pip install pandas openpyxl`。

### 階段二：解析基本週報工作檔

1. **輸入**：階段一產生的 `週報最後一筆_依人員與系統_yyyyMMdd.md`，或任意符合「一、依人員列出」＋「二、依系統列出」結構的 md。
2. **目錄／檔案參數**：
   - **傳目錄**：在該目錄找最新的 `週報最後一筆_依人員與系統_*.md`，輸出也寫入該目錄。
   - **傳檔案路徑**：直接以該 md 為來源，輸出寫入該檔案所在目錄。
   - **未傳參數**：使用當前目錄尋找來源檔並輸出。
3. **解析**：只處理「## 一、依人員列出」到「## 二、依系統列出」之間；依 `### 人名`、`#### 系統：XXX` 切出每人各系統區塊。
4. **輸出**：`週報_依人員整合潤飾_yyyyMMdd.md`（尾端為執行日 yyyyMMdd）。

執行：`python integrate_by_person.py` 或 `python integrate_by_person.py [目錄]` 或 `python integrate_by_person.py [來源檔路徑]`。僅做解析＋格式正規化，**不做** AI 改寫。

### 階段三：透過 AI 整合、潤飾與改寫，產出最終 Markdown

1. **整合**：依「人員」彙總，每人一節（`## 人名`），底下依系統別（**粗體**）列出該員在該系統的工作紀錄。
2. **潤飾與改寫**（由 **AI** 執行）：改寫文句、修正錯誤與冗贅、條列整理、統一語氣與格式；技術代號與專有名詞保留。
3. **輸出**：可覆寫或另存 `週報_依人員整合潤飾_yyyyMMdd.md`，標題如「週報依人員整合潤飾」，說明「各系統工作紀錄已由 AI 潤飾」。

階段三由 Agent 讀取階段二產出的 md，逐段以自然語言改寫後寫入（覆寫或另存）；**每次週報彙整預設為一→二→三依序執行完畢**。

## Output templates

**基本檔（階段一輸出檔名與標題）**

- 檔名：`週報最後一筆_依人員與系統_yyyyMMdd.md`
- 標題：`# 週報彙整（依各檔最新日期）`
- 內含：一、依人員列出；二、依系統列出。

**最終檔（階段三）**

- 檔名：`週報_依人員整合潤飾_yyyyMMdd.md`（或由 Agent 另存）
- 標題：`# 週報依人員整合潤飾`
- 每人一節，系統別粗體，內容經 AI 改寫。

## Optional

- **工作內容欄位**：若實際表單為 C 欄，將提取腳本中 `COL_CONTENT = 3` 改為 `2`。
