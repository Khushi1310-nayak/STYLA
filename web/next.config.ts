import type { NextConfig } from "next";

const BACKEND_URL = process.env.STYLA_API_URL ?? "http://127.0.0.1:8000";

const nextConfig: NextConfig = {
  // Self-contained server bundle for the single-container deployment.
  output: "standalone",
  // In the combined container, Next.js is the only public process: backend
  // paths are rewritten to the internal FastAPI server so one URL serves
  // the site, the docs, the playground and the API itself.
  async rewrites() {
    return {
      afterFiles: [
        { source: "/health", destination: `${BACKEND_URL}/health` },
        { source: "/stylize", destination: `${BACKEND_URL}/stylize` },
        { source: "/feedback", destination: `${BACKEND_URL}/feedback` },
        { source: "/keys", destination: `${BACKEND_URL}/keys` },
        { source: "/keys/:path*", destination: `${BACKEND_URL}/keys/:path*` },
        { source: "/users/:path*", destination: `${BACKEND_URL}/users/:path*` },
        { source: "/media/:path*", destination: `${BACKEND_URL}/media/:path*` },
      ],
    };
  },
};

export default nextConfig;
