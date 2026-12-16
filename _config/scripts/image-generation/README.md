# Product Domain Image Generation

This folder contains source-first scripts that scan product-domain models, generate supporting imagery, save files beside the relevant source JSON, and update media references when needed.

Use these Gemini API scripts for Productscape illustration requests. The OpenAI
JTBD alternative and generic image-generation tools are opt-in only when the user
explicitly selects a different provider. The shared authoring guidance is in
`skills/_references/illustrations.md`. If environment keys are unset, check the
selected data project's `.env`; load the needed key into the script process
without printing it. These scripts do not load `.env` automatically.

Sources live in `_config/product-domains/<group>/<domain-id>/`. All image scripts discover groups through `_wiring/domain_paths.py`; group names can change without script edits. Python scripts take the bare domain ID with `--domain`, for example `--domain ride-sharing-marketplace`. The `run.sh` wrapper takes a path to the domain folder and selects its data project automatically. Domain IDs must be unique across groups. The shared root-level `start/` folder is excluded from discovery.

## What It Does

- finds every `_config/product-domains/<group>/<domain-id>/customers/customers.json`
- reads every customer plus:
  - `jobsToBeDone` and their steps
  - `customerJourneyStories` and their stages
- builds a better image prompt from:
  - customer name and description
  - JTBD name, outcome, description, and capability mappings
  - journey summary, linked jobs, and stage narratives
  - the style cues from `_config/scripts/image-generation/jtbd-cartoon-prompt.txt` or `_config/scripts/image-generation/customer-journeys.md`
- calls either the OpenAI Images API or the Gemini Nano Banana image API for JTBD images, and the Gemini Nano Banana image API for journey images
- writes image files into `customers/media/`
- patches `media` entries in JSON if missing or stale
- supports `--lightweight` JTBD and journey runs that create only job/journey overviews, without creating step/stage targets or media references
- generates one rich, square customer-role portrait per customer in the same colored cartoon style as the customer-relations overview, saves it in `customers/icons/`, and updates the existing `icon` field
- generates one Gemini Nano Banana illustration for every residuality stressor, writes it into `residuality/media/`, and patches the stressor's `media` entry
- illustrates tutorial concepts, the introduction, participant maps, and walkthrough overviews; saves images and prompts in `tutorial/media/` and updates their `media` entries in `tutorial/tutorial.json`
- illustrates each Value & Growth offering; saves images and prompts in `business/media/` and links one `image` per segment in `business/value-growth.json`
- draws one high-level overview of each domain (its products and building blocks inside, its customers, external systems, and competitors outside) and saves it with its prompt and alt text in `start/media/`
- draws one deployment map per domain (products, shared bricks, channel-group lanes with their channels; no product-specific links) and saves it with its prompt and alt text in `product-deployments/media/`

## Requirements

- Python 3.10+
- `OPENAI_API_KEY` for the OpenAI Images API script
- `GEMINI_API_KEY` or `GOOGLE_API_KEY` for the Gemini Nano Banana script
- outbound network access when you actually run the script

The API scripts use only Python's standard library. The general missing-domain-icon generator also needs `ffmpeg` and `ffprobe` for monochrome icon post-processing. The dedicated customer portrait generator preserves the returned image directly and does not need those tools.

## Usage

### Offering illustrations

Generate one image for each `segments[]` entry in `business/value-growth.json`:

```sh
python3 productscapes.py images my-domain --kind offerings --dry-run
python3 productscapes.py images my-domain --kind offerings
python3 productscapes.py build my-domain --sections value-growth
```

The script uses `GEMINI_API_KEY` and the existing Gemini client. Its defaults are
`gemini-3-pro-image-preview`, `16:9`, and `2K`. Prompts combine the offering's
roles, outcome, value unit, pricing unit, charging model and proof of value with
an optional `illustrationPrompt`. Four illustrated panels explain what the customer
gets, what the provider meters, how fees combine and how a buyer can test the
benefit. Counters, invoice components and comparison worksheets carry the detail;
small adult cartoon characters, navy outlines and teal accents match the domain.
Prompts distinguish alternative plans from additive charges, customer funds from
provider fees, and measurement plans from proven results. Operational workflows
belong in job, journey or tutorial images.

For a selected offering, or to preview its full prompt, run the script directly
from the toolkit checkout:

