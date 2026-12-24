import type { Metadata } from "next";

import { CodeBlock } from "@/components/docs/CodeBlock";

export const metadata: Metadata = {
  title: "Data model - STYLA",
  description:
    "The objects the STYLA API moves around: wardrobe items, user profile, outfit records and feedback.",
};

export default function DataModelPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Reference</p>
        <h1 className="display docpage__title">
          Data model<span>.</span>
        </h1>
        <p className="docpage__lead">
          Five plain objects move through the API. Knowing them makes every response
          readable - especially <code>items</code> inside an outfit.
        </p>
      </header>

      <div className="prose">
        <h2 id="wardrobe-item">WardrobeItem</h2>
        <p>One piece of clothing or an accessory, owned by a user.</p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>id</code></td><td>string</td><td>8-char hex, generated if you don&apos;t send one</td></tr>
            <tr><td><code>label</code></td><td>string</td><td>Human name, e.g. &quot;White T-shirt&quot;</td></tr>
            <tr><td><code>category</code></td><td>enum</td><td><code>top</code>, <code>bottom</code>, <code>outer</code>, <code>onepiece</code>, <code>shoes</code>, <code>accessory</code></td></tr>
            <tr><td><code>color</code></td><td>string</td><td>Free-form color name, lowercase by convention</td></tr>
            <tr><td><code>season_tags</code></td><td>string[]</td><td><code>spring</code>, <code>summer</code>, <code>fall</code>, <code>winter</code>, <code>all</code></td></tr>
            <tr><td><code>formality</code></td><td>integer</td><td>1 (casual) to 5 (formal)</td></tr>
            <tr><td><code>image_path</code></td><td>string | null</td><td>Image name served at <code>/media/&lt;name&gt;</code></td></tr>
          </tbody>
        </table>
        <CodeBlock
          language="json"
          code={`{
  "id": "ff97a436",
  "label": "Silk Scarf",
  "category": "accessory",
  "color": "gold",
  "season_tags": ["all"],
  "formality": 2,
  "image_path": null
}`}
        />

        <h2 id="user-profile">User profile</h2>
        <p>
          Users are identified by a plain string you choose - there is no signup. The
          profile stores style memory across requests.
        </p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>user_id</code></td><td>string</td><td>Your identifier, e.g. &quot;demo&quot;</td></tr>
            <tr><td><code>preferred_colors</code></td><td>string[]</td><td>Fed to the color agent</td></tr>
            <tr><td><code>disliked_items</code></td><td>string[]</td><td>Avoid these</td></tr>
            <tr><td><code>body_shape</code></td><td>string | null</td><td>Used for silhouette advice, never for body criticism</td></tr>
            <tr><td><code>wardrobe</code></td><td>WardrobeItem[]</td><td>Loaded with the profile</td></tr>
            <tr><td><code>past_outfits</code></td><td>object[]</td><td>Outfit records generated this session</td></tr>
          </tbody>
        </table>

        <h2 id="outfit-record">Outfit record</h2>
        <p>
          What <code>POST /stylize</code> returns and what{" "}
          <code>GET /users/&#123;user_id&#125;/history</code> lists later.
        </p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>outfit_id</code></td><td>integer</td><td>Saved id - use it for feedback</td></tr>
            <tr><td><code>event_type</code></td><td>string</td><td>The occasion you asked for</td></tr>
            <tr><td><code>temp_c</code></td><td>number</td><td>Temperature used (live or manual)</td></tr>
            <tr><td><code>created_at</code></td><td>timestamp</td><td>ISO-8601 UTC</td></tr>
            <tr><td><code>candidates</code></td><td>OutfitCandidate[]</td><td>The ranked looks</td></tr>
            <tr><td><code>evaluation</code></td><td>object</td><td><code>ranked</code>, <code>winner</code>, <code>confidence</code>, <code>source</code> (<code>llm</code> or <code>heuristic</code>)</td></tr>
          </tbody>
        </table>

        <h2 id="outfit-candidate">OutfitCandidate</h2>
        <p>
          One look. This is where <code>items</code> appears - it is a list of{" "}
          <strong>wardrobe ids</strong>, so <code>{`"items": ["i1", "i2"]`}</code> means
          &quot;this look uses the wardrobe items with ids i1 and i2&quot;. Join them with
          the wardrobe to get labels, colors and photos.
        </p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>desc</code></td><td>string</td><td>Comma-separated item labels</td></tr>
            <tr><td><code>score</code></td><td>number</td><td>Relative ranking signal - can be negative, it is not a 0-10 quality score</td></tr>
            <tr><td><code>items</code></td><td>string[]</td><td>Wardrobe ids, same order as <code>desc</code></td></tr>
            <tr><td><code>accessory_suggestion</code></td><td>string</td><td>Shoes, bag, jewelry</td></tr>
            <tr><td><code>makeup</code> / <code>hair</code></td><td>string</td><td>Optional, present when the LLM agent ran</td></tr>
            <tr><td><code>rationale</code></td><td>string</td><td>Why the look works, one line</td></tr>
          </tbody>
        </table>
        <CodeBlock
          language="json"
          code={`{
  "desc": "White T-shirt, Blue Jeans, Black Watch",
  "score": 8.14,
  "items": ["i1", "i2", "i7"],
  "accessory_suggestion": "White sneakers + a black crossbody bag",
  "makeup": "Soft tinted balm",
  "hair": "Low ponytail",
  "rationale": "Keeps the tailored blazer relaxed and practical."
}`}
        />

        <h2 id="feedback">Feedback</h2>
        <p>
          A 👍 (1) or 👎 (-1) attached to a saved outfit. Later styling runs read the
          recent feedback and steer toward what you liked.
        </p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>feedback_id</code></td><td>integer</td><td>Returned by <code>POST /feedback</code></td></tr>
            <tr><td><code>outfit_id</code></td><td>integer</td><td>Must belong to the same user</td></tr>
            <tr><td><code>rating</code></td><td>1 | -1</td><td>Like or dislike</td></tr>
            <tr><td><code>comment</code></td><td>string</td><td>Optional free text</td></tr>
            <tr><td><code>created_at</code></td><td>timestamp</td><td>ISO-8601 UTC</td></tr>
          </tbody>
        </table>

        <h2 id="api-key">API key</h2>
        <p>
          Metadata only - the secret is stored as a SHA-256 hash and never returned again.
        </p>
        <table>
          <thead>
            <tr>
              <th>Field</th>
              <th>Type</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>id</code></td><td>string</td><td>Used to revoke it</td></tr>
            <tr><td><code>name</code></td><td>string</td><td>Your label, e.g. &quot;docs playground&quot;</td></tr>
            <tr><td><code>prefix</code></td><td>string</td><td>First 12 chars, shown in the UI</td></tr>
            <tr><td><code>user_id</code></td><td>string | null</td><td>Owner binding set at creation; null means no user access</td></tr>
            <tr><td><code>created_at</code> / <code>last_used_at</code></td><td>timestamp</td><td>Usage tracking</td></tr>
          </tbody>
        </table>
      </div>
    </article>
  );
}
