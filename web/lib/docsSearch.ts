export type SearchEntry = {
  title: string;
  href: string;
  page: string;
  keywords: string;
};

export const SEARCH_INDEX: SearchEntry[] = [
  // Overview
  { title: "Quickstart", href: "/docs", page: "Overview", keywords: "first request curl python javascript auth key install" },
  { title: "Authentication", href: "/docs", page: "Overview", keywords: "x-api-key master key generated sty_ header" },
  { title: "Base URL", href: "/docs", page: "Overview", keywords: "localhost 8000 http endpoint" },
  { title: "Errors & status codes", href: "/docs", page: "Overview", keywords: "400 401 404 413 415 422 503 detail" },
  { title: "Rate limits", href: "/docs", page: "Overview", keywords: "quota free tier fallback llm" },

  // Endpoints
  { title: "GET /health", href: "/docs/api#health", page: "API reference", keywords: "status storage providers public" },
  { title: "GET /users/{user_id}/wardrobe", href: "/docs/api#wardrobe-list", page: "API reference", keywords: "list items clothes" },
  { title: "POST /users/{user_id}/wardrobe", href: "/docs/api#wardrobe-add", page: "API reference", keywords: "add item category color formality" },
  { title: "DELETE /users/{user_id}/wardrobe/{item_id}", href: "/docs/api#wardrobe-delete", page: "API reference", keywords: "remove delete" },
  { title: "POST /users/{user_id}/wardrobe/scan", href: "/docs/api#wardrobe-scan", page: "API reference", keywords: "photo upload vision image multipart" },
  { title: "PUT /users/{user_id}/profile", href: "/docs/api#profile-update", page: "API reference", keywords: "preferences colors body shape" },
  { title: "POST /stylize", href: "/docs/api#stylize", page: "API reference", keywords: "outfit style agents recommendation evaluation" },
  { title: "GET /users/{user_id}/history", href: "/docs/api#history", page: "API reference", keywords: "past outfits saved" },
  { title: "POST /feedback", href: "/docs/api#feedback", page: "API reference", keywords: "like dislike rating thumbs" },
  { title: "POST /keys", href: "/docs/api#keys-create", page: "API reference", keywords: "create api key master" },
  { title: "GET /keys", href: "/docs/api#keys-list", page: "API reference", keywords: "list keys prefix" },
  { title: "DELETE /keys/{key_id}", href: "/docs/api#keys-revoke", page: "API reference", keywords: "revoke delete key" },

  // Data model
  { title: "WardrobeItem", href: "/docs/data-model#wardrobe-item", page: "Data model", keywords: "id label category color season formality image" },
  { title: "User profile", href: "/docs/data-model#user-profile", page: "Data model", keywords: "preferred colors disliked body shape wardrobe" },
  { title: "Outfit record", href: "/docs/data-model#outfit-record", page: "Data model", keywords: "outfit_id candidates evaluation winner confidence" },
  { title: "Outfit candidate", href: "/docs/data-model#outfit-candidate", page: "Data model", keywords: "desc score items accessory makeup rationale" },
  { title: "Feedback", href: "/docs/data-model#feedback", page: "Data model", keywords: "rating comment like dislike" },

  // Other pages
  { title: "MCP server", href: "/docs/mcp", page: "MCP server", keywords: "hermes claude desktop tools stdio host config" },
  { title: "MCP tools", href: "/docs/mcp", page: "MCP server", keywords: "style_outfit list_wardrobe scan_wardrobe_photo" },
  { title: "Playground", href: "/docs/playground", page: "Playground", keywords: "try request key generate run" },
  { title: "Deploy & self-host", href: "/docs/deploy", page: "Deploy", keywords: "render vercel supabase production hosting docker env" },
  { title: "Environment variables", href: "/docs/deploy", page: "Deploy", keywords: "api key model cors storage supabase uploads" },
  { title: "Changelog", href: "/docs/changelog", page: "Changelog", keywords: "version release history" },
];
