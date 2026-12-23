import type { CSSProperties } from "react";

const LETTERS = "STYLA".split("");

export function Hero() {
  return (
    <section className="hero">
      <span className="hero__word" aria-hidden="true">
        atelier
      </span>

      <div className="hero__badge" aria-hidden="true">
        <svg viewBox="0 0 120 120" className="hero__badge-svg">
          <defs>
            <path
              id="badge-circle"
              d="M60,60 m-46,0 a46,46 0 1,1 92,0 a46,46 0 1,1 -92,0"
            />
          </defs>
          <text>
            <textPath href="#badge-circle">
              STYLA · FASHION INTELLIGENCE · WARDROBE MEMORY ·
            </textPath>
          </text>
        </svg>
        <span className="hero__badge-star">✦</span>
      </div>

      <p className="label hero__label">Multi-agent atelier - est. 2026</p>

      <h1 className="hero__title display" aria-label="STYLA">
        {LETTERS.map((letter, index) => (
          <span key={index} className="hero__letter" aria-hidden="true">
            <span style={{ "--i": index } as CSSProperties}>{letter}</span>
          </span>
        ))}
      </h1>

      <div className="hero__meta">
        <p className="hero__tagline">A mirror with memory.</p>
        <div className="hero__meta-right">
          <span className="label">Seven agents · One wardrobe</span>
          <span className="label hero__scroll">Scroll</span>
        </div>
      </div>
    </section>
  );
}
