"use client";

import { colorHex } from "@/lib/colors";
import type { WardrobeItem } from "@/lib/types";

type Props = {
  items: WardrobeItem[];
  loading: boolean;
  seeding: boolean;
  onSeed: () => void;
  onRemove: (id: string) => void;
};

export function WardrobePanel({ items, loading, seeding, onSeed, onRemove }: Props) {
  return (
    <section className="wardrobe">
      <header className="wardrobe__head">
        <span className="label">Wardrobe · {items.length}</span>
        <button
          type="button"
          className="wardrobe__seed"
          onClick={onSeed}
          disabled={seeding}
        >
          {seeding ? "Seeding…" : items.length ? "Add demo pieces" : "Seed demo wardrobe"}
        </button>
      </header>

      {loading ? (
        <p className="wardrobe__empty">Opening the closet…</p>
      ) : items.length === 0 ? (
        <p className="wardrobe__empty">
          The closet is empty. Seed it with demo pieces, or add your own through
          the API.
        </p>
      ) : (
        <ul className="wardrobe__list">
          {items.map((item) => (
            <li key={item.id}>
              <span
                className="dot"
                style={{ background: colorHex(item.color) }}
                aria-hidden="true"
              />
              <span className="wardrobe__label">{item.label}</span>
              <span className="wardrobe__category">{item.category}</span>
              <button
                type="button"
                aria-label={`Remove ${item.label}`}
                onClick={() => onRemove(item.id)}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
