import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "STYLA - Multi-Agent Atelier",
    short_name: "STYLA",
    description:
      "A multi-agent AI fashion stylist: daily outfits, event looks and wardrobe intelligence.",
    start_url: "/",
    display: "standalone",
    background_color: "#f4eee2",
    theme_color: "#131110",
    icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml" }],
  };
}
