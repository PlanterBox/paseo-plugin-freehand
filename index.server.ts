import type { PluginServerContext } from "@getpaseo/plugin/server";
import { runAcpProvider } from "@getpaseo/plugin/server/acp";

export default function contribute(server: PluginServerContext) {
  server.registerProvider(
    runAcpProvider({
      id: "freehand",
      label: "FreeHand",
      description: "Microsoft FreeHand agent harness over ACP (alpha, unsandboxed)",
      icon: "icon.svg",
      command: ["freehand", "acp"],
    }),
  );
  return () => {};
}
