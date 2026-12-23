"use client";

import { AnimatePresence, motion } from "framer-motion";
import { useCallback, useEffect, useState } from "react";

import { OutfitCard } from "@/components/OutfitCard";
import { StylingLoader } from "@/components/StylingLoader";
import { WardrobePanel } from "@/components/WardrobePanel";
import type { StylizeResponse, WardrobeItem } from "@/lib/types";

const USER_ID = "studio";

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

  const loadWardrobe = useCallback(async () => {
    setWardrobeLoading(true);
    try {
      const response = await fetch(`/api/wardrobe?user_id=${USER_ID}`);
      if (response.ok) setWardrobe((await response.json()) as WardrobeItem[]);
    } catch {
      // The wardrobe panel shows its empty state; stylize surfaces the real error.
    } finally {
      setWardrobeLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadWardrobe();
  }, [loadWardrobe]);

  const seedWardrobe = useCallback(async () => {
    setSeeding(true);
    try {
      for (const item of SEED_ITEMS) {
        await fetch("/api/wardrobe", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ user_id: USER_ID, item }),
        });
      }
      await loadWardrobe();
    } finally {
      setSeeding(false);
    }
  }, [loadWardrobe]);

  const removeItem = useCallback(
    async (id: string) => {
      await fetch(`/api/wardrobe?user_id=${USER_ID}&item_id=${id}`, { method: "DELETE" });
      await loadWardrobe();
    },
    [loadWardrobe],
  );

  const style = useCallback(async () => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const [response] = await Promise.all([
        fetch("/api/stylize", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            user_id: USER_ID,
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
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }, [occasion, temperature, city]);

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

          <WardrobePanel
            items={wardrobe}
            loading={wardrobeLoading}
            seeding={seeding}
            onSeed={seedWardrobe}
            onRemove={removeItem}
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
    </div>
  );
}
