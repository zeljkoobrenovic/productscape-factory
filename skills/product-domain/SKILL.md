---
name: product-domain
description: "Router and index for creating and maintaining Productscape domain data and illustrations. Use for domain work without a named artifact, Productscape illustration requests, or the model, ID conventions and validate/regenerate loop. Routes illustrations to the repository's Gemini API scripts."
---

Read [workspace paths](../_references/workspace.md) when using this skill in a separate data repository.

# Product Domain (router)

Entry point for authoring and maintaining product-domain data in this repo. Use it
to orient, pick the right specialized skill, and run the shared validate→regenerate
loop. For schema, ID rules, and the cross-file reference map, read
[domain model](../_references/domain-model.md) first — every skill below depends on it.

## What this models

Product strategy modeled as structured JSON under `_config/product-domains/<group>/<domain>/`,
compiled by plain-Python generators in `_wiring/product-domains/` into a static doc
site under `docs/`. No framework, no build system. Edit JSON in `_config/**`; treat
`docs/**` as generated output.

## Pick a skill

| You want to… | Skill |
|---|---|
| Build a complete new domain from scratch | `new-product-domain` |
| Explain a domain to a newcomer, with key concepts, history, and challenges | `create-domain-tutorial` |
| Add/edit customer groups, personas, JTBD, adoption journeys, KPI pyramids, per-customer strategy, insights | `edit-customers` |
| Set domain framing, vision, cross-cutting strategy & KPIs, `start/config.json` | `set-domain-strategy` |
| Add/edit products, interfaces, deployment channels & environments | `edit-products` |
| Add/edit product bricks, layers, modules, brick/data dependencies | `edit-product-bricks` |
| Add/edit customer journeys and flows | `edit-streams` |
| Add/edit data assets, stores, classification, governance | `edit-data-assets` |
| Add/edit the competitive landscape | `edit-competition` |
| Model value/pricing metrics, selling, growth strategy, TAM/SAM/SOM and economics | `edit-value-growth` |
| Add domain illustrations, portraits, job/adoption-journey overviews or other Productscape imagery | [Productscape illustrations](../_references/illustrations.md), using the Gemini API scripts |
| Check integrity & realism / find gaps & imbalance | `audit-domain-balance` |
| Validate JSON + references and regenerate docs | `validate-domain` |

> All skills above exist. If unsure which applies, follow `_references/domain-model.md`
> plus this router, mirror the relevant toolkit schema (optionally compare `ride-sharing-marketplace` in productscape-examples), and always
> run `validate-domain` before regenerating.

## The loop (always)

For requested illustrations, read the [illustration workflow](../_references/illustrations.md)
before choosing an image tool. Use the repository's Gemini scripts unless the
user explicitly selects another provider.

1. Identify the domain and read the relevant existing JSON before changing it.
2. Make the smallest correct edit; update **every** cross-referencing file (see the
   reference map).
3. Run `validate-domain` (validator + cross-file checks).
4. Regenerate only the affected domain's docs.
5. Report what changed and what referenced files were updated.

## Scope note

The live artifact set is: start, customers (+insights), products/deployment,
product-bricks (+customer journeys, +evidence), data-assets, and competition.
An optional `business/value-growth.json` connects customer value, commercial strategy,
market opportunity and economics, authored by `edit-value-growth`.
An optional `tutorial/tutorial.json` provides a general introduction, authored by
`create-domain-tutorial`. It does not require evidence or model cross-references.
