"use client";

import { useEffect, useRef, useState } from "react";

import { colorHex } from "@/lib/colors";
import type { WardrobeItem, WardrobeScanDraft } from "@/lib/types";

const CATEGORIES = ["top", "bottom", "outer", "onepiece", "shoes", "accessory"] as const;
const SEASONS = ["spring", "summer", "fall", "winter", "all"] as const;
const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "image/webp", "image/gif"]);

type Props = {
  items: WardrobeItem[];
  loading: boolean;
  seeding: boolean;
  onSeed: () => void;
  onRemove: (id: string) => void;
  onScan: (file: File) => Promise<WardrobeScanDraft>;
  onSaveScanned: (item: Omit<WardrobeItem, "id">) => Promise<void>;
};

export function mediaUrl(imagePath: string | null): string | null {
  if (!imagePath) return null;
  // Supabase Storage refs are absolute public URLs; local refs are filenames.
  if (/^https?:\/\//i.test(imagePath)) return imagePath;
  return `/api/media/${encodeURIComponent(imagePath)}`;
}

export function WardrobePanel({
  items,
  loading,
  seeding,
  onSeed,
  onRemove,
  onScan,
  onSaveScanned,
}: Props) {
  const fileRef = useRef<HTMLInputElement>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [draft, setDraft] = useState<WardrobeScanDraft | null>(null);
  const [scanning, setScanning] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const clearDraft = () => {
    setDraft(null);
    setPreviewUrl(null);
    setError(null);
    if (fileRef.current) fileRef.current.value = "";
  };

  const handleFile = async (file: File | undefined) => {
    if (!file) return;
    setError(null);
    if (!ALLOWED_TYPES.has(file.type)) {
      setError("Please choose a JPG, PNG, WebP or GIF image.");
      return;
    }
    if (file.size > MAX_IMAGE_BYTES) {
      setError("That image is over 10 MB - please pick a smaller one.");
      return;
    }

    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setPreviewUrl(URL.createObjectURL(file));
    setScanning(true);
    setDraft(null);
    try {
      const result = await onScan(file);
      setDraft(result);
    } catch (err) {
      setPreviewUrl(null);
      setError(
        err instanceof Error
          ? err.message
          : "The atelier could not read that photo.",
      );
    } finally {
      setScanning(false);
    }
  };

  const toggleSeason = (season: string) => {
    setDraft((current) =>
      current
        ? {
            ...current,
            season_tags: current.season_tags.includes(season)
              ? current.season_tags.filter((entry) => entry !== season)
              : [...current.season_tags, season],
          }
        : current,
    );
  };

  const saveDraft = async () => {
    if (!draft) return;
    setSaving(true);
    setError(null);
    try {
      await onSaveScanned({
        label: draft.label.trim() || "Untitled item",
        category: draft.category,
        color: draft.color.trim() || "unknown",
        season_tags: draft.season_tags.length ? draft.season_tags : ["all"],
        formality: draft.formality,
        image_path: draft.image_path,
      });
      clearDraft();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save that piece.");
    } finally {
      setSaving(false);
    }
  };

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

      <div className="scan-box">
        <input
          ref={fileRef}
          type="file"
          accept="image/jpeg,image/png,image/webp,image/gif"
          capture="environment"
          className="scan-box__input"
          aria-label="Upload a clothing photo"
          onChange={(event) => {
            void handleFile(event.target.files?.[0]);
            event.target.value = "";
          }}
        />
        <button
          type="button"
          className="btn btn--ghost btn--small scan-box__button"
          onClick={() => fileRef.current?.click()}
          disabled={scanning || saving}
        >
          {scanning ? "Scanning photo…" : "Scan clothing photo ✦"}
        </button>
        <p className="scan-box__hint">
          On your phone this opens the camera; on desktop, the file picker.
        </p>
      </div>

      {(previewUrl || draft) && (
        <div className="scan-draft">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            className="scan-draft__image"
            src={previewUrl ?? mediaUrl(draft?.image_path ?? null) ?? ""}
            alt="Clothing being added to your wardrobe"
          />
          {scanning && <p className="scan-draft__status">Reading the garment…</p>}
          {draft && (
            <>
              <label className="scan-draft__field">
                <span className="label">Label</span>
                <input
                  type="text"
                  value={draft.label}
                  onChange={(event) =>
                    setDraft({ ...draft, label: event.target.value })
                  }
                />
              </label>
              <div className="scan-draft__row">
                <label className="scan-draft__field">
                  <span className="label">Category</span>
                  <select
                    value={draft.category}
                    onChange={(event) =>
                      setDraft({ ...draft, category: event.target.value })
                    }
                  >
                    {CATEGORIES.map((category) => (
                      <option key={category} value={category}>
                        {category}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="scan-draft__field">
                  <span className="label">Color</span>
                  <input
                    type="text"
                    value={draft.color}
                    onChange={(event) =>
                      setDraft({ ...draft, color: event.target.value })
                    }
                  />
                </label>
                <label className="scan-draft__field">
                  <span className="label">Formality {draft.formality}/5</span>
                  <input
                    type="range"
                    min={1}
                    max={5}
                    step={1}
                    value={draft.formality}
                    aria-label="Formality"
                    onChange={(event) =>
                      setDraft({ ...draft, formality: Number(event.target.value) })
                    }
                  />
                </label>
              </div>
              <div className="chips" role="group" aria-label="Seasons">
                {SEASONS.map((season) => (
                  <button
                    key={season}
                    type="button"
                    className={`chip${draft.season_tags.includes(season) ? " chip--active" : ""}`}
                    aria-pressed={draft.season_tags.includes(season)}
                    onClick={() => toggleSeason(season)}
                  >
                    {season}
                  </button>
                ))}
              </div>
              <p className="scan-draft__confidence">
                Vision confidence {Math.round(draft.confidence * 100)}% — edit anything,
                then save.
              </p>
              <div className="scan-draft__actions">
                <button
                  type="button"
                  className="btn btn--small"
                  onClick={saveDraft}
                  disabled={saving}
                >
                  {saving ? "Saving…" : "Add to wardrobe"}
                </button>
                <button
                  type="button"
                  className="wardrobe__seed"
                  onClick={clearDraft}
                  disabled={saving}
                >
                  Discard
                </button>
              </div>
            </>
          )}
        </div>
      )}

      {error && <p className="playground__error">{error}</p>}

      {loading ? (
        <p className="wardrobe__empty">Opening the closet…</p>
      ) : items.length === 0 ? (
        <p className="wardrobe__empty">
          The closet is empty. Scan a photo of a garment, or seed demo pieces to begin.
        </p>
      ) : (
        <ul className="wardrobe__list">
          {items.map((item) => {
            const src = mediaUrl(item.image_path);
            return (
              <li key={item.id}>
                {src ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img
                    className="wardrobe__thumb"
                    src={src}
                    alt={item.label}
                    loading="lazy"
                  />
                ) : (
                  <span
                    className="wardrobe__thumb wardrobe__thumb--fallback"
                    style={{ background: colorHex(item.color) }}
                    aria-hidden="true"
                  />
                )}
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
            );
          })}
        </ul>
      )}
    </section>
  );
}
