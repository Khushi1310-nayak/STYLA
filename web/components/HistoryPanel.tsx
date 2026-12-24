"use client";

import type { HistoryEntry, WardrobeItem } from "@/lib/types";

type Props = {
  entries: HistoryEntry[];
  wardrobe: WardrobeItem[];
  loading: boolean;
  onRefresh: () => void;
};

function formatDate(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}

export function HistoryPanel({ entries, wardrobe, loading, onRefresh }: Props) {
  const itemById = new Map(wardrobe.map((item) => [item.id, item]));

  return (
    <section className="history" aria-label="Outfit history">
      <header className="history__head">
        <div>
          <p className="label">Memory</p>
          <h2 className="display history__title">Recent looks<span>.</span></h2>
        </div>
        <button type="button" className="wardrobe__seed" onClick={onRefresh} disabled={loading}>
          {loading ? "Loading…" : "Refresh"}
        </button>
      </header>

      {loading ? (
        <p className="history__empty">Opening the archive…</p>
      ) : entries.length === 0 ? (
        <p className="history__empty">
          No looks saved yet. Style your first outfit above and it will live here.
        </p>
      ) : (
        <ul className="history__list">
          {entries.map((entry) => {
            const first = entry.candidates[0];
            const thumbs = (first?.items ?? [])
              .map((id) => itemById.get(id))
              .filter((item) => item?.image_path)
              .slice(0, 4);
            return (
              <li key={entry.outfit_id} className="history__item">
                <div className="history__thumbs" aria-hidden="true">
                  {thumbs.length > 0 ? (
                    thumbs.map((item) => (
                      <img
                        key={item!.id}
                        src={`/api/media/${item!.image_path}`}
                        alt=""
                        loading="lazy"
                      />
                    ))
                  ) : (
                    <span className="history__thumb-fallback">✦</span>
                  )}
                </div>
                <div className="history__body">
                  <p className="history__desc">{first?.desc ?? "Outfit"}</p>
                  <p className="history__meta">
                    {entry.event_type}
                    {entry.temp_c !== null ? ` · ${entry.temp_c}°C` : ""} · {formatDate(entry.created_at)}
                    {entry.evaluation?.source ? ` · ${entry.evaluation.source} judge` : ""}
                  </p>
                </div>
                {entry.evaluation?.winner && <span className="tag">Editor&apos;s pick</span>}
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
