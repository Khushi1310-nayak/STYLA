"use client";

import { motion } from "framer-motion";

import { colorHex } from "@/lib/colors";
import { mediaUrl } from "@/components/WardrobePanel";
import type { Evaluation, OutfitCandidate, WardrobeItem } from "@/lib/types";

type Props = {
  candidate: OutfitCandidate;
  index: number;
  evaluation: Evaluation;
  wardrobe: WardrobeItem[];
  onRate?: (rating: 1 | -1) => Promise<void>;
  ratedRating?: 1 | -1 | null;
};

function clean(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

function isWinnerLook(winner: string | null, desc: string): boolean {
  if (!winner) return false;
  return clean(winner).includes(clean(desc));
}

export function OutfitCard({
  candidate,
  index,
  evaluation,
  wardrobe,
  onRate,
  ratedRating,
}: Props) {
  const winner = isWinnerLook(evaluation.winner, candidate.desc);
  const itemById = new Map(wardrobe.map((item) => [item.id, item]));
  const byLabel = new Map(
    wardrobe.map((item) => [item.label.toLowerCase(), item]),
  );
  const pieces = candidate.desc.split(", ").map((label, pieceIndex) => {
    const item =
      (candidate.items[pieceIndex]
        ? itemById.get(candidate.items[pieceIndex])
        : undefined) ?? byLabel.get(label.toLowerCase());
    return { label, color: item?.color ?? "", image: mediaUrl(item?.image_path ?? null) };
  });

  return (
    <motion.article
      className={`look${winner ? " look--winner" : ""}`}
      initial={{ opacity: 0, y: 32, filter: "blur(8px)" }}
      animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
      transition={{ delay: index * 0.12, duration: 0.7, ease: [0.16, 1, 0.3, 1] }}
      whileHover={{ y: -4 }}
    >
      <header className="look__head">
        <span className="look__index">0{index + 1}</span>
        {winner && <span className="look__badge">Editor&apos;s pick</span>}
        <span className="look__score">Score {candidate.score}</span>
      </header>

      <ul className="look__pieces">
        {pieces.map((piece) => (
          <li key={piece.label}>
            {piece.image ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img className="look__thumb" src={piece.image} alt="" loading="lazy" />
            ) : piece.color ? (
              <span className="dot" style={{ background: colorHex(piece.color) }} aria-hidden="true" />
            ) : null}
            {piece.label}
          </li>
        ))}
      </ul>

      <p className="look__accessory">
        <em>{candidate.accessory_suggestion}</em>
      </p>

      {(candidate.makeup || candidate.hair) && (
        <p className="look__beauty">
          {candidate.makeup}
          {candidate.makeup && candidate.hair ? " · " : ""}
          {candidate.hair}
        </p>
      )}

      {candidate.rationale && <p className="look__why">{candidate.rationale}</p>}

      {onRate && (
        <footer className="look__feedback">
          {ratedRating ? (
            <span className="look__rated">
              {ratedRating === 1 ? "Kept. The atelier takes note." : "Noted - we will steer away."}
            </span>
          ) : (
            <>
              <span className="label">Would you wear it?</span>
              <span className="look__ratebuttons">
                <button type="button" aria-label="Like this outfit" onClick={() => void onRate(1)}>
                  👍
                </button>
                <button type="button" aria-label="Dislike this outfit" onClick={() => void onRate(-1)}>
                  👎
                </button>
              </span>
            </>
          )}
        </footer>
      )}

      {winner && typeof evaluation.confidence === "number" && (
        <div className="look__meter">
          <motion.div
            className="look__meter-fill"
            initial={{ scaleX: 0 }}
            animate={{ scaleX: evaluation.confidence }}
            transition={{ duration: 1.1, delay: 0.4, ease: [0.16, 1, 0.3, 1] }}
          />
          <span className="look__meter-label">
            Confidence {Math.round(evaluation.confidence * 100)}%
          </span>
        </div>
      )}
    </motion.article>
  );
}
