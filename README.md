# cursor-skill-weekly-report-consolidation

Cursor Agent Skill：週報紀錄彙整與 AI 潤飾。從多個 xlsx 週報檔提取「各檔最新日期」之紀錄，產出依人員與系統的基本 Markdown，並可透過 AI 整合、潤飾、改寫為最終週報。

## 功能摘要

- **階段一**：從指定目錄內所有 xlsx 讀取週報，依**該檔最新（最晚）日期**取當日所有筆，合併同系統多筆為條列，輸出 `週報最後一筆_依人員與系統_yyyyMMdd.md`。
- **階段二**：解析上述 md，依人員整合並做格式潤飾，輸出 `週報_依人員整合潤飾_yyyyMMdd.md`。
- **階段三**：由 AI（Cursor Agent）對內容進行改寫、潤飾，產出最終週報。

## 需求

- Python 3.x
- `pip install pandas openpyxl`

## 使用方式

在 Cursor 中啟用本 skill 後，只要對 Agent 說「幫我提取週報」或「根據某目錄做週報彙整」，**Agent 會依序自動執行階段一、二、三**（提取 → 依人員整合 → AI 潤飾改寫），一次做完，不需你手動執行 Python。若終端機無法跑 Python，Agent 會改用既有 md 接續階段二、三，或提示你本機執行。

### 階段一：提取週報（可手動執行）

```bash
# 在當前目錄找 xlsx，輸出寫入當前目錄
python scripts/extract_last_weekly.py

# 指定 xlsx 所在目錄
python scripts/extract_last_weekly.py /path/to/xlsx/folder
```

- xlsx 檔名底線後為員工姓名（例：`114年一周工作報告_ 劭昌經理.xlsx` → 劭昌經理）。
- 表單欄位：A = 日期，B = 系統別，D = 工作週報內容（若為 C 欄請改腳本內 `COL_CONTENT = 2`）。

### 階段二：依人員整合（格式潤飾）

```bash
# 當前目錄找最新的「週報最後一筆_依人員與系統_*.md」並輸出
python scripts/integrate_by_person.py

# 指定目錄或來源檔
python scripts/integrate_by_person.py /path/to/folder
python scripts/integrate_by_person.py /path/to/週報最後一筆_依人員與系統_20260222.md
```

### 階段三：AI 潤飾改寫

由 Cursor Agent 讀取階段一或階段二產出的 md，依人員與系統逐段改寫、潤飾後寫入新檔（或覆寫）。需在 Cursor 中透過對話或本 skill 觸發。

## 安裝為 Cursor Skill

1. 複製本 repo 至 Cursor 的 skills 目錄，並命名為 `weekly-report-consolidation`：
   - **Windows**：`%USERPROFILE%\.cursor\skills\weekly-report-consolidation`
   - **macOS / Linux**：`~/.cursor/skills/weekly-report-consolidation`
2. 將本 repo 根目錄的 `SKILL.md` 與 `scripts/` 放入上述資料夾（結構為 `weekly-report-consolidation/SKILL.md`、`weekly-report-consolidation/scripts/...`）。

或使用 [Cursor skill-manager](https://github.com/cursor/skill-manager) 等工具從本 GitHub repo 安裝。

## 授權

MIT License（見 [LICENSE](LICENSE)）。
