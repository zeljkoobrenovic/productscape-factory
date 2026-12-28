# Product Domain Model — Shared Reference

Single source of truth for the structure, IDs, cross-file references, and the
validate→regenerate loop that every `edit-*` / `new-product-domain` skill relies on.
Skills link here instead of duplicating schema. Read this once per session before
editing any artifact.

## Repository shape

```
_config/product-domains/<group>/<domain>/   JSON source of truth (edit here)
_templates/<area>/                   HTML templates (presentation only)
_wiring/product-domains/             Python generators (logic; do not edit for content)
docs/<group>/<domain>/       Generated output (never hand-edit)
```

Always put domains in a group. Groups are discovered dynamically and may change;
domain IDs must remain globally unique. `_config/product-domains/start/` contains
shared navigation and is excluded from discovery. Use `_wiring/domain_paths.py`
to resolve source folders and published paths. CLI arguments use the bare domain ID; published URLs include the current group.

Pipeline is one-directional: `_config + _templates --(Python in _wiring)--> docs`.
No framework, no build system, no npm. Generators `shutil.rmtree` their target
docs folder before rebuilding, so **never** hand-edit `docs/**`, and inspect a
dirty worktree before regenerating.

## Live artifacts (the set these skills cover)

| Artifact | File(s) | Generator |
|---|---|---|
| Start / domain config | `start/config.json` | `generate-start-docs.py` |
| Customers | `customers/customers.json`, `customers/insights.json`, `customers/links.json`, `customers/relations.json` | `generate-customers-docs.py` |
| Products & deployment | `product-deployments/products.json`, `deployment.json` | `generate-products-docs.py` |
| Teams (optional) | `teams/teams.json` | shown on product and brick pages |
| Product bricks | `product-bricks/product-bricks.json` | `generate-product-bricks-docs.py` |
| Customer journeys | `product-bricks/product-stream.json` | `generate-product-bricks-docs.py` |
| Data assets | `data/data-assets.json` | `generate-product-bricks-docs.py` |
| Competition | `business/competition.json` | `generate-competition-docs.py` |
| Value & Growth (optional) | `business/value-growth.json` | `generate-value-growth-docs.py` |
| Beginner tutorial (optional, no evidence/model references required) | `tutorial/tutorial.json` | `generate-tutorial-docs.py` |
| Stress scenarios (optional) | `residuality/residuality.json` | none: validated here, shown on the Stress test page of a unified architecture |
| Domain brief | `_domain/DOMAIN.md` | (narrative, not generated) |

## Names on the site and names in the files

Two names on the site differ from the names in the JSON. Files, fields and page
addresses keep the older names so existing data and links stay valid.

| On the site | In the files | What it is |
|---|---|---|
| Customer journey | `product-stream.json`, `streams[]`, `streamsNeeded`, `streamIds` | how someone gets something done from start to finish, and the bricks that make it work |
| Adoption journey | `customerJourneyStories[]` | how a customer discovers, tries and stays with the product |

"Value streams" belong to the portfolio (EA) view and are not a Productscape term.

## ID conventions (enforced by `validate-domain-model.py --strict-ids`)

- Every `id`, `*Id`, `*Ids`, `objectId` value in `_config/**` is **lowercase**,
  matching `^[a-z0-9][a-z0-9._:-]*$`. Exceptions: `evidence-ids` values and
  `keyResultId` may contain regex/path-like characters.
- Customer / brick IDs are short stable codes (`ridu`, `drvu`, `trip`, `disp`).
  Customer journey / asset / insight IDs are hyphenated slugs
  (`rider-book-and-complete-a-reliable-trip`, `customer-profile`, `rsm-01`).
- Product-brick **module** IDs must start with `module-`.
- IDs are stable: renaming an ID breaks every cross-file reference to it.

## Cross-file reference map (the integrity that must hold)

```
customers.json
  customer.id ─────────────┬─▶ insights.json     linkedCustomers[].customerId
                           └─▶ products.json      portfolio.products[].primaryCustomers[].id
  jobsToBeDone[].id ───────┬─▶ insights.json     linkedCustomers[].jobIds[]
                           └─▶ customerJourneyStories[].linkedJobIds[]
  jtbd.steps[].streamsNeeded[].id ─▶ product-stream.json  stream id (or brick id)
  kpiPyramids ... node ids ─▶ insights.json linkedCustomers[].kpiIds[] (by ID)
  kpiPyramids ... names ───▶ productStrategy northStar/supporting (by NAME — legacy)

product-bricks.json
  brick.id ────────────────┬─▶ deployment.json     ...deployedBricks[].brickId
                           └─▶ product-stream.json brickDependencies[].targetBrickId, flows steps deps
  brick.dataDependencies[].assetId ─▶ data-assets.json  asset.id
  brick.layers[].modules[].id (module-*) ─▶ referenced by brickDependencies[].moduleId

products.json
  portfolio.products[].id ─▶ deployment.json ...deployedBricks[].usedInProducts[].productId

deployment.json
  channels[].channels[].deployedBricks[].brickId ─▶ product-bricks.json brick id

teams.json (optional)
  team.id ─────────────────┬─▶ products.json       portfolio.products[].ownerId
                           └─▶ product-bricks.json brick.ownerId
```

