# Productscape

Reusable skills and scripts for turning product-domain research into structured
JSON and a static website: customers, jobs to be done, strategy, products, product
bricks, customer journeys, data assets, competition, value and growth, residuality stress tests, and
beginner tutorials.

**Requires Python 3.10+ and Git.** Creating, validating, and building domains uses
only the Python standard library. No frontend framework, package installation,
or API key is required. Optional image generation uses provider APIs.

## Create your first domain

Clone the toolkit and run these commands:

```sh
git clone https://github.com/zeljkoobrenovic/productscape-factory.git
cd productscape
python3 productscapes.py new my-domain --group my-group --name "My Domain"
python3 productscapes.py validate my-domain --strict-ids
python3 productscapes.py build my-domain
python3 -m http.server 8000 --directory docs
```

Open <http://localhost:8000/>. `new` creates the complete folder structure with
empty, valid collections. It does **not** invent or research a domain. To populate
it, give your coding assistant a request such as:

```text
Use skills/new-product-domain/SKILL.md to model the product domain for <target>.
Use these official sources: <source links>.
Author _config/product-domains/my-group/my-domain/ in this project.
Validate the model and build its website.
```

The [new-domain skill](skills/new-product-domain/SKILL.md) supplies the authoring
workflow; its [input prompt](skills/new-product-domain/NEW-DOMAIN-PROMPT.md) captures
research scope. A fresh clone includes schemas and a starter, so it does not depend
on existing example domains. Research and authoring can also be done manually.

## Keep domain data in another repository

Run from the toolkit root:

```sh
python3 productscapes.py new my-domain --group my-group --project ../my-landscape
cd ../my-landscape
python3 productscapes.py validate my-domain --strict-ids
python3 productscapes.py build my-domain
```

The new project gets its own source tree, a thin `productscapes.py` launcher,
`productscapes.json`, and agent instructions. The JSON records the toolkit path
relative to that project and its current commit. Initialize Git in the data
project if you want a separate repository. Scripts and templates stay in the toolkit.

