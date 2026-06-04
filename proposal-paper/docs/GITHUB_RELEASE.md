# GitHub release

**Repository:** https://github.com/Fatihmaull/paper-ares-system

## First push (from repo root)

```powershell
cd c:\Users\LENOVO\Documents\ares-proposal-paper
# Paper + pipeline live under proposal-paper/
git init
git add .
git commit -m "ARES v0.1.0-pipeline: proposal, dataset, eval, agents, Helius drivers"
git branch -M main
git remote add origin https://github.com/Fatihmaull/paper-ares-system.git
git push -u origin main
git tag v0.1.0-pipeline
git push origin v0.1.0-pipeline
```

**Never commit `.env`** — only `.env.example`.

## After empirical runs

```bash
git tag v1.0.0
git push origin v1.0.0
```
