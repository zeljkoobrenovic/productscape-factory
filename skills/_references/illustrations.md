# Productscape illustrations

## Provider and scripts

Use the repository's Gemini API scripts in `_config/scripts/image-generation/`
for Productscape illustrations. Run them through `python3 productscapes.py images`
from the data project, or invoke the relevant script with `--project` or
`--domain-dir` when its additional options are needed. This applies to domain and
deployment overviews, portraits, jobs, adoption journeys, relationship maps, stress
scenarios, tutorials and offerings.

Do not substitute the generic imagegen skill, built-in `image_gen`, an OpenAI image
script or a custom image-generation runner unless the user explicitly chooses a
different provider. Missing credentials or an API/network failure do not authorize
a provider switch. Continue independent authoring or validation and report the
specific image-generation blocker.

The scripts derive prompts from the domain model, save assets and prompts under
the source tree, and maintain the expected media references. Use their supported
prompt/scene options when customization is needed. Read the toolkit's
`_config/scripts/image-generation/README.md` for the relevant generator's options.

## Credentials

Check `GEMINI_API_KEY` or `GOOGLE_API_KEY` in the environment. If neither is set,
check the selected data project's `.env` for those keys before reporting a missing
credential. The scripts read environment variables; they do not automatically
load `.env`. Load the relevant key into the generator process without executing
the file as shell code or printing its value. Do not copy credentials into prompts,
source data, manifests or logs. If only `GOOGLE_API_KEY` is configured, use the
direct generator's `--api-key-env GOOGLE_API_KEY` option.

## Choose the requested scope

From the data project:

```sh
# One domain illustration at the top of its home page.
python3 productscapes.py images my-domain --kind overview --dry-run
python3 productscapes.py images my-domain --kind overview
python3 productscapes.py build my-domain --sections start

# Level-1 job and journey images, without new step or stage images.
python3 productscapes.py images my-domain --kind jtbd --lightweight --dry-run
python3 productscapes.py images my-domain --kind jtbd --lightweight
python3 productscapes.py images my-domain --kind journey --lightweight
```

For `--show-prompts`, `--scene`, `--model`, or `--api-key-env`, invoke the relevant
script directly; the public CLI does not forward every generator option.

The toolkit's `run.sh <domain-folder> --lightweight` wrapper runs portraits,
job/adoption-journey overviews, relationships, stress scenarios and tutorial imagery. It
omits general KPI/product-brick icon generation. This wrapper does not produce
the domain overview; add `--kind overview` separately when requested.

The public CLI's `--lightweight` flag only reduces job/adoption-journey targets; it does
**not** exclude the `icons` kind from a default `--kind all` run. For a request
that excludes KPI/product-brick icons, use the lightweight wrapper or select
individual generators, including the dedicated customer portrait script.
Inspect the matching dry-run targets before a paid batch. Use individual
generators when the user excludes tutorials or otherwise narrows the set.

Lightweight job/adoption-journey generation preserves existing step/stage media; it does
not delete earlier artwork. Use `--overwrite` only for requested regeneration,
and preserve explicit exclusions.

## Verify and report

Inspect the returned image for correct labels, roles, connections and evidence
boundaries. Retain the script's prompt and alt-text files. A domain overview is
stored as `start/media/domain-overview.<format>` and is picked up by the start
generator automatically; do not hand-edit generated HTML to insert it.

Validate the domain, rebuild the affected sections and check that images load on
desktop and mobile. Refresh dependent pages when customer portrait references
change. Report the actual provider/script and saved paths. Keep provenance honest:
an existing image made with another tool remains attributed to that tool unless
it is actually regenerated through Gemini.