`ownerId`, `availableFrom` and `availableUntil` are optional on products and bricks. A team is
who decides about the item and answers for it, not everyone who works on it; name one. The dates say
when customers can first and last use the item, as `YYYY`, `YYYY-Qn` or `YYYY-MM`: use the precision
your source has. Leave them out when unknown, and for items that are simply live with no end in sight.
Never derive a team from a page about something else; mark proposed teams as proposed.

When you add or rename an entity, update **every** referencing file in the same
edit. The validator catches brick/module breakage; customer- and
asset-level references you must check by hand (see each `edit-*` skill).

`business/value-growth.json` links segments to customers, their jobs and KPI IDs,
products and competitors. Its validator resolves these references and internal
source/segment IDs. Include it when renaming entities.

## Product-brick layer model (fixed)

`PRODUCT_BRICK_LAYER_ORDER` = `ui → interfaces → worker → stateless-service → service → integration`.

Module `type` must be one of:
`web-component, mobile-component, bff, api, backoffice-interface, message-queue,
message-consumer, daemon, stateless-service, stateful-service, service, integration`.

`metadata.modulesConfig.layerTypes` / `moduleTypes` (when present) must match these
sets exactly, and each module type needs a `color`. The shared defaults live in
`_config/_shared/product-brick-model.json` (same for `brickTypes`/`brickStatuses`,
and customer journey `definitions` in `product-stream-model.json`) — domain files only declare these blocks to override
the shared model. Source of truth for the fixed sets:
`_wiring/product-domains/product_bricks_support.py`.

## Adoption journey model (fixed)

`customerJourneyStories[].stages[].stage` values are the fixed adoption lifecycle:
`Trigger → Discovery → Evaluation → Trial → Engagement → Retention` (exactly these
six, in order). An adoption journey describes how the persona adopts and stays with the
**product** — never a walkthrough of their work tasks (that belongs in JTBD steps
and customer journeys). See `edit-customers` for per-stage definitions.

## Customer relations model

`customers/relations.json` (optional per domain) declares directed customer-to-
customer relations rendered as a diagram + filterable table on the customers page:
`relationTypes[]` (standard ids `commercial`, `operational`, `financial`,
`information`) and `relations[]` with `from`/`to` = customer ids, `type`, `name`,
`description`, optional `streamIds[]` = customer journey ids. Every id must resolve;
`transport-management-and-freight-exchange` is the exemplar.

## KPI pyramid model (fixed)

`customers.json` → each persona's `kpiPyramids` holds a `customerOutcomes` and
(usually) a `businessOutcomes` pyramid. A pyramid is `top` + `branches[]`, each node
having `children[]`.

- **Shape invariant: every non-leaf node has ≥2 children; a leaf has `children: []`.
  Never exactly one child, at any level.** A `top → 1 branch → 1 child → 1 leaf` chain
  is a line, not a pyramid — the most common authoring mistake.
- **Target: 4 levels** — `top → 2 branches → 2 mid metrics each → 2 leaves each`
  (1 + 2 + 4 + 8 = 15 nodes). A 3-level `top → 2 branches → 2 leaves` is acceptable only
  when diagnostics are genuinely sparse. Don't pad with vanity metrics to hit a count.
- KPI **ids** are unique within a persona (across both pyramids). `insights.json`
  links KPIs by **id** (`linkedCustomers[].kpiIds[]` — the validator checks these
  resolve; never use the legacy name-based `kpis` field in new content). The persona's
  `productStrategy` `northStar`/`supporting` still link by NAME — every such name must exist as a node in that persona's pyramids
  (`check-kpi-pyramids.py` reports violations). The customer landing page shows
  "No KPI pyramid defined" unless BOTH pyramids are present. See `edit-customers`
  for the full schema.

## Validate and regenerate

Run from the data project root:

```sh
python3 productscapes.py validate my-domain --strict-ids
python3 productscapes.py check-kpis my-domain
python3 productscapes.py build my-domain
```

The toolkit owns the schemas under `_config/_schema/` and the generator code.
Use the project launcher to select the correct source and output directories.
See [workspace paths](workspace.md) for the repository boundary.

## Optional examples

The separate productscape-examples repository contains `maas` (product usage), `ride-sharing-marketplace` (customers, bricks, customer journeys, data, competition),
and other domains of varying maturity. Compare them when available. The toolkit's
schemas and starter establish the contracts even when no examples are cloned.

## Working principles (apply to all edits)

- Source JSON first; presentation in templates; `docs/**` is output.
- Separate sourced facts from assumptions and inference. Don't invent business
  metrics or source-backed claims. Use official URLs for competition stats.
- Reuse existing JSON schemas and `${...}` template patterns; don't invent parallel
  structures.
- Keep domain language: customers, product deployments, product bricks, customer journeys,
  data assets, competition, and evidence.
- Every entity must earn its place — a segment/brick that doesn't change a
  decision should be merged or dropped.
