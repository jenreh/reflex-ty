# Release

## Once

1. Create the GitHub repository `jenreh/reflex-ty` and push.
2. On PyPI, add a [pending trusted publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/):
   project `reflex-ty`, owner `jenreh`, repository `reflex-ty`, workflow
   `02_publish_to_pypi.yml`, environment `pypi`.
3. In the repository settings, create the environment `pypi`.

## Each release

1. Raise the version and update the lock file:

   ```bash
   uv run bump-my-version bump patch
   ```

   ```bash
   uv lock
   ```

2. Commit and push.
3. Publish a GitHub release with the tag `v<version>`. The workflow tests,
   builds and uploads the package.
