# -*- coding: utf-8 -*-
"""
讀取「週報最後一筆_依人員與系統」之 md（可帶 yyyyMMdd 尾碼），
依「人員」整合各系統工作紀錄並潤飾，輸出至新 Markdown 檔案（檔名尾端加 yyyyMMdd）。

用法：python integrate_by_person.py [目錄或來源檔路徑]
  - 傳目錄：在該目錄找最新的 週報最後一筆_依人員與系統_*.md，輸出也寫入該目錄。
  - 傳檔案路徑：直接使用該 md 為來源，輸出寫入該檔案所在目錄。
  - 未傳參數：使用「執行當下」的當前目錄尋找來源檔並輸出。
"""
import os
import re
import sys
from datetime import datetime

INPUT_PREFIX = "週報最後一筆_依人員與系統"
OUTPUT_PREFIX = "週報_依人員整合潤飾"


def normalize_content(text):
    """潤飾：統一空白、換行、條列格式。"""
    if not text or not str(text).strip():
        return ""
    s = str(text).strip()
    s = re.sub(r"\r\n?", "\n", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    s = re.sub(r"(\d+)\.([^\s\n])", r"\1. \2", s)
    return s.strip()


def parse_by_person(md_path):
    """解析「一、依人員列出」區段，回傳 { 人名: [ (系統別, 內容), ... ] }。"""
    with open(md_path, "r", encoding="utf-8") as f:
        content = f.read()
    start = content.find("## 一、依人員列出")
    end = content.find("## 二、依系統列出")
    if start == -1:
        return {}
    section = content[start:end if end != -1 else None]
    by_person = {}
    current_person = None
    current_system = None
    current_lines = []

    def flush_block():
        nonlocal current_system, current_lines
        if current_person is not None and current_system is not None and current_lines:
            text = "\n".join(current_lines).strip()
            if text:
                by_person.setdefault(current_person, []).append((current_system, text))
        current_lines = []

    for line in section.split("\n"):
        stripped = line.strip()
        if stripped.startswith("### ") and not stripped.startswith("#### "):
            flush_block()
            current_person = stripped[4:].strip()
            current_system = None
            continue
        if stripped.startswith("#### 系統："):
            flush_block()
            current_system = stripped[7:].strip()
            continue
        if stripped == "---":
            flush_block()
            continue
        if current_person is not None:
            current_lines.append(line)
    flush_block()
    return by_person


def _find_latest_input(base):
    """找尋最新一份 週報最後一筆_依人員與系統_*.md。"""
    import glob
    pattern = os.path.join(base, INPUT_PREFIX + "*.md")
    candidates = [p for p in glob.glob(pattern) if os.path.isfile(p)]
    if not candidates:
        return None
    def key(p):
        name = os.path.basename(p)
        if name.endswith(".md") and "_" in name:
            suffix = name.replace(INPUT_PREFIX, "").strip("_").replace(".md", "")
            if len(suffix) == 8 and suffix.isdigit():
                return (suffix, os.path.getmtime(p))
        return ("00000000", os.path.getmtime(p))
    return max(candidates, key=key)


def main():
    if len(sys.argv) > 1 and os.path.isdir(sys.argv[1]):
        base = os.path.abspath(sys.argv[1])
    elif len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        base = os.path.dirname(os.path.abspath(sys.argv[1]))
    else:
        base = os.getcwd()
    os.chdir(base)

    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        input_path = os.path.abspath(sys.argv[1])
    else:
        input_path = _find_latest_input(base)
    if not input_path or not os.path.isfile(input_path):
        print(f"找不到來源檔（請指定路徑，或於目錄放置 {INPUT_PREFIX}_yyyyMMdd.md）")
        return

    by_person = parse_by_person(input_path)
    if not by_person:
        print("未解析到任何人員資料，請確認來源檔含「一、依人員列出」區段。")
        return

    date_suffix = datetime.now().strftime("%Y%m%d")
    out_path = os.path.join(base, f"{OUTPUT_PREFIX}_{date_suffix}.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# 週報依人員整合潤飾\n\n")
        f.write("以下依**人員**彙整各檔最新日期之週報，各系統工作紀錄已整合並經潤飾。\n\n")
        f.write("---\n\n")
        for person in sorted(by_person.keys()):
            f.write(f"## {person}\n\n")
            for sys_name, block in by_person[person]:
                f.write(f"**{sys_name}**\n\n")
                f.write(normalize_content(block))
                f.write("\n\n")
            f.write("---\n\n")

    print(f"已輸出：{out_path}")
    print(f"處理人員數：{len(by_person)}")


if __name__ == "__main__":
    main()
