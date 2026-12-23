import type { Metadata } from "next";

import { Playground } from "@/components/docs/Playground";

export const metadata: Metadata = {
  title: "Playground - STYLA",
  description: "Generate an API key and send real requests to the STYLA API.",
};

export default function PlaygroundPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Try it</p>
        <h1 className="display docpage__title">
          Playground<span>.</span>
        </h1>
        <p className="docpage__lead">
          Generate a key, pick a request and run it. These calls go to the real API - the
          same service your code will use - and everything you send is saved like any
          other request.
        </p>
      </header>

      <Playground />

      <div className="prose">
        <h2>Good first requests</h2>
        <ul>
          <li>
            <code>GET /health</code> - confirm the API and its providers are alive.
          </li>
          <li>
            <code>POST /users/demo/wardrobe</code> - add an item, then{" "}
            <code>GET /users/demo/wardrobe</code> to see it.
          </li>
          <li>
            <code>POST /stylize</code> with{" "}
            <code>{`{"user_id": "demo", "event_type": "date", "temp_c": 18}`}</code> - the
            full agent team, once the wardrobe has at least one item.
          </li>
        </ul>
        <p>
          The playground only allows the whitelisted endpoints from the{" "}
          <a href="/docs/api">API reference</a>. Multipart uploads (photo scanning) and key
          management are not proxied here - use the API&apos;s own Swagger UI for those.
        </p>
      </div>
    </article>
  );
}
