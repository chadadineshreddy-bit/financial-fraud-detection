# GitHub Upload Guide — Financial Fraud Detection & Transaction Intelligence

Follow these steps from inside the `financial-fraud-detection/` folder to publish your portfolio repository safely without leaking credentials or large CSV files.

> **Important Note:** `financial-fraud-detection/` currently sits inside a parent folder (`pdfmaker/`) that has its own `.git` directory. Initialize a **separate** Git repository inside `financial-fraud-detection/` before pushing to your standalone GitHub portfolio repo.

---

## 1. Navigate & Initialize Git
```powershell
cd "c:\Users\chada dinesh reddy\Desktop\pdfmaker\financial-fraud-detection"
git init
git branch -M main
```

## 2. Check Repository Status & Verify Security Exclusions
Confirm `.env`, `data/raw/*.csv`, `data/processed/*.csv`, and `__pycache__/` do **not** appear in untracked files:
```powershell
git status
```
If `.env` or any `.csv` file ever appears, verify `.gitignore` is intact and remove cached tracking before committing:
```powershell
git rm --cached .env
```

## 3. Stage & Commit Files
```powershell
git add .
git status
git commit -m "Initial commit: Financial Fraud Detection & Transaction Intelligence portfolio project"
```

## 4. Connect Remote GitHub Repository
1. Create a new public (or private) repository on GitHub (do **not** initialize with a second README/license if you already have them locally).
2. Add the remote URL:
```powershell
git remote add origin https://github.com/<your-username>/financial-fraud-detection.git
git remote -v
```

## 5. Push to GitHub
```powershell
git push -u origin main
```

---

## 6. Resolving Common Push Errors

| Error Message | Cause | Fix |
| :--- | :--- | :--- |
| `GH001: Large files detected (exceeds 100 MB)` | Raw or processed PaySim CSV (`>100 MB`) was staged into Git history. | Ensure `.gitignore` excludes `*.csv`, run `git rm --cached data/raw/*.csv`, and amend/recreate the commit before pushing. |
| `failed to push some refs` / `non-fast-forward` | GitHub repo was initialized with an existing README/LICENSE commit. | Run `git pull origin main --allow-unrelated-histories`, resolve any conflict, then run `git push -u origin main`. |
| `Authentication failed` / `403` | Password auth disabled on GitHub HTTPS remotes. | Use a GitHub Personal Access Token (PAT) via Git Credential Manager or configure an SSH remote (`git@github.com:<user>/financial-fraud-detection.git`). |
| `remote origin already exists` | Remote was previously configured. | Update it with `git remote set-url origin <your-repo-url>`. |