```sh
python3 _config/scripts/image-generation/generate_offering_images_gemini_nanobanana_api.py \
  --project ../productscape-examples --domain payments-and-revenue-infrastructure \
  --offering online-checkout --dry-run --show-prompts
```

Use `--limit 1` to generate one new image, `--overwrite` to regenerate selected
images, and `--json-only` to link existing files without API calls. Existing images
are reused by default, including those in another supported format. An offering's
`image.src` and reviewed `image.alt` are preserved when reusing its illustration.
Stable filenames are `media/offering-<segment-id>.<format>`; PNG, JPEG and WebP
responses keep their actual format. Exact prompts are saved as `.prompt.txt`.
Each successful image is linked immediately, so interrupted runs can resume.
Review the generated scene and alt text before publishing.

After changing prompts, rerun with `--overwrite`; a normal run reuses existing
images even when their prompts have changed. The public CLI also accepts this flag:

```sh
python3 productscapes.py images my-domain --kind offerings --overwrite
python3 productscapes.py build my-domain --sections value-growth
```

For finer control, the direct script accepts `--image-size 4K`. Displayed offering
images are capped at 1,000 px and shrink to fit smaller cards. They open at original
resolution in a new tab; the display limit does not resize the image files.

Only referenced images are copied into the Value & Growth page. Builds never
call the API. Domains without offerings are skipped. `--dry-run` writes nothing
and needs no key. Offering runs leave customer job and journey images untouched;
their existing `--kind jtbd` and `--kind journey` commands remain available.

### Tutorial illustrations

From a data project, preview and generate with its launcher:

```sh
python3 productscapes.py images my-domain --kind tutorial --dry-run
python3 productscapes.py images my-domain --kind tutorial
python3 productscapes.py build my-domain --sections tutorial
```

The direct script accepts `--domain-dir`, `--project`, or the usual `--domain` ID.
For example, from the toolkit checkout:

```sh
python3 _config/scripts/image-generation/generate_tutorial_images_gemini_nanobanana_api.py \
  --domain-dir ../productscape-examples/_config/product-domains/vortexcp/venture-capital-and-private-equity \
  --dry-run --show-prompts
python3 _config/scripts/image-generation/generate_tutorial_images_gemini_nanobanana_api.py \
  --domain-dir ../productscape-examples/_config/product-domains/vortexcp/venture-capital-and-private-equity \
  --limit 1
```

Concepts use one illustration per `concepts` entry. Prompts use
the tutorial's audience and scope plus each concept's definition, example, and
reason it matters. An optional `illustrationPrompt` specifies the teaching scene
and exact short labels; shared guidance supplies a consistent adult educational
style. `--concept` selects an exact term or a key printed by `--dry-run`.

Introduction pictures, participant maps and walkthrough overviews are optional.
Configure an introduction picture directly in `introduction`, a map in
`participantsOverview` and a walkthrough image directly in `walkthrough`, using
the same `illustrationPrompt` and `media` fields as concepts. Default runs include
concepts and overviews already configured with a prompt or media. An ordinary
tutorial does not automatically gain overview images just because it has people
and steps. `--concept` always limits work to that concept.

Use `--section introduction`, `--section participants` or `--section walkthrough` to generate one overview,
including from prose without a custom prompt. `--section concepts` limits work to
concepts; `--section all` is the default. For example:

```sh
python3 _config/scripts/image-generation/generate_tutorial_images_gemini_nanobanana_api.py \
  --project ../productscape-examples --domain venture-capital-and-private-equity \
  --section walkthrough --image-size 2K
```

Overview prompts draw from the authored introduction, roles or complete walkthrough, including
its complications and outcome. Their stable filenames and generated media IDs
are `introduction-overview`, `participants-overview` and `walkthrough-overview`. A participant map's
container is added only after an image exists. Existing section prose and other
images are preserved, including when a run is limited or interrupted.

