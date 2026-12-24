"use client";

import { useCallback, useEffect, useState } from "react";

import type { HttpMethod } from "@/lib/endpoints";

type ApiKey = {
  id: string;
  name: string;
  prefix: string;
  created_at: string;
  last_used_at: string | null;
};

type PlaygroundResponse = { status: number; body: unknown };

const KEY_STORAGE = "styla_playground_key";
const METHODS: HttpMethod[] = ["GET", "POST", "PUT", "DELETE"];

export function Playground() {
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
        // Bound to the demo user: this key can only touch that user's data.
        body: JSON.stringify({ name: "docs playground", user_id: "demo" }),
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

  return (
    <section className="playground" aria-label="Playground">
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
            <li key={key.id}>
              <code>{key.prefix}…</code>
              <span className="playground__keyname">{key.name}</span>
              <button type="button" onClick={() => revokeKey(key.id)}>
                Revoke
              </button>
            </li>
          ))}
        </ul>

        <p className="playground__hint">
          Keys are hashed on the server - the full value is never stored, so keep the one
          you copied.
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
  );
}
