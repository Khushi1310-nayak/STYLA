# Prompts (Phase 1)

One markdown file per LLM-powered agent, loaded through
`styla.prompt_library.load_prompt`:

- `trend.md` - trend discovery
- `color_body.md` - palette + silhouette guidance
- `accessories.md` - finishing touches (shoes, jewelry, makeup, hair)
- `evaluator.md` - LLM-as-judge ranking of final outfits

Every prompt must return structured JSON that maps onto the agent's output
schema.
