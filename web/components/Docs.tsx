"use client";

import { motion } from "framer-motion";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { ENDPOINTS, GROUPS, type EndpointDoc, type HttpMethod } from "@/lib/endpoints";

type ApiKey = {
  id: string;
  name: string;
  prefix: string;
  created_at: string;
  last_used_at: string | null;
  revoked_at: string | null;
};

type PlaygroundResponse = { status: number; body: unknown };

const KEY_STORAGE = "styla_playground_key";
const METHODS: HttpMethod[] = ["GET", "POST", "PUT", "DELETE"];

export function Docs() {
  const playgroundRef = useRef<HTMLElement>(null);

  const [keys, setKeys] = useState<ApiKey[]>([]);
  const [keysError, setKeysError] = useState<string | null>(null);
  const [freshKey, setFreshKey] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);
  const [copyError, setCopyError] = useState<string | null>(null);
  const [playgroundKey, setPlaygroundKey] = useState("");
  const [method, setMethod] = useState<HttpMethod>("GET");
  const [path, setPath] = useState("/users/demo/wardrobe");
  const [body, setBody] = useState("");
  const [running, setRunning] = useState(false);
  const [response, setResponse] = useState<PlaygroundResponse | null>(null);
  const [requestError, setRequestError] = useState<string | null>(null);

  const loadKeys = useCallback(async () => {
    try {
      const res = await fetch("/api/keys");
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Could not load keys");
      setKeys(data as ApiKey[]);
      setKeysError(null);
    } catch (error) {
      setKeysError(error instanceof Error ? error.message : "Could not load keys");
    }
  }, []);

  useEffect(() => {
    void loadKeys();
    const saved = window.localStorage.getItem(KEY_STORAGE);
    if (saved) setPlaygroundKey(saved);
  }, [loadKeys]);

  const generateKey = useCallback(async () => {
    setKeysError(null);
    try {
      const res = await fetch("/api/keys", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: "docs playground" }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Could not create a key");
      setFreshKey(data.key as string);
      setCopied(false);
      setCopyError(null);
      setPlaygroundKey(data.key as string);
      window.localStorage.setItem(KEY_STORAGE, data.key as string);
      await loadKeys();
    } catch (error) {
      setKeysError(error instanceof Error ? error.message : "Could not create a key");
    }
  }, [loadKeys]);

  const revokeKey = useCallback(
    async (id: string) => {
      await fetch(`/api/keys/${id}`, { method: "DELETE" });
      await loadKeys();
    },
    [loadKeys],
  );

  const copyKey = useCallback(async (value: string) => {
    let copiedOk = false;
    try {
      await navigator.clipboard.writeText(value);
      copiedOk = true;
    } catch {
      // Clipboard API can be blocked (permissions, focus, insecure context) -
      // fall back to the legacy selection method.
      try {
        const textarea = document.createElement("textarea");
        textarea.value = value;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        copiedOk = document.execCommand("copy");
        textarea.remove();
      } catch {
        copiedOk = false;
      }
    }
    if (copiedOk) {
      // Like real apps: the secret is shown once, then hidden.
      setFreshKey(null);
      setCopied(true);
      setCopyError(null);
    } else {
      setCopyError(
        "The browser blocked clipboard access - select the key above and copy it manually.",
      );
    }
  }, []);

  const run = useCallback(async () => {
    if (!playgroundKey) {
      setRequestError("Generate an API key first - it authenticates the playground.");
      return;
    }
    let parsedBody: unknown;
    if (body.trim() && method !== "GET" && method !== "DELETE") {
      try {
        parsedBody = JSON.parse(body);
      } catch {
        setRequestError("The request body is not valid JSON.");
        return;
      }
    }
    setRunning(true);
    setRequestError(null);
    setResponse(null);
    try {
      const res = await fetch("/api/playground", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Playground-Key": playgroundKey,
        },
        body: JSON.stringify({ method, path, body: parsedBody }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error ?? "Request failed");
      setResponse({ status: data.status, body: data.body });
    } catch (error) {
      setRequestError(error instanceof Error ? error.message : "Request failed");
    } finally {
      setRunning(false);
    }
  }, [body, method, path, playgroundKey]);

  const tryEndpoint = useCallback((endpoint: EndpointDoc) => {
    setMethod(endpoint.method);
    setPath(endpoint.samplePath);
    setBody(endpoint.sampleBody ?? "");
    setResponse(null);
    setRequestError(null);
    playgroundRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }, []);

  const grouped = useMemo(
    () =>
      GROUPS.map((group) => ({
        group,
        endpoints: ENDPOINTS.filter((endpoint) => endpoint.group === group),
      })),
    [],
  );

  return (
    <div className="docs">
      <header className="docs__head">
        <p className="label">Developer docs</p>
        <h1 className="display docs__title">
          The API, in full<span>.</span>
        </h1>
        <p className="docs__sub">
          Every endpoint, a live playground, and keys you generate yourself. Requests you
          run here hit the real STYLA API.
        </p>
        <div className="docs__authline">
          <span className="label">Authentication</span>
          <code>X-API-Key: sty_...</code>
          <span className="docs__authhint">
            Master key = everything. Generated keys = everything except key management.
          </span>
        </div>
      </header>

      <section className="playground" ref={playgroundRef} aria-label="Playground">
        <div className="playground__col">
          <div className="playground__head">
            <span className="label">Your keys</span>
            <button type="button" className="btn btn--small" onClick={generateKey}>
              Generate key
            </button>
          </div>

          {freshKey && (
            <div className="playground__fresh">
              <span className="label">New key - shown once</span>
              <code className="playground__secret">{freshKey}</code>
              <button type="button" className="linklike" onClick={() => copyKey(freshKey)}>
                Copy
              </button>
            </div>
          )}

          {copied && (
            <p className="playground__copied">
              Key copied and hidden. The playground keeps using it - store it somewhere safe.
            </p>
          )}

          {copyError && <p className="playground__error">{copyError}</p>}

          {keysError && <p className="playground__error">{keysError}</p>}

          <ul className="playground__keylist">
            {keys.length === 0 && !keysError && (
              <li className="playground__empty">
                No keys yet. Generate one to use the playground.
              </li>
            )}
            {keys.map((key) => (
              <li key={key.id} className={key.revoked_at ? "is-revoked" : undefined}>
                <code>{key.prefix}…</code>
                <span className="playground__keyname">{key.name}</span>
                {key.revoked_at ? (
                  <span className="playground__revoked">revoked</span>
                ) : (
                  <button type="button" onClick={() => revokeKey(key.id)}>
                    Revoke
                  </button>
                )}
              </li>
            ))}
          </ul>

          <p className="playground__hint">
            Keys are hashed on the server - the full value is never stored, so keep the
            one you copied.
          </p>
        </div>

        <div className="playground__col">
          <div className="playground__head">
            <span className="label">Request</span>
            <span className={`method method--${method.toLowerCase()}`}>{method}</span>
          </div>

          <div className="playground__requestline">
            <select
              className="playground__method"
              value={method}
              aria-label="HTTP method"
              onChange={(event) => setMethod(event.target.value as HttpMethod)}
            >
              {METHODS.map((m) => (
                <option key={m} value={m}>
                  {m}
                </option>
              ))}
            </select>
            <input
              type="text"
              className="playground__path"
              value={path}
              aria-label="Request path"
              spellCheck={false}
              onChange={(event) => setPath(event.target.value)}
            />
          </div>

          {method !== "GET" && method !== "DELETE" && (
            <label className="playground__bodylabel">
              <span className="label">JSON body</span>
              <textarea
                className="playground__body"
                rows={7}
                value={body}
                spellCheck={false}
                onChange={(event) => setBody(event.target.value)}
              />
            </label>
          )}

          <button
            type="button"
            className="btn playground__run"
            onClick={run}
            disabled={running}
          >
            {running ? "Running…" : "Run request ✦"}
          </button>

          {requestError && <p className="playground__error">{requestError}</p>}

          {response && (
            <div className="playground__response">
              <p
                className={`label playground__status${
                  response.status >= 400 ? " is-error" : ""
                }`}
              >
                Response · {response.status}
              </p>
              <pre className="code">{JSON.stringify(response.body, null, 2)}</pre>
            </div>
          )}
        </div>
      </section>

      <section className="docs__reference">
        {grouped.map(({ group, endpoints }) => (
          <div key={group} className="docs__group">
            <h2 className="display docs__group-title">{group}</h2>
            <div className="endpoints">
              {endpoints.map((endpoint) => (
                <motion.article
                  key={endpoint.id}
                  className="endpoint"
                  initial={{ opacity: 0, y: 20 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true, margin: "-60px" }}
                  transition={{ duration: 0.5 }}
                >
                  <header className="endpoint__head">
                    <span className={`method method--${endpoint.method.toLowerCase()}`}>
                      {endpoint.method}
                    </span>
                    <code className="endpoint__path">{endpoint.path}</code>
                    <span className="endpoint__auth">
                      {endpoint.auth === "public"
                        ? "public"
                        : endpoint.auth === "master"
                          ? "master key"
                          : "API key"}
                    </span>
                  </header>
                  <p className="endpoint__summary">{endpoint.summary}</p>
                  {endpoint.notes && <p className="endpoint__notes">{endpoint.notes}</p>}
                  {endpoint.sampleBody && <pre className="code">{endpoint.sampleBody}</pre>}
                  <button
                    type="button"
                    className="endpoint__try"
                    onClick={() => tryEndpoint(endpoint)}
                    disabled={!endpoint.playground}
                  >
                    {endpoint.playground
                      ? "Try it in the playground →"
                      : "Not available in the playground"}
                  </button>
                </motion.article>
              ))}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
