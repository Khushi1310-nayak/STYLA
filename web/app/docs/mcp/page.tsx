import type { Metadata } from "next";

import { CodeBlock } from "@/components/docs/CodeBlock";

export const metadata: Metadata = {
  title: "MCP server - STYLA",
  description: "Use STYLA as tools inside Hermes Agent, Claude Desktop or any MCP host.",
};

const RUN = `python -m styla.mcp_server`;

const HOST_CONFIG = `{
  "mcpServers": {
    "styla": {
      "command": "python",
      "args": ["-m", "styla.mcp_server"],
      "cwd": "C:/Users/DELL/Desktop/styla"
    }
  }
}`;

const EXAMPLE = `# what you type in the host agent
Style me for a date night at 18°C using my wardrobe.

# what the agent does behind the scenes
-> list_wardrobe({ "user_id": "studio" })
<- 5 items (White T-shirt, Blue Jeans, Black Blazer, White Sneakers, Black Watch)
-> style_outfit({ "user_id": "studio", "event_type": "date", "temp_c": 18 })
<- { "outfit_id": 12, "final_recommendations": [...2 looks...], "evaluation": { "winner": "...", "confidence": 0.85 } }`;

const TOOLS = [
  ["list_wardrobe", "See what the user owns before styling."],
  ["add_wardrobe_item", "Save an item with category, color, seasons and formality."],
  ["remove_wardrobe_item", "Delete an item by id."],
  ["scan_wardrobe_photo", "Tag a clothing photo with a vision model; returns a draft to confirm."],
  ["update_profile", "Store preferred colors, dislikes and body shape."],
  ["style_outfit", "Run the full agent team; returns ranked looks and saves them to history."],
  ["outfit_history", "Past looks, newest first - useful for avoiding repeats."],
  ["rate_outfit", "👍/👎 a saved look; later runs read this."],
];

export default function McpPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Integrations</p>
        <h1 className="display docpage__title">
          MCP server<span>.</span>
        </h1>
        <p className="docpage__lead">
          MCP - the Model Context Protocol - is an open standard that lets an AI agent call
          tools from another program. STYLA ships an MCP server, so agents like Hermes
          Agent, Claude Desktop or OpenCode can use your stylist as native tools.
        </p>
      </header>

      <div className="prose">
        <h2>Run it</h2>
        <p>
          From the repository root, with the same <code>.env</code> as the API:
        </p>
        <CodeBlock code={RUN} language="bash" />
        <p>
          It speaks MCP over stdio - the host starts it, talks to it, and shuts it down. No
          API key or port is involved.
        </p>

        <h2>Connect a host</h2>
        <p>
          Add it as a stdio server in the host&apos;s MCP settings. For example, in a JSON
          config:
        </p>
        <CodeBlock code={HOST_CONFIG} language="json" />
        <p>
          <strong>Hermes Agent:</strong> register a stdio MCP server with command{" "}
          <code>python</code>, args <code>[&quot;-m&quot;, &quot;styla.mcp_server&quot;]</code>{" "}
          and working directory <code>C:\Users\DELL\Desktop\styla</code>.{" "}
          <strong>Claude Desktop:</strong> the same block goes in its{" "}
          <code>claude_desktop_config.json</code>.
        </p>

        <h2>Tools</h2>
        <table>
          <thead>
            <tr>
              <th>Tool</th>
              <th>What it does</th>
            </tr>
          </thead>
          <tbody>
            {TOOLS.map(([name, description]) => (
              <tr key={name}>
                <td>
                  <code>{name}</code>
                </td>
                <td>{description}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <h2>A session, end to end</h2>
        <CodeBlock code={EXAMPLE} language="text" />

        <h2>Notes</h2>
        <ul>
          <li>
            The MCP server uses the same storage and LLM settings as the API (
            <code>.env</code>): SQLite by default, Supabase when configured.
          </li>
          <li>
            Key management (<code>/keys</code>) is deliberately not exposed over MCP - keys
            stay in the API&apos;s control plane.
          </li>
          <li>
            Because it runs on your machine, there is nothing to authenticate: the host
            launches the process itself.
          </li>
        </ul>
      </div>
    </article>
  );
}
