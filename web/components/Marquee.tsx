const WORDS = [
  "Multi-agent",
  "Wardrobe memory",
  "Weather aware",
  "Color harmony",
  "Event formality",
  "Accessory curation",
  "Evaluated looks",
];

function Group({ hidden }: { hidden?: boolean }) {
  return (
    <div className="marquee__group" aria-hidden={hidden || undefined}>
      {WORDS.map((word) => (
        <span key={word} className="marquee__item">
          {word}
          <i aria-hidden="true">✦</i>
        </span>
      ))}
    </div>
  );
}

export function Marquee() {
  return (
    <div className="marquee" aria-hidden="true">
      <div className="marquee__track">
        <Group />
        <Group hidden />
      </div>
    </div>
  );
}
