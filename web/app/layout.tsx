import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { ServiceWorkerRegister } from "@/components/ServiceWorkerRegister";

// Self-hosted variable fonts - no Google Fonts fetch at build or runtime.
import "@fontsource-variable/fraunces";
import "@fontsource-variable/manrope";

import "./globals.css";

export const metadata: Metadata = {
  title: "STYLA - The Multi-Agent Atelier",
  description:
    "A multi-agent AI fashion stylist: daily outfits, event looks and wardrobe intelligence - weather aware, color minded.",
  manifest: "/manifest.webmanifest",
  openGraph: {
    title: "STYLA - The Multi-Agent Atelier",
    description:
      "A multi-agent AI fashion stylist: daily outfits, event looks and wardrobe intelligence - weather aware, color minded.",
    images: [{ url: "/og-thumbnail.png", width: 1200, height: 630 }],
  },
  twitter: {
    card: "summary_large_image",
    title: "STYLA - The Multi-Agent Atelier",
    images: ["/og-thumbnail.png"],
  },
  appleWebApp: {
    capable: true,
    statusBarStyle: "default",
    title: "STYLA",
  },
};

export const viewport: Viewport = {
  themeColor: "#131110",
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <body>
        {children}
        <ServiceWorkerRegister />
        <div className="grain" aria-hidden="true" />
      </body>
    </html>
  );
}
