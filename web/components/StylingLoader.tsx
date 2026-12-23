"use client";

import { AnimatePresence, motion } from "framer-motion";
import { useEffect, useState } from "react";

const MESSAGES = [
  "Reading the wardrobe",
  "Weighing the weather",
  "Harmonizing colors",
  "Setting the formality",
  "Curating accessories",
  "Judging the looks",
];

export function StylingLoader() {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => setIndex((i) => (i + 1) % MESSAGES.length), 1500);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="loader" role="status" aria-live="polite">
      <svg className="loader__stitch" viewBox="0 0 260 60" aria-hidden="true">
        <path
          className="loader__thread"
          d="M8 42 C 60 42, 60 14, 112 14 S 164 42, 216 42"
        />
        <g className="loader__needle">
          <line x1="0" y1="0" x2="26" y2="-14" />
        </g>
      </svg>

      <AnimatePresence mode="wait">
        <motion.p
          key={index}
          className="label"
          initial={{ opacity: 0, y: 6 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -6 }}
          transition={{ duration: 0.35 }}
        >
          {MESSAGES[index]}
        </motion.p>
      </AnimatePresence>

      <div className="loader__cards">
        {[0, 1].map((i) => (
          <div key={i} className="skeleton" style={{ animationDelay: `${i * 0.2}s` }}>
            <div className="skeleton__line skeleton__line--short" />
            <div className="skeleton__line" />
            <div className="skeleton__line" />
            <div className="skeleton__line skeleton__line--mid" />
          </div>
        ))}
      </div>
    </div>
  );
}
