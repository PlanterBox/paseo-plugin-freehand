import type { PluginServerContext } from "@getpaseo/plugin/server";
import { runAcpProvider } from "@getpaseo/plugin/server/acp";
import { addConfiguredModel, readConfiguredModel } from "./server/models";

export default function contribute(server: PluginServerContext) {
  const provider = runAcpProvider({
    id: "freehand",
    label: "FreeHand",
    description: "Microsoft FreeHand agent harness over ACP (alpha, unsandboxed)",
    icon: "icon.svg",
    command: ["freehand", "acp"],
    transformers: [{ discover: (catalog) => addConfiguredModel(catalog) }],
  });
  const baseKey = provider.getCatalogCacheKey?.bind(provider);
  server.registerProvider({
    ...provider,
    // Refresh the cached catalog when ~/.freehand/config.json changes its model.
    async getCatalogCacheKey(options) {
      const base = baseKey ? await baseKey(options) : undefined;
      return `${base ?? ""}|freehand-model:${(await readConfiguredModel()) ?? ""}`;
    },
  });
  return () => {};
}
