# reflex-ty

Type check [Reflex](https://reflex.dev) apps with
[ty](https://docs.astral.sh/ty/). State vars keep plain annotations and are
still typed correctly:

```python
class State(rx.State):
    count: int = 0

State.count          # NumberVar[int], in components
self.count           # int, in event handlers
State.count.upper()  # error
```

Without the plugin, ty sees `State.count` as an `int` and reports calls such as
`State.count.to_string()`.

Ty has no plugin system of its own. reflex-ty is a plugin for
[ty-extended](https://github.com/regularkevvv/ty-extended), which runs plugins
around the official `ty`. reflex-ty is not affiliated with Reflex or Astral.

## Requirements

- Python 3.11 or newer
- Reflex 0.12 or newer
- [uv](https://docs.astral.sh/uv/)

## Install

```bash
uv add --dev reflex-ty
```

The package has no dependencies, so it does not change your versions of Reflex
or ty.

## Check your code

Run this in the project folder, where `.venv` is the project's environment:

```bash
uvx --from ty-extended==0.92.0 tyx check --python .venv -c plugins.enabled=true -c plugins.auto-discover=true
```

`uvx` runs ty-extended in its own environment. It brings a `ty` older than 0.1.
To check with the `ty` that your project installs, including 1.x, add its path:

```bash
uvx --from ty-extended==0.92.0 tyx check --ty .venv/bin/ty --python .venv -c plugins.enabled=true -c plugins.auto-discover=true
```

The examples use the version of ty-extended that reflex-ty is tested with.

## Configuration

`tyx` reads `[tool.ty]` from `pyproject.toml`, so the settings you already have
apply. Keep the plugin settings out of it: plain `ty` rejects
`[tool.ty.plugins]`.

To avoid the long command, or if your configuration has
`[[tool.ty.overrides]]` (see [Limits](#limits)), put the settings for `tyx` in
their own file, `tyx.toml`. It uses the keys of `[tool.ty]` without that prefix:

```toml
[environment]
root = ["."]

[plugins]
enabled = true
auto-discover = true
```

```bash
uvx --from ty-extended==0.92.0 tyx check --config-file tyx.toml --python .venv
```

### uv workspaces

List the source folders. Otherwise states that inherit from a state in another
module are not recognized:

```toml
[environment]
root = ["packages/my-package/src", "."]
```

In `pyproject.toml`, the table is `[tool.ty.environment]`.

### Base states from other packages

reflex-ty recognizes states that inherit from Reflex's own states. If your
states inherit from a state that an installed package defines, name that class
in a manifest of your own:

1. Copy the manifest of the installed plugin:

   ```bash
   mkdir -p .ty && cp .venv/lib/python3.*/site-packages/reflex_ty/ty-plugin.json .ty/
   ```

2. In `.ty/ty-plugin.json`, change `id` to `reflex-ty-local` and add the class
   to `claims.classes`:

   ```json
   { "kind": "subclass-of", "base-qualified-name": "my_library.states.UserState" }
   ```

3. Register it in `tyx.toml` in place of auto-discovery. Paths are relative to
   `tyx.toml`; adjust the Python version in `path`:

   ```toml
   [plugins]
   enabled = true
   auto-discover = false

   [[plugins.plugin]]
   id = "reflex-ty-local"
   runtime = "monty"
   trusted = true
   path = ".venv/lib/python3.14/site-packages/reflex_ty/monty.py"
   manifest-path = ".ty/ty-plugin.json"
   ```

Copy the manifest again when you upgrade reflex-ty.

## Event triggers

Ty rejects `rx.EventHandler[spec]`, because `spec` is a function, and a plugin
cannot change how ty reads an annotation. Write what Reflex builds from it:

```python
from typing import Annotated

on_open: Annotated[rx.EventHandler, spec]
```

## Limits

- **Event handlers with default arguments** are not covered. `State.add(1)` for
  `def add(self, n: int, step: int = 1)` is still reported.
- **`on_click=lambda: ...`** with no arguments is rejected by ty itself.
- **Type aliases** as annotations (`Status = Literal["a"]`) give a plain `Var`.
- **Editable installs** of reflex-ty are not discovered.
- **ty-extended 0.92.0 crashes** with a stack overflow when the virtual
  environment is outside the project folder, or when the configuration has
  `[[tool.ty.overrides]]` and a plugin is on. For the second, use a `tyx.toml`
  without overrides.
- **Windows:** ty-extended 0.92.0 crashes with a stack overflow there as soon as
  the plugin runs.
- **Editors** need `tyx server` in place of `ty server`. This is not tested.

## Development

You need [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev).

```bash
task init
```

| Command | What it does |
|---|---|
| `task test` | Installs the plugin and runs pytest |
| `task lint` | Formats with ruff and type checks with ty |
| `task pre-commit` | Runs all hooks on every file, including betterleaks |
| `task audit` | Checks the locked dependencies for known vulnerabilities |

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org),
and branch names follow
[BRANCHING.md](https://github.com/jenreh/reflex-ty/blob/main/BRANCHING.md).
Releases are described in
[docs/release.md](https://github.com/jenreh/reflex-ty/blob/main/docs/release.md).

## License

[MIT](https://github.com/jenreh/reflex-ty/blob/main/LICENSE.md)
