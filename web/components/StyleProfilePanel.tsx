"use client";

import { useEffect, useState } from "react";

import { colorHex } from "@/lib/colors";
import type { UserProfile } from "@/lib/types";

const COLOR_CHOICES = [
  "white",
  "black",
  "beige",
  "navy",
  "blue",
  "red",
  "green",
  "olive",
  "grey",
  "brown",
  "pink",
  "gold",
];

const BODY_SHAPES = ["hourglass", "pear", "apple", "rectangle", "inverted triangle"];

type Props = {
  profile: UserProfile | null;
  onSave: (update: {
    preferred_colors: string[];
    disliked_items: string[];
    body_shape: string | null;
  }) => Promise<void>;
};

export function StyleProfilePanel({ profile, onSave }: Props) {
  const [colors, setColors] = useState<string[]>([]);
  const [dislikedText, setDislikedText] = useState("");
  const [bodyShape, setBodyShape] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!profile) return;
    setColors(profile.preferred_colors ?? []);
    setDislikedText((profile.disliked_items ?? []).join(", "));
    setBodyShape(profile.body_shape);
  }, [profile]);

  const toggleColor = (color: string) => {
    setSaved(false);
    setColors((current) =>
      current.includes(color)
        ? current.filter((entry) => entry !== color)
        : [...current, color],
    );
  };

  const save = async () => {
    setSaving(true);
    setError(null);
    try {
      await onSave({
        preferred_colors: colors,
        disliked_items: dislikedText
          .split(",")
          .map((item) => item.trim())
          .filter(Boolean),
        body_shape: bodyShape,
      });
      setSaved(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save your profile.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="profile-panel" aria-label="Style profile">
      <header className="wardrobe__head">
        <span className="label">Style moodboard</span>
        <span className="profile-panel__hint">steers the color agent</span>
      </header>

      <p className="profile-panel__label">Colors you love</p>
      <div className="swatches" role="group" aria-label="Preferred colors">
        {COLOR_CHOICES.map((color) => {
          const active = colors.includes(color);
          return (
            <button
              key={color}
              type="button"
              className={`swatch${active ? " swatch--active" : ""}`}
              aria-pressed={active}
              aria-label={color}
              title={color}
              onClick={() => toggleColor(color)}
            >
              <span style={{ background: colorHex(color) }} aria-hidden="true" />
            </button>
          );
        })}
      </div>

      <p className="profile-panel__label">Silhouette notes</p>
      <div className="chips" role="group" aria-label="Body shape">
        {BODY_SHAPES.map((shape) => (
          <button
            key={shape}
            type="button"
            className={`chip${bodyShape === shape ? " chip--active" : ""}`}
            aria-pressed={bodyShape === shape}
            onClick={() => {
              setSaved(false);
              setBodyShape(bodyShape === shape ? null : shape);
            }}
          >
            {shape}
          </button>
        ))}
      </div>

      <label className="profile-panel__field">
        <span className="label">Never wear</span>
        <input
          type="text"
          value={dislikedText}
          placeholder="neon, short-length skirts, …"
          onChange={(event) => {
            setSaved(false);
            setDislikedText(event.target.value);
          }}
        />
      </label>

      <button type="button" className="btn btn--ghost btn--small profile-panel__save" onClick={save} disabled={saving}>
        {saving ? "Saving…" : saved ? "Saved ✓" : "Save style profile"}
      </button>
      {error && <p className="playground__error">{error}</p>}
    </section>
  );
}
