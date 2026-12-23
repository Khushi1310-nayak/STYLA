const COLOR_HEX: Record<string, string> = {
  white: "#f5f2ea",
  black: "#1b1a18",
  blue: "#33557a",
  navy: "#222d44",
  beige: "#d9c7a8",
  red: "#8c2f33",
  grey: "#8a8780",
  gray: "#8a8780",
  brown: "#6b4a2f",
  green: "#3f5c45",
  olive: "#6b6b3a",
  pink: "#d9a6a6",
  yellow: "#d9b64a",
  purple: "#5b4a6b",
  orange: "#b46a3a",
  denim: "#41618b",
  cream: "#efe6d2",
  gold: "#c6a15b",
  silver: "#c9c7c2",
};

export function colorHex(name: string): string {
  const key = name.toLowerCase().trim();
  return COLOR_HEX[key] ?? "#b7ad9c";
}
