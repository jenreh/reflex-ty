# Security

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private vulnerability reporting for
this repository.

## Secure defaults

- `betterleaks` scans every commit and pull request for secrets.
- Dependencies are locked in `uv.lock` and audited by `task audit` and in CI.
- GitHub Actions and pre-commit hooks are pinned to commit SHAs, tool downloads to
  checksums, and Dependabot keeps them current after a 7-day cooldown.
