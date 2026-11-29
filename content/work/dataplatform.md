---
title: "DataPlatform"
kind: "project"
weight: 40
summary: "A data warehouse over my media server: dlt loads it, dbt models it, CI rebuilds it."
tags: ["dlt", "dbt", "DuckDB", "Python"]
state: "On GitHub, MIT"
lead: "An ELT pipeline over a home media server: dlt loads the apps' APIs into DuckDB, dbt models it, and CI builds the whole warehouse on every change."
---
*On GitHub under the MIT license: [LeFauxMatt/DataPlatform](https://github.com/LeFauxMatt/DataPlatform).*

## The problem

My media server is several apps, each with its own API and its own idea of what a title is. I wanted to answer questions none of them answers alone: how long a request takes to reach the library and then to be watched, and which titles earn the disk space they take.

## What it does

```
media apps
    │
    ▼
   dlt
    │
    ▼
  raw_*    JSON as-is
    │
    ▼
  stg_*    typed
    │
    ▼
  int_*    shared
    │
    ▼
  marts
```

- dlt pipelines, one per app, land each API's data in its own raw schema, with the library history loaded incrementally.
- dbt types and renames it in staging models, joins it in intermediate models, and builds the marts:
  - `fct_requests`: hours from a request to the title being available, and days to its first watch.
  - `title_usage`: plays, viewers and hours watched per title against its size on disk, as gigabytes per hour watched.
  - `fct_plays` and `dim_titles`: every playback session, joined to one title across the apps by its TMDB id.

The pipeline joins five apps.

## What I decided, and why

**A raw layer first.** dlt lands nested API fields as JSON, and only the staging models type them. An API change then breaks a model, where it is visible and testable, and not the load.

**Tests at several levels.** Generic tests (unique, not null, relationships, accepted values), a custom generic test for a unique combination of columns, a singular test that play durations are plausible, and a dbt unit test of `title_usage`.

**CI on real data.** Every pull request builds from an empty warehouse against today's data, so a change is tested on what it will meet. The same pipeline runs nightly. A failing test keeps its rows, and CI prints a sample of them. The SQL is linted with sqlfluff, and the dbt docs are built as an artifact on every run.

**Secrets never in the repository or the CI config.** CI logs in to the secret store with one machine identity that can only read its own project, and exports the API keys masked.

## How I use it

It is also my practice ground for analytics engineering. One of my agents is a data-engineering tutor that plans exercises against it and names my next step when I ask.

## Run it

The README has the quick start: `uv sync`, then `mise run load`, `mise run build` and `mise run docs`. It needs the secret store's CLI, logged in, for the API keys.