The default model matches the existing Gemini scripts (`gemini-3-pro-image-preview`),
with landscape `16:9` images at `1K`. Use `--model`, `--aspect-ratio`, and
`--image-size` to change these. Supply credentials through `GEMINI_API_KEY`, or
select `--api-key-env GOOGLE_API_KEY`. API requests follow Google's
[Gemini image-generation documentation](https://ai.google.dev/gemini-api/docs/generate-content/gemini-3).

Files use `media/concept-<term-slug>.<format>`; reordering concepts does not change
filenames. PNG, JPEG, and WebP responses retain their actual format. Review the
images, their labels, and the JSON alt text/captions before publishing. The exact
prompt is saved alongside each successful image as `.prompt.txt`; only referenced
images are copied to the generated site.

Existing images are reused by default; `--overwrite` regenerates selected images.
`--limit` bounds new API images across the entire selected scope. `--json-only`
links existing files without calling Gemini. `--dry-run` writes nothing and needs
no credentials. Empty or absent tutorials are skipped, including in `--kind all`
and `run.sh`. Each successful image is linked immediately, so a failed run can be
resumed. The script updates its own media entry and preserves other illustrations
and reviewed captions. Concurrent tutorial edits stop the
JSON update instead of replacing newer prose.

Builds need no credentials. The tutorial renderer validates local image paths,
copies them from the source media folder, and adds an accessible image link that
opens the full image in a new tab. Do not edit generated HTML to add illustrations.

### Deployment map picture

One picture per domain for the top of the Product Deployments overview: which
products run in which channel groups, and which products share building blocks.

```sh
python3 productscapes.py images my-domain --kind deployments --dry-run
python3 _config/scripts/image-generation/generate_deployment_overview_image_gemini_nanobanana_api.py \
  --project ../productscape-examples --domain my-domain --dry-run --show-prompts
python3 productscapes.py images my-domain --kind deployments
python3 productscapes.py build my-domain --sections products
```

The prompt is built from `product-deployments/products.json` and `deployment.json`:

| Where in the picture | Source |
| --- | --- |
| Top: product cards | products, in authored order (capped by deployment footprint) |
| Middle: one row of bricks | bricks every deployed product uses; otherwise the most shared bricks |
| Bottom: lanes with channel tiles | channel groups and their largest sub-channels, in authored order |
| One broad band | products row to lanes: "deployed onto these platforms" |
| Dashed product cards | products with no deployed bricks |

The picture shows structure only. It never ties a product to a lane, channel, or
brick: in test runs image models repeatedly misplaced individual product-to-lane
lines and brackets, drawing connections that do not exist. The page's footprint
heatmap and brick matrix carry the exact links, and the alt text lists which
product runs in which lane.

`LIMITS` in the script caps the labels (9 products, 4 groups, 3 channels per group
and 8 in total, 3 shared bricks); long names keep their head phrase ("B2B Customer
Accounts and Self-Service Portal" becomes "B2B Customer Accounts"). `--scene`
replaces the composition directions while keeping the labels.

Output: `product-deployments/media/deployment-overview.jpg` (or the returned format
without `sips`), `deployment-overview.prompt.txt`, and `deployment-overview.alt.txt`.
Existing images are reused; `--overwrite` regenerates. Domains without products
deployed to channels are skipped. The products build copies the image into the site
and shows it, with its alt text, above the deployment footprint; the footprint,
matrix, and insights remain the exact data.

### Domain overview picture

One picture per domain for the top of its start page: what the domain is about,
the interfaces to the external world, and the key internal elements.

```sh
python3 productscapes.py images my-domain --kind overview --dry-run
python3 _config/scripts/image-generation/generate_domain_overview_image_gemini_nanobanana_api.py \
  --project ../productscape-examples --domain my-domain --dry-run --show-prompts
python3 productscapes.py images my-domain --kind overview
python3 productscapes.py build my-domain --sections start
```

The prompt is built from the model, with no extra authoring:

| Where in the picture | Source |
| --- | --- |
| Left, outside: customer groups | `customers/customers.json` groups, largest first |
| Center: products | `product-deployments/products.json`, with first-sentence descriptions as background |
| Center: building blocks | root groups of `product-bricks/product-bricks.json`, largest first |
| Center, bottom: shared data | `data/data-assets.json` root groups (one label) |
| Boundary base: delivery channels | `product-deployments/deployment.json` channel groups |
| Right, outside: external systems | brick `externalSystems…` entries grouped by `type` (customer devices skipped) |
| Bottom right, apart: competitors | `business/competition.json`, leaders first |

Image models garble crowded text, so each kind is capped (`LIMITS` in the script:
4 customer groups, 5 products, 4 brick groups, 3 channel groups, 5 external-system
types, 3 competitors), and labels drop parentheticals. Only those labels and the
domain name are requested as text; everything else is background for the model.
`--scene` replaces the composition directions while keeping the labels.

Output: `start/media/domain-overview.jpg` (or the returned format without `sips`),
`domain-overview.prompt.txt`, and `domain-overview.alt.txt`. Existing images are
reused; `--overwrite` regenerates. The default size is `2K` for legible labels.
On macOS the saved image is converted with `sips` to a JPEG at most 1600 px wide
(about 0.5 MB instead of 2–3 MB); `--max-width 0` keeps the provider's original.
Domains without products or bricks are skipped. Rebuild the `start` section to
show the image; clicking it opens the full size.

### Other domain images

For a separate data repository, prefer its launcher:

```sh
python3 productscapes.py images my-domain --dry-run --lightweight
```

For the direct Python commands below, run from the toolkit root and set
`PRODUCTSCAPES_PROJECT` to the absolute path of your data repository. Named example
domains are available in productscape-examples; substitute your own domain ID.


From the repository root:

Rich customer icons via Gemini Nano Banana API:

```bash
export GEMINI_API_KEY=...
python3 _config/scripts/image-generation/generate_customer_icons_gemini_nanobanana_api.py --domain ride-sharing-marketplace --dry-run
python3 _config/scripts/image-generation/generate_customer_icons_gemini_nanobanana_api.py --domain ride-sharing-marketplace --limit 2
python3 _config/scripts/image-generation/generate_customer_icons_gemini_nanobanana_api.py --domain ride-sharing-marketplace --customer drvu
python3 _config/scripts/image-generation/generate_customer_icons_gemini_nanobanana_api.py --domain ride-sharing-marketplace --overwrite
python3 _config/scripts/image-generation/generate_customer_icons_gemini_nanobanana_api.py --domain ride-sharing-marketplace --json-only
```

Each portrait uses the domain and customer descriptions, customer group, priorities, jobs, and any customer relations to depict a recognizable role with clothing, props, and a compact setting. The composition is square, with friendly characters, crisp outlines, blue/teal/green/orange accents, generous margins, and no text. It matches the character style described by the relations generator; it does not extract characters from an existing relations image.

Files are named `customers/icons/customer-<customer-id>-portrait.<format>` (PNG, JPEG, or WebP as returned by Gemini). This gives customers distinct images even when they previously shared `customer.png`. Existing line-art files are preserved, and the customer's `icon` switches to the portrait filename only after a nonempty image exists. The existing page templates and docs generator already support these icon references.

The default run creates missing portraits and upgrades legacy icon references. `--skip-existing` refers to the new portrait files, so an existing legacy icon does not prevent an upgrade. `--overwrite` regenerates portraits; `--json-only` links portraits already on disk without creating references to missing files. `--limit` caps API calls across all selected domains. `--customer` selects one customer id, normally together with `--domain`.

JTBD images via OpenAI Images API:

```bash
export OPENAI_API_KEY=...
python3 _config/scripts/image-generation/generate_jtbd_images_openai_images_api.py --dry-run
python3 _config/scripts/image-generation/generate_jtbd_images_openai_images_api.py --domain food-and-nutrition-product-platform --lightweight
python3 _config/scripts/image-generation/generate_jtbd_images_openai_images_api.py --domain food-and-nutrition-product-platform --limit 4
python3 _config/scripts/image-generation/generate_jtbd_images_openai_images_api.py --domain food-and-nutrition-product-platform --overwrite
```

JTBD images via Gemini Nano Banana API:

```bash
export GEMINI_API_KEY=...
python3 _config/scripts/image-generation/generate_jtbd_images_gemini_nanobanana_api.py --dry-run
python3 _config/scripts/image-generation/generate_jtbd_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --lightweight
python3 _config/scripts/image-generation/generate_jtbd_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --limit 4
python3 _config/scripts/image-generation/generate_jtbd_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --overwrite
```

Customer journey images via Gemini Nano Banana API:

```bash
export GEMINI_API_KEY=...
python3 _config/scripts/image-generation/generate_journey_images_gemini_nanobanana_api.py --dry-run
python3 _config/scripts/image-generation/generate_journey_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --lightweight
python3 _config/scripts/image-generation/generate_journey_images_gemini_nanobanana_api.py --domain bike-mobility --json-only
python3 _config/scripts/image-generation/generate_journey_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --limit 4
python3 _config/scripts/image-generation/generate_journey_images_gemini_nanobanana_api.py --domain food-and-nutrition-product-platform --overwrite
```

Run the image generators for a domain folder, using lightweight JTBD and journey generation:

```bash
bash _config/scripts/image-generation/run.sh \
  ../productscape-examples/_config/product-domains/vortexcp/solvari-home-improvement-marketplace \
  --lightweight
```

The folder can be an absolute path or a path relative to the directory where you run the command. It must identify `<project>/_config/product-domains/<group>/<domain-id>/`. The wrapper derives `PRODUCTSCAPES_PROJECT` from that folder, overriding any inherited value, so it works from another directory without a separate project setting. Missing folders and paths outside this layout are rejected before any generator runs.

The wrapper runs customer portraits first, then JTBD, journeys, relations, and residuality images. Full runs also generate the remaining domain icons. Lightweight mode still includes one portrait per customer. The general `generate_missing_domain_icons_gemini_nanobanana_api.py` script delegates customer work to the same portrait generator when run directly; the wrapper passes `--skip-customer-icons` to avoid repeating that work. KPI, start-page, brick, and capability icons retain their existing monochrome style.

Residuality stressor images via Gemini Nano Banana API:

```bash
export GEMINI_API_KEY=...
python3 _config/scripts/image-generation/generate_residuality_images_gemini_nanobanana_api.py --dry-run
python3 _config/scripts/image-generation/generate_residuality_images_gemini_nanobanana_api.py --domain ride-sharing-marketplace --limit 2
python3 _config/scripts/image-generation/generate_residuality_images_gemini_nanobanana_api.py --domain ride-sharing-marketplace --overwrite
```

Useful flags:

- `--domain <id>` limits work to one domain
- `--limit N` caps the number of generated images
- `--skip-existing` avoids regenerating files already on disk
- `--overwrite` regenerates image files even if they already exist
- `--json-only` updates missing `media` references without calling the API
- `--lightweight` makes the JTBD and journey generators create only job/journey overview images; it skips individual JTBD steps and journey stages and does not add media references for them
- `--dry-run` prints planned actions only
- `--model` defaults to `gpt-image-1.5` for OpenAI and `gemini-3-pro-image-preview` for Gemini
- `--api-key-env` on the Gemini script lets you switch between `GEMINI_API_KEY` and `GOOGLE_API_KEY`
- `generate_journey_images_gemini_nanobanana_api.py` creates:
  - one image for each `customerJourneyStories[]`
  - one image for each `customerJourneyStories[].stages[]`
- `generate_jtbd_images_*` creates:
  - one image for each `jobsToBeDone[]`
  - one image for each `jobsToBeDone[].steps[]`
- `generate_customer_relations_images_gemini_nanobanana_api.py` creates:
  - one relationship-map illustration per domain from `customers/relations.json`
    (saved as `customers/media/relations-overview.png`, referenced via a top-level
    `media` entry in `relations.json` and shown at the top of the Relations tab;
    the reference is only written once the image exists)
- `generate_customer_icons_gemini_nanobanana_api.py` creates:
  - one square role illustration per customer, referenced through `customer.icon`
  - files in `customers/icons/`, preserving colors, filled whites, and margins
  - no customer `media` entries or changes to JTBD/journey media
- `generate_residuality_images_gemini_nanobanana_api.py` creates:
  - one landscape illustration per `stressors[]` item
  - files named `residuality/media/stressor-<stressor-id>.<format>` using the image format returned by Gemini
  - an image `media` entry on each generated stressor for the residuality page

## Notes

- Image scripts update only their source JSON files. They do not regenerate `docs/`.
- Existing non-image media entries are preserved.
- Lightweight runs preserve any existing step/stage images and media references; omitting `--lightweight` retains full overview plus detail generation.
- Existing user changes elsewhere in the worktree are untouched.
- A safe first run is `--dry-run` or `--json-only` on one domain before doing full image generation.
- Customer portrait generation retries transient failures (including HTTP 429), saves each completed icon reference before moving to the next customer, and recognizes existing portraits in every supported image format.

## Offline Verification

The customer portrait checks use temporary domain fixtures and simulated API responses; they do not generate paid images or edit product-domain data:

```bash
python3 -B -m unittest discover -s _config/scripts/image-generation -p 'test_*.py'
```
