export type HttpMethod = "GET" | "POST" | "PUT" | "DELETE";

export type PathParam = { name: string; description: string };
export type ResponseDoc = { code: string; note: string };

export type EndpointDoc = {
  id: string;
  group: string;
  method: HttpMethod;
  path: string;
  summary: string;
  auth: "key" | "master" | "public";
  samplePath: string;
  sampleBody?: string;
  playground: boolean;
  notes?: string;
  pathParams?: PathParam[];
  responseExample?: string;
  responses?: ResponseDoc[];
};

export const ENDPOINTS: EndpointDoc[] = [
  // -- System ---------------------------------------------------------
  {
    id: "health",
    group: "System",
    method: "GET",
    path: "/health",
    summary: "Returns the API status, the active storage backend and the configured LLM providers. Public - no key needed.",
    auth: "public",
    samplePath: "/health",
    playground: true,
    responseExample: `{
  "status": "ok",
  "storage": "SupabaseStorage",
  "llm_providers": ["gemini", "groq", "openrouter"]
}`,
    responses: [
      { code: "200", note: "API is up" },
    ],
  },

  // -- Wardrobe -------------------------------------------------------
  {
    id: "wardrobe-list",
    group: "Wardrobe",
    method: "GET",
    path: "/users/{user_id}/wardrobe",
    summary: "Lists every item in a user's wardrobe, oldest first. Unknown users simply get an empty list.",
    auth: "key",
    samplePath: "/users/demo/wardrobe",
    playground: true,
    pathParams: [{ name: "user_id", description: "Any string you choose - there are no accounts to create." }],
    responseExample: `[
  {
    "id": "ff97a436",
    "label": "Silk Scarf",
    "category": "accessory",
    "color": "gold",
    "season_tags": ["all"],
    "formality": 2,
    "image_path": null
  }
]`,
    responses: [
      { code: "200", note: "List of items (possibly empty)" },
      { code: "401", note: "Missing or invalid key" },
    ],
  },
  {
    id: "wardrobe-add",
    group: "Wardrobe",
    method: "POST",
    path: "/users/{user_id}/wardrobe",
    summary: "Adds a clothing item. The id is generated for you if you leave it out.",
    auth: "key",
    samplePath: "/users/demo/wardrobe",
    sampleBody: JSON.stringify(
      {
        label: "White T-shirt",
        category: "top",
        color: "white",
        season_tags: ["summer"],
        formality: 1,
      },
      null,
      2,
    ),
    playground: true,
    pathParams: [{ name: "user_id", description: "Owner of the wardrobe." }],
    responseExample: `{
  "id": "30b4ef11",
  "label": "White T-shirt",
  "category": "top",
  "color": "white",
  "season_tags": ["summer"],
  "formality": 1,
  "image_path": null
}`,
    responses: [
      { code: "201", note: "Item created" },
      { code: "401", note: "Missing or invalid key" },
      { code: "422", note: "Validation error (bad category, formality outside 1-5, ...)" },
    ],
  },
  {
    id: "wardrobe-delete",
    group: "Wardrobe",
    method: "DELETE",
    path: "/users/{user_id}/wardrobe/{item_id}",
    summary: "Removes one item from the wardrobe.",
    auth: "key",
    samplePath: "/users/demo/wardrobe/REPLACE_WITH_ITEM_ID",
    playground: true,
    pathParams: [
      { name: "user_id", description: "Owner of the wardrobe." },
      { name: "item_id", description: "Id returned when the item was created." },
    ],
    responses: [
      { code: "204", note: "Deleted - no body" },
      { code: "404", note: "No such item for that user" },
    ],
  },
  {
    id: "wardrobe-scan",
    group: "Wardrobe",
    method: "POST",
    path: "/users/{user_id}/wardrobe/scan",
    summary: "Uploads a clothing photo and asks a vision model to tag it. Returns a draft - nothing is saved to the wardrobe until you confirm it.",
    auth: "key",
    samplePath: "/users/demo/wardrobe/scan",
    playground: false,
    notes: "multipart/form-data with a `file` field (jpeg/png/webp/gif, max 10 MB). Use the API's /docs or curl. Needs a vision-capable model (Gemini Flash by default).",
    pathParams: [{ name: "user_id", description: "Owner of the wardrobe." }],
    responseExample: `{
  "label": "White Linen Shirt",
  "category": "top",
  "color": "white",
  "season_tags": ["summer"],
  "formality": 2,
  "confidence": 0.91,
  "image_path": "3f2a9c....png"
}`,
    responses: [
      { code: "200", note: "Draft tags + stored image name" },
      { code: "415", note: "Not an image" },
      { code: "413", note: "Larger than 10 MB" },
      { code: "503", note: "Vision model unavailable" },
    ],
  },

  // -- Profile --------------------------------------------------------
  {
    id: "profile-update",
    group: "Profile",
    method: "PUT",
    path: "/users/{user_id}/profile",
    summary: "Updates the style profile: preferred colors, disliked items, body shape. Fields you omit keep their current value.",
    auth: "key",
    samplePath: "/users/demo/profile",
    sampleBody: JSON.stringify(
      { preferred_colors: ["blue", "beige"], body_shape: "apple" },
      null,
      2,
    ),
    playground: true,
    pathParams: [{ name: "user_id", description: "Profile owner." }],
    responseExample: `{
  "user_id": "demo",
  "preferred_colors": ["blue", "beige"],
  "disliked_items": [],
  "body_shape": "apple",
  "wardrobe_size": 6
}`,
    responses: [
      { code: "200", note: "Updated profile" },
      { code: "401", note: "Missing or invalid key" },
    ],
  },

  // -- Styling --------------------------------------------------------
  {
    id: "stylize",
    group: "Styling",
    method: "POST",
    path: "/stylize",
    summary: "Runs the whole agent team for one request, saves the outfit to history and returns ranked looks with an evaluation.",
    auth: "key",
    samplePath: "/stylize",
    sampleBody: JSON.stringify(
      { user_id: "demo", event_type: "date", temp_c: 18 },
      null,
      2,
    ),
    playground: true,
    notes: "event_type: casual, smart-casual, business, date, party, formal. Pass `location` (e.g. \"Mumbai\") to use live weather instead of temp_c. Needs at least one wardrobe item.",
    responseExample: `{
  "final_recommendations": [
    {
      "desc": "White T-shirt, Blue Jeans, Black Blazer, White Sneakers, Black Watch",
      "score": 8.14,
      "items": ["i1", "i2", "i3", "i5", "i7"],
      "accessory_suggestion": "White sneakers + a black crossbody bag",
      "makeup": "Soft tinted balm",
      "hair": "Low ponytail",
      "rationale": "Keeps the tailored blazer relaxed and practical."
    }
  ],
  "evaluation": {
    "ranked": [{ "desc": "White T-shirt, ...", "score": 8.5, "verdict": "keep", "rationale": "Balanced and weather-ready." }],
    "winner": "White T-shirt, Blue Jeans, Black Blazer, White Sneakers, Black Watch",
    "confidence": 0.9,
    "source": "llm"
  },
  "weather": { "location": "Bhubaneswar", "temp_c": 19.9, "season_tags": ["spring", "fall"], "source": "open-meteo" },
  "trends": { "trends": ["quiet luxury", "wide-leg denim"], "notes": "", "source": "llm" },
  "outfit_id": 12
}`,
    responses: [
      { code: "200", note: "Ranked looks, saved as outfit_id" },
      { code: "400", note: "The user's wardrobe is empty" },
      { code: "401", note: "Missing or invalid key" },
    ],
  },

  // -- History & feedback ---------------------------------------------
  {
    id: "history",
    group: "History & feedback",
    method: "GET",
    path: "/users/{user_id}/history",
    summary: "Saved outfits, newest first. Use ?limit=1-100 (default 20) to control how many come back.",
    auth: "key",
    samplePath: "/users/demo/history",
    playground: true,
    pathParams: [{ name: "user_id", description: "Whose history to read." }],
    responseExample: `[
  {
    "outfit_id": 12,
    "event_type": "date",
    "temp_c": 19.9,
    "created_at": "2026-12-23T11:02:11+00:00",
    "candidates": [{ "desc": "White T-shirt, Blue Jeans, Black Blazer, ...", "score": 8.14 }],
    "evaluation": { "winner": "White T-shirt, ...", "confidence": 0.9, "source": "llm" }
  }
]`,
    responses: [{ code: "200", note: "List of saved outfits" }],
  },
  {
    id: "feedback",
    group: "History & feedback",
    method: "POST",
    path: "/feedback",
    summary: "Records a 👍 (1) or 👎 (-1) on a saved outfit. Later styling runs read this and steer toward what you liked.",
    auth: "key",
    samplePath: "/feedback",
    sampleBody: JSON.stringify(
      { user_id: "demo", outfit_id: 1, rating: 1, comment: "loved it" },
      null,
      2,
    ),
    playground: true,
    responseExample: `{ "feedback_id": 7 }`,
    responses: [
      { code: "201", note: "Feedback saved" },
      { code: "404", note: "No such outfit for that user" },
      { code: "422", note: "rating must be 1 or -1" },
    ],
  },

  // -- API keys -------------------------------------------------------
  {
    id: "keys-create",
    group: "API keys",
    method: "POST",
    path: "/keys",
    summary: "Creates a key. The plaintext key is returned exactly once and stored only as a hash.",
    auth: "master",
    samplePath: "/keys",
    sampleBody: JSON.stringify({ name: "my-laptop" }, null, 2),
    playground: false,
    notes: "Master key only. The playground's key manager already does this.",
    responseExample: `{
  "id": "dc3a1f...",
  "name": "my-laptop",
  "prefix": "sty_AbC123",
  "created_at": "2026-12-23T11:00:00+00:00",
  "last_used_at": null,
  "key": "sty_AbC123................................"
}`,
    responses: [
      { code: "201", note: "Key created (shown once)" },
      { code: "401", note: "Master key required" },
    ],
  },
  {
    id: "keys-list",
    group: "API keys",
    method: "GET",
    path: "/keys",
    summary: "Lists keys with their name, prefix and usage timestamps. The secret itself is never returned.",
    auth: "master",
    samplePath: "/keys",
    playground: false,
    responseExample: `[
  {
    "id": "dc3a1f...",
    "name": "docs playground",
    "prefix": "sty_kn4sQdLk",
    "created_at": "2026-12-23T11:00:00+00:00",
    "last_used_at": "2026-12-23T11:12:31+00:00"
  }
]`,
    responses: [{ code: "200", note: "List of key metadata" }],
  },
  {
    id: "keys-revoke",
    group: "API keys",
    method: "DELETE",
    path: "/keys/{key_id}",
    summary: "Revokes a key by deleting it. It stops authenticating immediately.",
    auth: "master",
    samplePath: "/keys/REPLACE_WITH_KEY_ID",
    playground: false,
    pathParams: [{ name: "key_id", description: "id from GET /keys." }],
    responses: [
      { code: "204", note: "Deleted - no body" },
      { code: "404", note: "Unknown key id" },
    ],
  },
];

export const GROUPS = ["System", "Wardrobe", "Profile", "Styling", "History & feedback", "API keys"];

export const DOC_NAV_GROUPS = [
  {
    label: "Start",
    links: [{ href: "/docs", label: "Overview" }],
  },
  {
    label: "Reference",
    links: [
      { href: "/docs/api", label: "API reference" },
      { href: "/docs/data-model", label: "Data model" },
    ],
  },
  {
    label: "Try it",
    links: [{ href: "/docs/playground", label: "Playground" }],
  },
  {
    label: "Integrations",
    links: [{ href: "/docs/mcp", label: "MCP server" }],
  },
  {
    label: "Ship it",
    links: [
      { href: "/docs/deploy", label: "Deploy & self-host" },
      { href: "/docs/changelog", label: "Changelog" },
    ],
  },
];
