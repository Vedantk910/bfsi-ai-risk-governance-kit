# CI workflows (staged, not yet in `.github/`)

This folder holds two GitHub Actions workflows that the machine which pushed
this repo could not commit to `.github/workflows/` (the GitHub token in use
lacks the `workflow` scope - GitHub refuses to let such tokens write
workflow files by design).

## Install (one command each)

```powershell
New-Item -ItemType Directory .github/workflows -Force
copy ci\tests.yml .github\workflows\tests.yml
copy ci\deploy-vercel.yml .github\workflows\deploy-vercel.yml
git add .github/workflows
git commit -m "ci: add pipeline test + Vercel deploy workflows"
git push
```

## What each does

- **`tests.yml`** - on every push/PR: runs the full seed-42 pipeline,
  re-verifies the hash-chained ledger, runs the 15-assertion pytest suite,
  and builds the React dashboard. Green check on the PR.
- **`deploy-vercel.yml`** - on `main` pushes touching `src/` or
  `site-react/`: regenerates `data.json` from the pipeline, builds, and
  deploys to Vercel production. Skips itself unless a `VERCEL_TOKEN`
  secret is set (repo → Settings → Secrets and variables → Actions).

Once installed, the static "tests" badge in the README can be swapped
for the live Actions-badge URL.
