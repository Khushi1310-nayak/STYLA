import Link from "next/link";

import { Hero } from "@/components/Hero";
import { Marquee } from "@/components/Marquee";
import { Nav } from "@/components/Nav";
import { Reveal } from "@/components/Reveal";

const STEPS = [
  {
    num: "01",
    title: "The intake",
    body: "An occasion, the weather, and what hangs in your wardrobe. Or seed the demo wardrobe in one click.",
  },
  {
    num: "02",
    title: "The council",
    body: "Trend, weather, color, formality, wardrobe and accessory agents work in parallel. An evaluator ranks every combination they propose.",
  },
  {
    num: "03",
    title: "The look",
    body: "Two complete outfits with plain-word reasoning and a confidence score. Repeat, refine, keep what works.",
  },
];

export default function HomePage() {
  return (
    <main>
      <Nav />
      <Hero />
      <Marquee />

      <section id="atelier" className="manifesto">
        <Reveal>
          <p className="label">The philosophy</p>
          <h2 className="display">
            Getting dressed is a decision. <em>We make it deliberate.</em>
          </h2>
          <p className="manifesto__body">
            Seven specialist agents read your wardrobe, the sky, the occasion
            and your colors - then a final judge ranks what survives. What comes
            out is not a suggestion. It is a look.
          </p>
        </Reveal>
        <span className="manifesto__mark" aria-hidden="true">
          ✦
        </span>
      </section>

      <section id="process" className="process">
        <Reveal>
          <p className="label">The process</p>
        </Reveal>
        <div className="process__grid">
          {STEPS.map((step, index) => (
            <Reveal key={step.num} delay={index * 0.1} className="process__step">
              <span className="process__num">{step.num}</span>
              <h3>{step.title}</h3>
              <p>{step.body}</p>
            </Reveal>
          ))}
        </div>
      </section>

      <section className="cta">
        <Reveal>
          <p className="label">Ready when you are</p>
          <Link href="/studio" className="cta__link display">
            Enter the atelier <span>→</span>
          </Link>
          <p className="cta__sub">No installation. A wardrobe, an occasion, and a mirror.</p>
        </Reveal>
      </section>

      <footer className="footer">
        <span className="label">STYLA © 2026</span>
        <span className="label">A multi-agent mirror by Manisa Nayak</span>
      </footer>
    </main>
  );
}
