# -*- coding: utf-8 -*-
"""
從指定目錄內所有 xlsx 提取週報：依該檔「最新（最晚）日期」取當日所有紀錄，
依人員與系統潤飾後輸出為 Markdown。員工姓名為檔名「底線後面」的字。
輸出檔名尾端加上 yyyyMMdd（執行日）避免覆蓋。

用法：python extract_last_weekly.py [xlsx目錄]
  - 有傳 [xlsx目錄]：在該目錄下尋找 xlsx 週報，輸出 md 也寫入該目錄。
  - 未傳參數：使用「執行當下」的當前目錄（例如執行 python 或 skill 時所在目錄）。
"""
import os
import re
from datetime import datetime
try:
    import pandas as pd
except ImportError:
    print("請先安裝：pip install pandas openpyxl")
    exit(1)

def person_from_filename(filename):
    """從檔名取得員工姓名：底線後面的字。例：114年一周工作報告_ 劭昌經理.xlsx -> 劭昌經理"""
    base = filename.replace(".xlsx", "").replace(".XLSX", "").strip()
    if "_" in base:
        return base.rsplit("_", 1)[-1].strip()
    return base

# 固定欄位：A=日期, B=系統別, C=(略), D=工作週報內容
COL_DATE = 0   # Column A
COL_SYSTEM = 1 # Column B
COL_CONTENT = 3  # Column D

def _date_to_ts(val):
    """將日期值轉成可比較的 Timestamp，無法解析則回傳 None。"""
    if pd.isna(val):
        return None
    try:
        dt = pd.to_datetime(val, errors="coerce")
        return dt if pd.notna(dt) else None
    except Exception:
        return None

def get_latest_date_records(path):
    """
    讀取單一 xlsx，固定使用 A=日期、B=系統別、D=工作週報內容。
    依該檔「最新（最晚）日期」取當日所有紀錄（同一天可多筆）。不限年度。
    回傳 list of (date_val, system_val, content_val)，若無資料則回傳 []。
    """
    xl = pd.ExcelFile(path)
    all_dated_rows = []

    for name in xl.sheet_names:
        df = pd.read_excel(path, sheet_name=name, header=None)
        if df.empty or df.shape[0] < 1:
            continue
        if df.shape[1] <= COL_CONTENT:
            continue
        start = 0
        first = df.iloc[0]
        c0 = str(first.iloc[COL_DATE]) if COL_DATE < len(first) else ""
        c1 = str(first.iloc[COL_SYSTEM]) if COL_SYSTEM < len(first) else ""
        c2 = str(first.iloc[COL_CONTENT]) if COL_CONTENT < len(first) else ""
        if any(k in c0 for k in ["日期", "週", "填表"]) or any(k in c1 for k in ["系統"]) or any(k in c2 for k in ["週報", "內容", "工作"]):
            start = 1
        for i in range(start, len(df)):
            cell = df.iloc[i, COL_DATE]
            if _date_to_ts(cell) is not None:
                date_val = df.iloc[i, COL_DATE]
                system_val = df.iloc[i, COL_SYSTEM] if df.shape[1] > COL_SYSTEM else None
                content_val = df.iloc[i, COL_CONTENT] if df.shape[1] > COL_CONTENT else None
                all_dated_rows.append((date_val, system_val, content_val))

    if not all_dated_rows:
        return []
    last_date = None
    for date_val, _, _ in all_dated_rows:
        ts = _date_to_ts(date_val)
        if ts is not None:
            d = getattr(ts, "normalize", lambda: ts)() if hasattr(ts, "normalize") else ts
            if last_date is None or d >= last_date:
                last_date = d
    if last_date is None:
        return all_dated_rows
    def _same_day(ts):
        if ts is None:
            return False
        t = getattr(ts, "normalize", lambda: ts)() if hasattr(ts, "normalize") else ts
        return t == last_date
    return [(d, s, c) for d, s, c in all_dated_rows if _same_day(_date_to_ts(d))]

def polish(text):
    if pd.isna(text) or text is None:
        return ""
    s = str(text).strip().replace("\r\n", "\n").replace("\r", "\n")
    return re.sub(r"\n{3,}", "\n\n", s)

def main():
    import sys
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        base = os.path.abspath(sys.argv[1])
    else:
        base = os.getcwd()
    os.chdir(base)

    xlsx_files = [f for f in os.listdir(base) if f.lower().endswith(".xlsx") and not f.startswith("~$")]
    xlsx_files.sort()
    if not xlsx_files:
        print("工作區中未找到 xlsx 檔案。")
        return

    by_person = {}
    by_system = {}
    for filename in xlsx_files:
        path = os.path.join(base, filename)
        person = person_from_filename(filename)
        records = get_latest_date_records(path)
        if not records:
            by_person.setdefault(person, {}).setdefault(None, []).append(f"*（無法取得該檔最新日期之週報：{filename}）*")
            continue
        for date_val, system_val, content_val in records:
            system_value = str(system_val).strip() if pd.notna(system_val) and str(system_val).strip() else None
            sys_key = system_value or "未分類"
            content = polish(content_val) if content_val is not None else ""
            by_person.setdefault(person, {}).setdefault(sys_key, []).append(content)
            by_system.setdefault(sys_key, {}).setdefault(person, []).append(content)

    def format_listed(items):
        cleaned = [s.strip() for s in items if s and str(s).strip()]
        if not cleaned:
            return ""
        if len(cleaned) == 1:
            return cleaned[0]
        return "\n\n".join(f"{i+1}. {c}" for i, c in enumerate(cleaned))

    date_suffix = datetime.now().strftime("%Y%m%d")
    out_path = os.path.join(base, f"週報最後一筆_依人員與系統_{date_suffix}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# 週報彙整（依各檔最新日期）\n\n")
        f.write("以下為各人一週工作報告中**該 xlsx 最新（最晚）日期**之紀錄，經潤飾後依「人員」與「系統」列出；同一系統別多筆工作紀錄已整合條列。\n\n")
        f.write("---\n\n")
        f.write("## 一、依人員列出\n\n")
        for person in sorted(by_person.keys()):
            f.write(f"### {person}\n\n")
            for sys_name in sorted(by_person[person].keys(), key=lambda x: (x is None, str(x))):
                contents = by_person[person][sys_name]
                if sys_name:
                    f.write(f"#### 系統：{sys_name}\n\n")
                f.write(format_listed(contents))
                f.write("\n\n")
            f.write("---\n\n")
        f.write("## 二、依系統列出\n\n")
        for sys_name in sorted(by_system.keys()):
            f.write(f"### {sys_name}\n\n")
            for person in sorted(by_system[sys_name].keys()):
                contents = by_system[sys_name][person]
                f.write(f"#### {person}\n\n")
                f.write(format_listed(contents))
                f.write("\n\n")
            f.write("---\n\n")

    print(f"已輸出：{out_path}")
    print(f"處理檔案數：{len(xlsx_files)}")

if __name__ == "__main__":
    main()
