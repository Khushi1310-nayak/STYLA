export type HttpMethod = "GET" | "POST" | "PUT" | "DELETE";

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
};

export const ENDPOINTS: EndpointDoc[] = [
  // -- System ---------------------------------------------------------
  {
    id: "health",
    group: "System",
    method: "GET",
    path: "/health",
    summary: "Status, active storage backend and configured LLM providers. Public.",
    auth: "public",
    samplePath: "/health",
    playground: true,
  },

  // -- Wardrobe -------------------------------------------------------
  {
    id: "wardrobe-list",
    group: "Wardrobe",
    method: "GET",
    path: "/users/{user_id}/wardrobe",
    summary: "List every item in a user's wardrobe.",
    auth: "key",
    samplePath: "/users/demo/wardrobe",
    playground: true,
  },
  {
    id: "wardrobe-add",
    group: "Wardrobe",
    method: "POST",
    path: "/users/{user_id}/wardrobe",
    summary: "Add a clothing item. Returns it with a generated id.",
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
  },
  {
    id: "wardrobe-delete",
    group: "Wardrobe",
    method: "DELETE",
    path: "/users/{user_id}/wardrobe/{item_id}",
    summary: "Remove one item. 404 when it does not exist.",
    auth: "key",
    samplePath: "/users/demo/wardrobe/REPLACE_WITH_ITEM_ID",
    playground: true,
  },
  {
    id: "wardrobe-scan",
    group: "Wardrobe",
    method: "POST",
    path: "/users/{user_id}/wardrobe/scan",
    summary: "Upload a clothing photo (multipart) and get a vision-tagged draft.",
    auth: "key",
    samplePath: "/users/demo/wardrobe/scan",
    playground: false,
    notes: "Multipart upload - use /docs in the API (Swagger) or curl to send a file.",
  },

  // -- Profile --------------------------------------------------------
  {
    id: "profile-update",
    group: "Profile",
    method: "PUT",
    path: "/users/{user_id}/profile",
    summary: "Update preferred colors, disliked items or body shape.",
    auth: "key",
    samplePath: "/users/demo/profile",
    sampleBody: JSON.stringify(
      { preferred_colors: ["blue", "beige"], body_shape: "apple" },
      null,
      2,
    ),
    playground: true,
  },

  // -- Styling --------------------------------------------------------
  {
    id: "stylize",
    group: "Styling",
    method: "POST",
    path: "/stylize",
    summary: "Run the agent team, save the outfit and return ranked looks + evaluation.",
    auth: "key",
    samplePath: "/stylize",
    sampleBody: JSON.stringify(
      { user_id: "demo", event_type: "date", temp_c: 18 },
      null,
      2,
    ),
    playground: true,
    notes: "Requires at least one wardrobe item for that user.",
  },

  // -- History & feedback ---------------------------------------------
  {
    id: "history",
    group: "History & feedback",
    method: "GET",
    path: "/users/{user_id}/history",
    summary: "Saved outfits, newest first (limit 1-100, default 20).",
    auth: "key",
    samplePath: "/users/demo/history",
    playground: true,
  },
  {
    id: "feedback",
    group: "History & feedback",
    method: "POST",
    path: "/feedback",
    summary: "👍/👎 a saved outfit (rating 1 or -1). Steers later styling.",
    auth: "key",
    samplePath: "/feedback",
    sampleBody: JSON.stringify(
      { user_id: "demo", outfit_id: 1, rating: 1, comment: "loved it" },
      null,
      2,
    ),
    playground: true,
  },

  // -- API keys -------------------------------------------------------
  {
    id: "keys-create",
    group: "API keys",
    method: "POST",
    path: "/keys",
    summary: "Create a key. The plaintext key is returned exactly once.",
    auth: "master",
    samplePath: "/keys",
    sampleBody: JSON.stringify({ name: "my-laptop" }, null, 2),
    playground: false,
    notes: "Master key only - the docs key manager already does this for you.",
  },
  {
    id: "keys-list",
    group: "API keys",
    method: "GET",
    path: "/keys",
    summary: "List keys (id, name, prefix, usage timestamps - never the secret).",
    auth: "master",
    samplePath: "/keys",
    playground: false,
  },
  {
    id: "keys-revoke",
    group: "API keys",
    method: "DELETE",
    path: "/keys/{key_id}",
    summary: "Revoke a key. It stops working immediately.",
    auth: "master",
    samplePath: "/keys/REPLACE_WITH_KEY_ID",
    playground: false,
  },
];

export const GROUPS = ["System", "Wardrobe", "Profile", "Styling", "History & feedback", "API keys"];
