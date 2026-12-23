import type { Metadata } from "next";

import { EndpointCard } from "@/components/docs/EndpointCard";
import { ENDPOINTS, GROUPS } from "@/lib/endpoints";

export const metadata: Metadata = {
  title: "API reference - STYLA",
  description: "Every STYLA API endpoint: wardrobe, profile, styling, history, feedback and keys.",
};

export default function ApiReferencePage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Reference</p>
        <h1 className="display docpage__title">
          API reference<span>.</span>
        </h1>
        <p className="docpage__lead">
          Thirteen endpoints, grouped by what they touch. All of them take and return JSON,
          and all but <code>/health</code> need an <code>X-API-Key</code> header.
        </p>
      </header>

      {GROUPS.map((group) => (
        <section key={group} className="docpage__section">
          <h2 className="display docpage__sectiontitle">{group}</h2>
          <div className="endpoints">
            {ENDPOINTS.filter((endpoint) => endpoint.group === group).map((endpoint) => (
              <EndpointCard key={endpoint.id} endpoint={endpoint} />
            ))}
          </div>
        </section>
      ))}
    </article>
  );
}
