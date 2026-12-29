# Release

## Once

1. Create the GitHub repository `jenreh/reflex-ty` and push.
2. On PyPI, add a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/):
   project `reflex-ty`, owner `jenreh`, repository `reflex-ty`, workflow
   `05_publish_to_pypi.yml`, environment `pypi`.
3. In the repository settings, create the environment `pypi`.

## First release

The version is already `0.1.0`, so there is nothing to bump. Create the release
from a pushed `main`:

```bash
gh release create v0.1.0 --generate-notes
```

## Each release

Releases follow the [Conventional Commits](https://www.conventionalcommits.org)
since the last tag. To see the next version and the release notes:

```bash
task release:suggest
```

From a clean `main`, this raises the version, commits, pushes and creates the
GitHub release. The workflow then tests, builds and uploads the package.

```bash
task release:build
```

A ruleset that requires pull requests for `main` rejects that push unless you
may bypass it.
