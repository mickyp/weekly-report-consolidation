# 推送到 GitHub 的步驟

本資料夾為「一個 repo 一個 skill」的內容，請依下列步驟在**本資料夾內**建立 Git 並推送到 GitHub。

## 1. 在本資料夾內初始化 Git 並提交

在終端機中執行（請將路徑改為你的實際路徑）：

```powershell
cd "c:\週報測試\cursor-skill-weekly-report-consolidation"
git init
git add .
git commit -m "Initial commit: weekly-report-consolidation skill"
```

## 2. 在 GitHub 建立新 repo

1. 開啟 https://github.com/new
2. **Repository name**：例如 `cursor-skill-weekly-report-consolidation`
3. **Description**（選填）：例如 `Cursor skill: 週報紀錄彙整與 AI 潤飾`
4. 選擇 **Public**，**不要**勾選 "Add a README file"（本地已有）
5. 按 **Create repository**

## 3. 連結遠端並推送

建立好 repo 後，GitHub 會顯示類似指令。在你的**本資料夾**下執行（請把 `YOUR_USERNAME` 換成你的 GitHub 帳號）：

```powershell
git remote add origin https://github.com/YOUR_USERNAME/cursor-skill-weekly-report-consolidation.git
git branch -M main
git push -u origin main
```

若使用 SSH：

```powershell
git remote add origin git@github.com:YOUR_USERNAME/cursor-skill-weekly-report-consolidation.git
git branch -M main
git push -u origin main
```

完成後，GitHub 上就會只有本 skill 的檔案（README.md、SKILL.md、scripts/、.gitignore、LICENSE）。

---

**若你已在父目錄（週報測試）執行過 git init**：請先刪除父目錄的 `.git` 資料夾，再於**本資料夾**內執行上述步驟 1～3。
