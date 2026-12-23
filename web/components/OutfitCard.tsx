"use client";

import { motion } from "framer-motion";

import { colorHex } from "@/lib/colors";
import type { Evaluation, OutfitCandidate, WardrobeItem } from "@/lib/types";

type Props = {
  candidate: OutfitCandidate;
  index: number;
  evaluation: Evaluation;
  wardrobe: WardrobeItem[];
};

function clean(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim();
}

function isWinnerLook(winner: string | null, desc: string): boolean {
  if (!winner) return false;
  return clean(winner).includes(clean(desc));
}

export function OutfitCard({ candidate, index, evaluation, wardrobe }: Props) {
  const winner = isWinnerLook(evaluation.winner, candidate.desc);
  const itemById = new Map(wardrobe.map((item) => [item.id, item]));
  const pieces = candidate.desc.split(", ").map((label, pieceIndex) => {
    const item = candidate.items[pieceIndex]
      ? itemById.get(candidate.items[pieceIndex])
      : undefined;
    return { label, color: item?.color ?? "" };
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
            {piece.color && (
              <span className="dot" style={{ background: colorHex(piece.color) }} aria-hidden="true" />
            )}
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