[productscape-examples](https://github.com/zeljkoobrenovic/productscape-examples) uses this same interface for the existing example domains.
Clone both repositories beside each other and check out the toolkit commit named
by the examples' `productscapes.json` before building.

## Commands

Run commands from the data project root, or use `--project PATH` from the toolkit.
For builds, a domain folder path also selects its data project automatically.

| Command | Purpose |
| --- | --- |
| `new ID --group GROUP` | Create an empty source scaffold; refuses duplicate IDs |
| `list` | Discover registered domains and groups |
| `info` | Locate the toolkit, data project, schemas, and skills |
| `validate ID --strict-ids` | Validate JSON, schemas, IDs, and modeled references |
| `validate --all` | Check all registered domains |
| `check-kpis ID` | Check KPI pyramid structure and metric references |
| `build ID` | Generate all pages for one domain |
| `build --domain-dir PATH --output-dir PATH` | Build a domain folder into an explicit site output root |
| `build --all` | Generate all registered domains and a site catalog |
| `build ID --sections customers competition` | Rebuild selected sections |
| `skills --target .agents/skills` | Copy portable authoring/review skills into the project |
| `skills --target .claude/skills` | Copy the same skills into another agent's skill directory |
| `images ID --dry-run --lightweight` | Inspect optional image-generation scope |
| `images ID --kind tutorial` | Generate tutorial concepts and configured overview illustrations |
| `images ID --kind offerings` | Generate one illustration per Value & Growth offering |
| `images ID --kind overview` | Generate the domain overview picture for the start page |
| `images ID --kind deployments` | Generate the products-to-channels deployment map for the products page |

The CLI builds a domain in this order: start, customers, products, product bricks
(including customer journeys and data), competition, value-growth, residuality, tutorial. It also renders
the evidence explorer and optional project start packages. Output goes under
`docs/<group>/<domain-id>/`, with a catalog at `docs/index.html`. When the project
has an `overview` start package, `docs/index.html` redirects to
`start-packages/overview/index.html` and the catalog moves to `docs/overview.html`.
Start package logos are shown in grayscale; set `"grayscaleLogos": false` in the
package's `apps.json` `config` to show them in colour. An app may set `"country"`
to an ISO 3166-1 alpha-2 code (`"nl"`), an object `{"code": "nl", "label": "Headquarters,
Haarlem"}` whose label explains the location in the flag's tooltip, or a list of either;
its card then shows the flags, loaded from `config.flagsBaseUrl` (default
`https://zeljkoobrenovic.github.io/sokrates-media/flags/1x1/`).

Builds replace the selected generated folders. Keep authored changes in source
JSON and templates. Missing required files or invalid JSON stop a build before
generation starts. Generator failures are reported with a nonzero exit status;
full builds continue with other generators and domains.

## Skills and repository boundaries

For authoring and review, start with
[product-domain](skills/product-domain/SKILL.md) for routing or
[new-product-domain](skills/new-product-domain/SKILL.md) for complete authoring.
The [model reference](skills/_references/domain-model.md) explains shapes and links.

Use [create-domain-tutorial](skills/create-domain-tutorial/SKILL.md) to introduce a
domain to someone from another field. It teaches the people, key concepts, brief
history, everyday workflow, economics, and challenges in plain language. The
source is `tutorial/tutorial.json`; `_templates/tutorial/` renders a reading page
with contents navigation and revealable answers. Tutorials do not require an
evidence model. New scaffolds contain an empty draft; older domains can omit the
file. Rebuild one with `python3 productscapes.py build my-domain --sections tutorial start`.

Use [edit-value-growth](skills/edit-value-growth/SKILL.md) for value and pricing
metrics, selling motions, growth positioning, activation, market opportunity and
unit economics. Optional `business/value-growth.json` renders through
`_templates/value-growth/` into the Business → Value & Growth page. It links to
customers, jobs, KPIs, products and competitors, labels evidence and assumptions,
and includes an editable TAM/SAM/SOM scenario calculator. Six tabs organize value,
selling, activation, market opportunity, economics and sources. The page uses the
shared tab component, a white background, the standard domain header, and spacious
cards. See the [rendering guide](_wiring/product-domains/README.md#value--growth-rendering)
for layout ownership and navigation behavior. Rebuild it with
`python3 productscapes.py build my-domain --sections value-growth start`.

Activation can also compare freemium, free trials, sandboxes, paid pilots and
usage-priced entry. Optional entry-model definitions and provider examples pair
with each offering's fit, limits, paid trigger and conversion measure.

Canonical skills live in `skills/`. Install copies only if your agent needs a
particular discovery directory; `skills --update` refreshes those copies.
The scripts remain in the toolkit. Installed skills explain how to locate toolkit
resources and use the data project's launcher.

| Toolkit owns | Data project owns |
| --- | --- |
| `skills/`, `_wiring/`, `_templates/` | `_config/product-domains/<group>/<id>/` |
| `_config/_schema/`, `_config/_shared/` | Optional `_config/start-packages/` |
| Default domain navigation | Optional `_config/product-domains/start/apps.json` override |
| `_config/scripts/image-generation/` | Optional `_evidence/database/evidence-files/` and `_evidence/icons/` |
| `project-template/` | Generated `docs/` |

Groups are discovered from disk; domain IDs must be lowercase and unique across
groups. The root `start/` folder contains navigation and is not a domain.
The evidence explorer reads project fragment JSON files, or an existing aggregate
at `_evidence/database/all-evidence.json`. With no evidence it renders an empty
explorer. Building the site does not run external evidence collectors.

## Reproducible toolkit selection

`productscapes.json` pins the toolkit commit. The project launcher refuses a different
commit. `PRODUCTSCAPES_HOME` changes the checkout path, preserving the pin check.
For intentional toolkit development, set `PRODUCTSCAPES_ALLOW_UNPINNED=1`.
After verifying an upgrade, update the project's recorded revision to the new
toolkit commit. Pin checks compare Git HEAD; use a clean toolkit checkout for a
reproducible build. Generated pages also include the build date.

Domain page generators accept `--domain-dir PATH`, or a domain ID with
`--project PATH`. The `build` command and domain generators also accept `--output-dir`,
`--templates-dir`, `--navigation-file`, and `--shared-config-dir`; relative paths
are resolved from the caller's working directory. See the
[domain generator commands](_wiring/product-domains/README.md) for complete
examples and metadata overrides.

## Optional images

The `images` command uses the included Gemini generators. Run `--dry-run` first
when scope or cost is uncertain. Credentials are needed only for actual generation;
see the [image generator documentation](_config/scripts/image-generation/README.md)
for providers and options. `--lightweight` limits JTBD and adoption journey imagery to
overviews. Images and media references are written to the selected data project;
run `build` afterward to include them in the website.

For tutorial illustrations, use `--kind tutorial`. The generator reads concept
definitions, configured participant and walkthrough overviews, and optional
`illustrationPrompt` directions, saves images beside
`tutorial/tutorial.json`, and adds media entries with alt text and captions.
The tutorial page shows each illustration and opens the full image in a new tab.

For a one-picture summary of a domain, use `--kind overview`. The generator draws
a context map from the domain's own model: customer groups, competitors, and
external systems outside; products, product brick groups, shared data, and
delivery channels inside. It saves `start/media/domain-overview.png` with its
prompt and alt text, and the start page shows it under the domain description.

For a picture of how products map onto deployment channels, use `--kind deployments`.
It draws the products as a row of cards, the bricks they share, and the channel
groups as lanes with their channels; it deliberately draws no product-to-lane links,
which the page's heatmap and matrix show exactly. It saves `product-deployments/media/deployment-overview.png` (JPEG on macOS)
with its prompt and alt text; the products page shows it at the top of its Overview tab.

## Verify the toolkit

```sh
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s _wiring -p test_domain_paths.py -v
python3 -m unittest discover -s _config/scripts/image-generation -p "test_*.py" -v
python3 skills/scripts/validate-skills.py
```

Core commands and tests use Python. Optional shell wrappers and their regression
tests require a POSIX shell. Serve or publish the generated `docs/` directory as
static files. Generated output and installed skill copies are ignored by Git.

MIT licensed; see [LICENSE](LICENSE).
