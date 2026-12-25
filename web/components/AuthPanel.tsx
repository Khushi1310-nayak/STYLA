"use client";

import { useEffect, useState } from "react";

import { supabase } from "@/lib/supabase";

type Props = {
  onAuthChange: (accessToken: string | null, userId: string | null) => void;
};

export function AuthPanel({ onAuthChange }: Props) {
  const [mode, setMode] = useState<"signin" | "signup">("signin");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [userEmail, setUserEmail] = useState<string | null>(null);

  useEffect(() => {
    if (!supabase) return;
    let mounted = true;
    supabase.auth.getSession().then(({ data }) => {
      if (!mounted) return;
      const session = data.session;
      setUserEmail(session?.user.email ?? null);
      onAuthChange(session?.access_token ?? null, session?.user.id ?? null);
    });
    const { data } = supabase.auth.onAuthStateChange((_event, session) => {
      setUserEmail(session?.user.email ?? null);
      onAuthChange(session?.access_token ?? null, session?.user.id ?? null);
    });
    return () => {
      mounted = false;
      data.subscription.unsubscribe();
    };
  }, [onAuthChange]);

  if (!supabase) {
    return (
      <section className="auth-panel" aria-label="Account">
        <span className="label">Demo closet</span>
        <p className="auth-panel__note">
          Login is not configured here, so the studio uses the shared demo wardrobe.
        </p>
      </section>
    );
  }

  const submit = async () => {
    if (!supabase) return;
    setBusy(true);
    setError(null);
    setNotice(null);
    try {
      if (mode === "signup") {
        const { data, error: signupError } = await supabase.auth.signUp({ email, password });
        if (signupError) throw signupError;
        if (!data.session) {
          setNotice("Account created - check your email to confirm, then sign in.");
        }
      } else {
        const { error: signinError } = await supabase.auth.signInWithPassword({ email, password });
        if (signinError) throw signinError;
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not sign in.");
    } finally {
      setBusy(false);
    }
  };

  const signOut = async () => {
    await supabase?.auth.signOut();
    setUserEmail(null);
  };

  if (userEmail) {
    return (
      <section className="auth-panel" aria-label="Account">
        <div className="auth-panel__signedin">
          <span className="label">Your closet</span>
          <span className="auth-panel__email">{userEmail}</span>
          <button type="button" className="wardrobe__seed" onClick={signOut}>
            Sign out
          </button>
        </div>
      </section>
    );
  }

  return (
    <section className="auth-panel" aria-label="Sign in">
      <div className="auth-panel__tabs" role="tablist" aria-label="Account mode">
        <button
          type="button"
          role="tab"
          aria-selected={mode === "signin"}
          className={mode === "signin" ? "is-active" : ""}
          onClick={() => setMode("signin")}
        >
          Sign in
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={mode === "signup"}
          className={mode === "signup" ? "is-active" : ""}
          onClick={() => setMode("signup")}
        >
          Create account
        </button>
      </div>

      <label className="auth-panel__field">
        <span className="label">Email</span>
        <input
          type="email"
          autoComplete="email"
          value={email}
          onChange={(event) => setEmail(event.target.value)}
        />
      </label>
      <label className="auth-panel__field">
        <span className="label">Password</span>
        <input
          type="password"
          autoComplete={mode === "signup" ? "new-password" : "current-password"}
          value={password}
          onChange={(event) => setPassword(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter") void submit();
          }}
        />
      </label>

      <button
        type="button"
        className="btn btn--small auth-panel__submit"
        onClick={submit}
        disabled={busy || !email || !password}
      >
        {busy ? "Working…" : mode === "signup" ? "Create account" : "Sign in"}
      </button>
      <p className="auth-panel__note">
        Your wardrobe, profile and history stay private to your account. Without signing
        in you are browsing the shared demo closet.
      </p>
      {notice && <p className="auth-panel__notice">{notice}</p>}
      {error && <p className="playground__error">{error}</p>}
    </section>
  );
}
