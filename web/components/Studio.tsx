"use client";

import { AnimatePresence, motion } from "framer-motion";
import { useCallback, useEffect, useState } from "react";

import { AuthPanel } from "@/components/AuthPanel";
import { HistoryPanel } from "@/components/HistoryPanel";
import { OutfitCard } from "@/components/OutfitCard";
import { StyleProfilePanel } from "@/components/StyleProfilePanel";
import { StylingLoader } from "@/components/StylingLoader";
import { WardrobePanel } from "@/components/WardrobePanel";
import type {
  HistoryEntry,
  StylizeResponse,
  UserProfile,
  WardrobeItem,
  WardrobeScanDraft,
} from "@/lib/types";

const DEMO_USER_ID = "studio";

const OCCASIONS = [
  { id: "casual", label: "Everyday" },
  { id: "business", label: "Office" },
  { id: "date", label: "Date night" },
  { id: "party", label: "Party" },
  { id: "formal", label: "Wedding" },
] as const;

const SEED_ITEMS = [
  { label: "White T-shirt", category: "top", color: "white", season_tags: ["summer"], formality: 1 },
  { label: "Blue Jeans", category: "bottom", color: "blue", season_tags: ["all"], formality: 1 },
  { label: "Black Blazer", category: "outer", color: "black", season_tags: ["fall", "winter"], formality: 4 },
  { label: "White Sneakers", category: "shoes", color: "white", season_tags: ["all"], formality: 1 },
  { label: "Black Watch", category: "accessory", color: "black", season_tags: ["all"], formality: 2 },
  { label: "Red Dress", category: "onepiece", color: "red", season_tags: ["summer"], formality: 5 },
];

const EASE = [0.16, 1, 0.3, 1] as const;

const FADE = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0 },
  exit: { opacity: 0, y: -12 },
  transition: { duration: 0.5, ease: EASE },
};

