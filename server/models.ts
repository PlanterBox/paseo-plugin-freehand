import { readFile } from "node:fs/promises";
import { homedir } from "node:os";
import { join } from "node:path";
import type { ProviderCatalog } from "@getpaseo/plugin/server/provider";

/** Path of FreeHand's own config; honours FREEHAND_HOME if the daemon sets it. */
function configPath(): string {
  return join(process.env.FREEHAND_HOME ?? join(homedir(), ".freehand"), "config.json");
}

/** The model FreeHand will use, or undefined when the config is missing, unreadable, or has none. */
export async function readConfiguredModel(): Promise<string | undefined> {
  try {
    const parsed: unknown = JSON.parse(await readFile(configPath(), "utf8"));
    const model = (parsed as { model?: unknown } | null)?.model;
    return typeof model === "string" && model.trim() ? model.trim() : undefined;
  } catch {
    return undefined;
  }
}

/** FreeHand's ACP lists no models, so reflect the one from its config. Everything else is untouched. */
export async function addConfiguredModel(catalog: ProviderCatalog): Promise<ProviderCatalog> {
  const model = await readConfiguredModel();
  if (!model) return catalog;
  const others = catalog.models.filter((m) => m.id !== model);
  return {
    ...catalog,
    models: [{ id: model, label: model, isDefault: true }, ...others],
    defaultModel: model,
  };
}
