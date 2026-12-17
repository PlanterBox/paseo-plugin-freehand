# paseo-plugin-freehand

A server-only [Paseo](https://paseo.sh) provider plugin that registers
[Microsoft FreeHand](https://github.com/microsoft/FreeHand) as a coding agent. It uses Paseo's ACP shim
(`runAcpProvider` from `@getpaseo/plugin/server/acp`) to run `freehand acp` (Agent Client Protocol v1 over stdio).

> **Security: FreeHand is alpha and has no sandbox, and Paseo does not gate its commands.**
> - FreeHand's bash commands execute directly with your user's permissions on the daemon machine.
> - In this version (FreeHand 0.1.5 over ACP) FreeHand emits tool calls **without** ACP permission requests,
>   so Paseo does **not** prompt for or approve them. Paseo's approval overlay gives no protection here:
>   an agent on the `freehand` provider behaves like running `freehand` directly.
> - For untrusted code or repos, run FreeHand (the daemon/workspace) inside a container or VM, as
>   recommended in FreeHand's `docs/security.md`. macOS and Linux only.

## Install

1. Install FreeHand and make sure the daemon can find it:
   ```sh
   uv tool install freehand-ai
   freehand --version        # 0.1.5 tested; binary typically ~/.local/bin/freehand
   ```
2. Log in once, from a terminal (ACP has no interactive login; unauthenticated prompts fail with instructions):
   ```sh
   freehand login
   ```
3. Install the plugin into the local daemon (requires `pluginsEnabled: true` in `~/.paseo/config.json`):
   ```sh
   npm install && npm run typecheck
   paseo plugin install "$(pwd)"
   paseo plugin ls freehand        # status: running
   paseo plugin logs freehand
   paseo provider ls               # FreeHand listed as available
   ```
   After editing source: `paseo plugin reload freehand`.

## Choosing a model

FreeHand exposes no model or mode selectors over ACP, so the plugin fills the gap for display:

- **The picker shows FreeHand's configured model.** On catalog discovery the plugin reads the `model` field
  of `~/.freehand/config.json` (e.g. `"model": "gpt-6.3-astra"`) and lists it as the single, default model.
  Without it Paseo's picker would be empty and FreeHand could not be selected when creating a workspace.
  If the file is missing or has no `model`, the catalog stays empty; run `freehand` once to create the config.
  Set `FREEHAND_HOME` in the daemon environment if your config lives elsewhere.
- **Changing it:** edit `model` in `~/.freehand/config.json`. The catalog cache key includes the configured
  model, so the picker refreshes on the next catalog refresh; if it doesn't, run
  `paseo plugin reload freehand`.
- **The picker entry is a reflection, not a control.** FreeHand ignores Paseo's model selection over ACP and
  always uses its own config. To pin a model for Paseo only, override the provider command in the daemon
  config (`~/.paseo/config.json`); flags go **before** `acp`:
  ```json
  { "agents": { "providers": { "freehand": {
    "command": ["/Users/you/.local/bin/freehand", "--model", "gpt-6.3-astra", "acp"]
  } } } }
  ```
  Then `paseo reload`. The picker still shows the model from `config.json`, so keep the two in sync. Use an
  absolute path if the daemon's PATH lacks `~/.local/bin`. Never put API keys in arguments.

Overrides affect new sessions only.

## Smoke test

`scripts/acp_smoke.py` talks to `freehand acp` directly:

```sh
FREEHAND_BIN=$(command -v freehand) python3 -I scripts/acp_smoke.py            # initialize only
FREEHAND_BIN=$(command -v freehand) python3 -I scripts/acp_smoke.py --prompt   # + one safe prompt
```

`--prompt` runs in a throwaway empty temp dir, asks the model to reply `READY` without running commands,
refuses any permission request, and deletes the dir. It needs a completed `freehand login`.

## Layout

```
paseo-plugin.json   manifest (id: freehand, paseo >=0.21.6)
index.server.ts     registers the provider via runAcpProvider
server/models.ts    reads the model from ~/.freehand/config.json for the picker
icon.svg            provider icon (must be a file; Lucide names are rejected)
OVERVIEW.md         registry listing text
scripts/            ACP smoke test (not part of the plugin bundle)
```

## Limits

- No model/mode/thinking selectors (FreeHand ACP limitation); the single model entry mirrors `config.json`.
- No Paseo approval prompts for FreeHand tool calls in this version (see the security note above).
- Not published; no remote configured.
