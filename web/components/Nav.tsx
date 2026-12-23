"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

export function Nav() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header className={`nav${scrolled ? " nav--scrolled" : ""}`}>
      <Link href="/" className="nav__brand">
        STYLA<sup>®</sup>
      </Link>
      <nav className="nav__links" aria-label="Main">
        <Link href="/#atelier">The atelier</Link>
        <Link href="/#process">Process</Link>
        <Link href="/docs">Docs</Link>
        <Link href="/studio" className="btn btn--small">
          Enter studio
        </Link>
      </nav>
    </header>
  );
}
