# Development guide

## Installation

Install the `stix2graph` command with [pipx](https://pipx.pypa.io), from the root of this repository:

```bash
pipx install --editable .
```

The command works from any directory, and changes to the code take effect immediately. Reinstall it after changing the dependencies or scripts in `pyproject.toml`:

```bash
pipx install --force --editable .
```