export function Studio() {
  const [occasion, setOccasion] = useState<string>("casual");
  const [temperature, setTemperature] = useState(24);
  const [city, setCity] = useState("");
  const [wardrobe, setWardrobe] = useState<WardrobeItem[]>([]);
  const [wardrobeLoading, setWardrobeLoading] = useState(true);
  const [seeding, setSeeding] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<StylizeResponse | null>(null);
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [ratedRating, setRatedRating] = useState<1 | -1 | null>(null);
  const [userId, setUserId] = useState(DEMO_USER_ID);
  const [accessToken, setAccessToken] = useState<string | null>(null);

  // When signed in, requests carry the user's Supabase token (verified by the
  // API via JWKS) instead of the shared demo credentials.
  const authFetch = useCallback(
    (input: string, init: RequestInit = {}) => {
      const headers = new Headers(init.headers);
      if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);
      return fetch(input, { ...init, headers });
    },
    [accessToken],
  );

  const handleAuthChange = useCallback(
    (token: string | null, id: string | null) => {
      setAccessToken(token);
      setUserId(id ?? DEMO_USER_ID);
      setResult(null);
      setRatedRating(null);
    },
    [],
  );

  const loadWardrobe = useCallback(async () => {
    setWardrobeLoading(true);
    try {
      const response = await authFetch(`/api/wardrobe?user_id=${userId}`);
      if (response.ok) setWardrobe((await response.json()) as WardrobeItem[]);
    } catch {
      // The wardrobe panel shows its empty state; stylize surfaces the real error.
    } finally {
      setWardrobeLoading(false);
    }
  }, [userId, authFetch]);

  const loadProfile = useCallback(async () => {
    try {
      const response = await authFetch(`/api/profile?user_id=${userId}`);
      if (response.ok) setProfile((await response.json()) as UserProfile);
    } catch {
      // Profile is optional context; styling still works without it.
    }
  }, [userId, authFetch]);

  const loadHistory = useCallback(async () => {
    setHistoryLoading(true);
    try {
      const response = await authFetch(`/api/history?user_id=${userId}&limit=10`);
      if (response.ok) setHistory((await response.json()) as HistoryEntry[]);
    } catch {
      // History is supplementary; the studio still works.
    } finally {
      setHistoryLoading(false);
    }
  }, [userId, authFetch]);

  useEffect(() => {
    void loadWardrobe();
    void loadProfile();
    void loadHistory();
  }, [loadWardrobe, loadProfile, loadHistory]);

  const saveProfile = useCallback(
    async (update: {
      preferred_colors: string[];
      disliked_items: string[];
      body_shape: string | null;
    }) => {
      const response = await authFetch("/api/profile", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: userId, ...update }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error ?? "Could not save your profile.");
      setProfile(data as UserProfile);
    },
    [userId, authFetch],
  );

  const scanWardrobeFile = useCallback(async (file: File): Promise<WardrobeScanDraft> => {
    const form = new FormData();
    form.append("user_id", userId);
    form.append("file", file);
    const response = await authFetch("/api/wardrobe/scan", { method: "POST", body: form });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error ?? "The atelier could not read that photo.");
    }
    return data as WardrobeScanDraft;
  }, [userId, authFetch]);

  const saveScannedItem = useCallback(
    async (item: Omit<WardrobeItem, "id">) => {
      const response = await authFetch("/api/wardrobe", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: userId, item }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error ?? "Could not save that piece.");
      await loadWardrobe();
    },
    [loadWardrobe, userId, authFetch],
  );

  const rateOutfit = useCallback(
    async (rating: 1 | -1) => {
      if (!result || ratedRating) return;
      const response = await authFetch("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: userId,
          outfit_id: result.outfit_id,
          rating,
          comment: "",
        }),
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.error ?? "Could not save your feedback.");
      }
      setRatedRating(rating);
      void loadHistory();
    },
    [result, ratedRating, loadHistory, userId, authFetch],
  );

  const seedWardrobe = useCallback(async () => {
    setSeeding(true);
    try {
      for (const item of SEED_ITEMS) {
        await authFetch("/api/wardrobe", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ user_id: userId, item }),
        });
      }
      await loadWardrobe();
    } finally {
      setSeeding(false);
    }
  }, [loadWardrobe, userId, authFetch]);

  const removeItem = useCallback(
    async (id: string) => {
      await authFetch(`/api/wardrobe?user_id=${userId}&item_id=${id}`, { method: "DELETE" });
      await loadWardrobe();
    },
    [loadWardrobe, userId, authFetch],
  );

  const style = useCallback(async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    setRatedRating(null);
    try {
      const [response] = await Promise.all([
        authFetch("/api/stylize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user_id: userId,
            event_type: occasion,
            temp_c: temperature,
            location: city.trim() || undefined,
          }),
        }),
        // keep the loader on screen long enough to read
        new Promise((resolve) => setTimeout(resolve, 1600)),
      ]);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error ?? "The atelier could not finish that look.");
      setResult(data as StylizeResponse);
      void loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, [occasion, temperature, city, loadHistory, userId, authFetch]);

  return (
    <div className="studio">
      <header className="studio__head">
        <p className="label">Studio</p>
        <h1 className="display studio__title">
          The dressing room<span>.</span>
        </h1>
        <p className="studio__sub">A wardrobe, an occasion, and a mirror with memory.</p>
      </header>

      <div className="studio__grid">
        <aside className="studio__panel">
          <AuthPanel onAuthChange={handleAuthChange} />

          <div className="field">
            <div className="field__label">
              <span className="label">Occasion</span>
            </div>
            <div className="chips" role="group" aria-label="Occasion">
              {OCCASIONS.map((item) => (
                <button
                  key={item.id}
                  type="button"
                  className={`chip${occasion === item.id ? " chip--active" : ""}`}
                  aria-pressed={occasion === item.id}
                  onClick={() => setOccasion(item.id)}
                >
                  {item.label}
                </button>
              ))}
            </div>
          </div>

          <div className="field">
            <div className="field__label">
              <span className="label">Temperature</span>
              <span className="field__value">{temperature}°C</span>
            </div>
            <input
              className="range"
              type="range"
              min={0}
              max={40}
              value={temperature}
              aria-label="Temperature in Celsius"
              onChange={(event) => setTemperature(Number(event.target.value))}
            />
          </div>

          <div className="field">
            <div className="field__label">
              <span className="label">City · optional</span>
            </div>
            <input
              type="text"
              value={city}
              placeholder="e.g. Bhubaneswar - uses live weather"
              onChange={(event) => setCity(event.target.value)}
            />
          </div>

          <StyleProfilePanel profile={profile} onSave={saveProfile} />

          <WardrobePanel
            items={wardrobe}
            loading={wardrobeLoading}
            seeding={seeding}
            onSeed={seedWardrobe}
            onRemove={removeItem}
            onScan={scanWardrobeFile}
            onSaveScanned={saveScannedItem}
          />

          <button
            type="button"
            className="btn studio__submit"
            onClick={style}
            disabled={loading}
          >
            {loading ? "Styling…" : "Style me ✦"}
          </button>
        </aside>

        <section className="studio__results" aria-live="polite" aria-busy={loading}>
          <AnimatePresence mode="wait" initial={false}>
            {loading ? (
              <motion.div key="loader" {...FADE}>
                <StylingLoader />
              </motion.div>
            ) : error ? (
              <motion.div key="error" {...FADE}>
                <div className="notice">
                  <p>{error}</p>
                  <button type="button" onClick={style}>
                    Try again
                  </button>
                </div>
              </motion.div>
            ) : result ? (
              <motion.div key="result" {...FADE}>
                <div className="result-meta">
                  <span className="label">
                    {result.weather.temp_c}°C · {result.weather.season_tags.join(" / ")}
                  </span>
                  <span className="label">
                    {result.evaluation.source === "llm" ? "Judge · LLM" : "Judge · heuristic"}
                  </span>
                </div>
                <div className="result-trends">
                  {result.trends.trends.map((trend) => (
                    <span key={trend} className="tag">
                      {trend}
                    </span>
                  ))}
                </div>
                <div className="looks">
                  {result.final_recommendations.map((candidate, index) => (
                    <OutfitCard
                      key={candidate.desc}
                      candidate={candidate}
                      index={index}
                      evaluation={result.evaluation}
                      wardrobe={wardrobe}
                      onRate={rateOutfit}
                      ratedRating={ratedRating}
                    />
                  ))}
                </div>
              </motion.div>
            ) : (
              <motion.div key="empty" className="empty" {...FADE}>
                <span className="empty__mark">✦</span>
                <p className="display empty__title">Nothing styled yet.</p>
                <p>
                  Pick an occasion, set the temperature, and ask the atelier for
                  a look. If the closet is empty, seed the demo wardrobe first.
                </p>
              </motion.div>
            )}
          </AnimatePresence>
        </section>
      </div>

      <HistoryPanel
        entries={history}
        wardrobe={wardrobe}
        loading={historyLoading}
        onRefresh={loadHistory}
      />
    </div>
  );
}
