---
name: edit-streams
description: "Create or edit customer journeys for a product domain: outcome-based customer journeys, their outcomes, brick dependencies, and end-to-end flows with steps, key facts, pain points, and step-level dependencies in _config/product-domains/group/domain/product-bricks/product-stream.json. Use when adding a customer journey, modeling a customer or operator journey as a flow, or wiring customer journey and step dependencies to product bricks. Keeps customer journey IDs consistent with JTBD streamsNeeded."
---

Read [workspace paths](../_references/workspace.md) when using this skill in a separate data repository.

# Edit Customer Journeys

The files, fields and this skill's name still say "stream"; the site says "customer journey".
Do not confuse them with adoption journeys (`customerJourneyStories`), which
belong to `edit-customers`.

Authoring skill for `product-bricks/product-stream.json`. Customer journeys are the
outcome-oriented, cross-brick flows that sit above bricks. Read
[domain model](../_references/domain-model.md) first, and **read the existing file plus
the relevant toolkit schema (optionally compare `ride-sharing-marketplace` in productscape-examples) before editing.**

## Method (what good looks like)

- A **customer journey** is an outcome-based flow ("Book and Complete a Reliable Trip") that
  composes multiple bricks, not a single capability. Customer journeys are durable and
  customer/operator-meaningful.
- Each customer journey names concrete **outcomes**, the **bricks** it depends on, and one or
  more **flows** broken into real steps with decisions, key facts, and pain points.
- Customer journeys are the bridge between customer JTBD (`customers.json` →
  `jobsToBeDone[].steps[].streamsNeeded[].id`) and bricks. Keep customer journey IDs stable.

## Exact schema

```json
{
  "metadata": { "title": "…", "description": "…", "definitions": { … },
                "sources": [ … ], "flowModelVersion": "…", "flowModelNote": "…" },
  "rootGroups": [
    {
      "name": "Rider Journeys",                 // groups use name, not id
      "description": "…",
      "subGroups": [ { "name": "…", "streams": [ … ] } ],
      "streams": [ … ]                          // streams may sit on a group directly too
    }
  ]
}
```

### Customer journey object (`streams[]` item)

```json
{
  "id": "rider-book-and-complete-a-reliable-trip",   // hyphenated slug, lowercase
  "name": "Book and Complete a Reliable Trip",
  "type": "outcome-based-stream",
  "description": "…",
  "outcomes": ["Higher trip conversion", "Better repeat rider retention"],
  "brickDependencies": [ { "targetBrickId": "etar", "type": "composition" } ],
  "links": [                                  // grouped; rendered in the Links tab
    { "group": "Evidence", "description": "…",
      "links": [ { "label": "Evidence Explorer",
                   "link": "../../../../evidence-explorer/index.html",
                   "description": "…",
                   "embedLink": "../../../../evidence-explorer/index.html?embed=1",  // optional: renders an iframe
                   "embedHeight": 400 } ] }    // optional; iframe height in px, default 400
  ],
  "flows": [
    {
      "id": "…", "title": "…", "description": "…",
      "steps": [
        {
          "id": "enter-trip-request", "title": "Enter trip request",
          "keyFacts": ["…"], "painPoints": ["…"],
          "dependencies": [
            { "type": "brick", "id": "etar",
              "name": "ETA, Maps and Routing Intelligence",
              "description": "…", "how": "…" }       // id → product-bricks.json brick id
          ]
        }
      ]
    }
  ],
  "externalSystemsThisStreamDependsOn": [],
  "icon": "rider-book-and-complete-a-reliable-trip.png"
}
```

## Cross-file rules to keep intact

- `brickDependencies[].targetBrickId` and flow `steps[].dependencies[].id` (type
  `brick`) → real brick ids in `product-bricks.json`.
- A customer journey id is referenced by `customers.json`
  (`jobsToBeDone[].steps[].streamsNeeded[].id`) and by
  When you rename a customer journey id,
  update both.

## After editing

1. `python3 productscapes.py validate <domain-id> --strict-ids`.
2. Regenerate: from the project root,
   `python3 productscapes.py build <domain-id>
   (the bricks generator also builds customer journey pages).
3. Report customer journeys/flows added or changed and the brick links wired.

## Avoid

- A "customer journey" that is really a single brick or a UI task.
- Step dependencies pointing at non-existent bricks.
- Renaming a customer journey id without updating JTBD `streamsNeeded`.
- Flows with no steps, or steps with no key facts / pain points / dependencies.
