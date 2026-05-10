# Publishing to GitHub (clean history)

Use a **generic clone path** on your machine. Do not paste internal hostnames or secrets into commits.

## First-time or squashed public history

```bash
cd /path/to/software-approval-reference
git checkout --orphan publish-main
git add -A
git status
git commit -m "Initial public release: software intake reference and tooling"
git branch -M main
git remote add origin https://github.com/YOU/software-approval-reference.git
git push -u -f origin main
```

Omit `-f` if the remote `main` is empty. Use `-f` only when you intend to replace remote history.

## Tags

```bash
git tag -a v1.0.0 -m "First public release"
git push origin v1.0.0
```

## Before push

- Confirm `tools/.env` is **not** tracked (see root `.gitignore`).
- If your global Git configuration ignores all dotfiles, you may need `git add -f .gitignore` so the repo's ignore rules are actually published.
- Search the tree for keys, internal URLs, and ticket IDs.
- Do not add `Co-authored-by:` lines unless you want shared attribution.
