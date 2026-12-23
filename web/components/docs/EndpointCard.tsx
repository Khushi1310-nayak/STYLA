import Link from "next/link";

import { CodeBlock } from "@/components/docs/CodeBlock";
import { MethodBadge } from "@/components/docs/MethodBadge";
import type { EndpointDoc } from "@/lib/endpoints";

const AUTH_LABEL = {
  public: "public",
  key: "API key",
  master: "master key",
} as const;

export function EndpointCard({ endpoint }: { endpoint: EndpointDoc }) {
  return (
    <article className="endpoint" id={endpoint.id}>
      <header className="endpoint__head">
        <MethodBadge method={endpoint.method} />
        <code className="endpoint__path">{endpoint.path}</code>
        <span className="endpoint__auth">{AUTH_LABEL[endpoint.auth]}</span>
      </header>

      <p className="endpoint__summary">{endpoint.summary}</p>
      {endpoint.notes && <p className="endpoint__notes">{endpoint.notes}</p>}

      {endpoint.pathParams && endpoint.pathParams.length > 0 && (
        <>
          <h4 className="endpoint__subhead">Path parameters</h4>
          <table className="endpoint__table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {endpoint.pathParams.map((param) => (
                <tr key={param.name}>
                  <td>
                    <code>{param.name}</code>
                  </td>
                  <td>{param.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}

      {endpoint.sampleBody && (
        <>
          <h4 className="endpoint__subhead">Request body</h4>
          <CodeBlock code={endpoint.sampleBody} language="json" />
        </>
      )}

      {endpoint.responseExample && (
        <>
          <h4 className="endpoint__subhead">Example response</h4>
          <CodeBlock code={endpoint.responseExample} language="json" />
        </>
      )}

      {endpoint.responses && endpoint.responses.length > 0 && (
        <>
          <h4 className="endpoint__subhead">Status codes</h4>
          <ul className="endpoint__statuses">
            {endpoint.responses.map((response) => (
              <li key={response.code + response.note}>
                <code>{response.code}</code>
                <span>{response.note}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      {endpoint.playground && (
        <Link href="/docs/playground" className="endpoint__try">
          Try it in the playground →
        </Link>
      )}
    </article>
  );
}
