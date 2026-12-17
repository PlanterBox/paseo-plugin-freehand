Adds Microsoft FreeHand as a coding agent provider in Paseo.

FreeHand is an agent harness with a short runtime description, one bash tool, and a model that manages its own context. This plugin launches `freehand acp` and lets Paseo's built-in ACP adapter handle sessions, prompts, and the timeline. The plugin contains no UI and no custom protocol code.

## Setup

- Requires Paseo 0.21.6 or later, and macOS or Linux (FreeHand does not support Windows).
- Install the FreeHand CLI (`uv tool install freehand-ai`) and sign in once from a terminal with `freehand login`. ACP has no login flow, so an unauthenticated prompt fails with an instruction to log in.
- The daemon must be able to find `freehand` on its PATH. If it cannot, set an absolute path in the daemon config: `agents.providers.freehand.command`.

## Choosing a model

FreeHand exposes no model or mode selectors over ACP. The Paseo picker shows one entry: the model configured in `~/.freehand/config.json` (for example `gpt-6.3-astra`), read when the catalog is discovered. Change it in that file; the picker refreshes with the catalog, or reload the plugin. FreeHand ignores Paseo's model selection and always uses its own config, so the entry only reflects it. If the file has no model, the picker stays empty. To pin a model for Paseo only, set `agents.providers.freehand.command` to `["freehand", "--model", "gpt-6.3-astra", "acp"]`, with flags before `acp` and no keys in arguments.

## Security

FreeHand is alpha software with no sandbox. Its bash commands run directly with your user's permissions on the daemon machine. In this version FreeHand sends tool calls without ACP permission requests, so Paseo does not prompt for or approve them: an agent using this provider behaves like running `freehand` directly. For untrusted code, run FreeHand in a container or VM (see FreeHand's docs/security.md).
