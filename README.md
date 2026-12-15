# East Hampton, NY catalog

The metadata for a [Portolan](https://www.portolan-sdi.org/) mirror of 38
layers from the Town of East Hampton, New York
[MapServiceForOpenGov](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer)
ArcGIS service. The catalog is published on Source Cooperative at
[portolan-mirrors/east-hampton-catalog](https://source.coop/portolan-mirrors/east-hampton-catalog).

The layers cover zoning and overlay districts, wetlands, coastal management
areas, the 2009 FEMA flood map, trails, and conservation easements. Each layer
is a GeoParquet file in EPSG:2263 with PMTiles, MapLibre styles, and a
thumbnail. [catalog/LICENSE.md](catalog/LICENSE.md) records the source terms
and the layers this mirror leaves out.

**`catalog/` is the published catalog.** Everything in it is published.
Everything outside it never is.

## Three kinds of file

| Kind | Where | Example |
|---|---|---|
| Tracked and published | inside `catalog/` | STAC JSON, `README.md`, `AGENTS.md`, styles, thumbnails |
| Tracked, never published | outside `catalog/` | `tools/`, `tests/`, `docs/`, this README, `catalog.publish.yaml` |
| Neither | gitignored, in `../east-hampton-staging` | GeoParquet, PMTiles |

## Where each part comes from

| File | Source | Edit |
|---|---|---|
| Titles, descriptions, providers, column meanings | `tools/layers.yaml` | Yes |
| Every number in that prose | A `measures` query in `tools/layers.yaml` | Edit the query |
| `catalog/**/styles/*.json` | `tools/styles.py` | Edit the script |
| `catalog/_assets/logo.png` | `tools/logo.py`, from the town boundary | Edit the script |
| `catalog/AGENTS.md`, `catalog/LICENSE.md` | Hand-written | Yes |
| `collection.json`, `catalog.json`, `README.md`, subcatalog and collection `AGENTS.md` | `portolan` and `tools/build_catalog.py` | No. Regenerate them |
| Thumbnails | chiitiler, framed per `tools/thumbnails.tsv` | Re-render them |

A number in `tools/layers.yaml` prose is a placeholder such as `{rows}` or
`{name_null}`. The build fills it from a query over the data and writes the
same query into the collection's `AGENTS.md` as a claim check.
`tests/test_doc_queries.py` fails when a published number goes stale.

## Refresh from the source

The commands run from the parent of this repository. They need
[portolan-cli](https://github.com/portolan-sdi/portolan-cli) 0.10.0, gpio,
tippecanoe, DuckDB, and uv.

1. Extract the layers into `east-hampton-raw`. `--layers` takes the ArcGIS
   layer IDs that `tools/layers.yaml` lists.
   ```bash
   portolan extract arcgis \
     https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer \
     east-hampton-raw --auto --id east-hampton-catalog \
     --license other \
     --license-url https://source.coop/portolan-mirrors/east-hampton-catalog/LICENSE.md \
     --layers 79,77,78,2,9,10,11,56,82,14,15,67,68,16,17,23,13,30,22,21,19,20,36,33,34,35,48,51,52,27,28,29,54,55,43,31,24,25
   ```
2. Write the styles, check them against the data, and build the staging tree.
   ```bash
   cd east-hampton-catalog
   uv run tools/styles.py
   uv run tools/build_catalog.py prepare
   uv run tools/check_styles.py
   ```
3. Register the files and generate the tiles.
   ```bash
   cd ../east-hampton-staging
   portolan add . --pmtiles --force --no-thumbnails
   ```
4. Write the column descriptions and the agent guides, then the READMEs.
   ```bash
   cd ../east-hampton-catalog
   uv run tools/build_catalog.py enrich
   cd ../east-hampton-staging
   portolan readme
   ```
5. Register the thumbnail assets, render the thumbnails with the
   `portolan-thumbnails` skill and the frames in `tools/thumbnails.tsv`, then
   refresh the checksums. The skill's `start_server.sh` passes flags that
   current chiitiler rejects
   ([portolan-skills#103](https://github.com/portolan-sdi/portolan-skills/issues/103)),
   so start chiitiler with environment variables instead.
   ```bash
   portolan check --fix
   cd /tmp/chiitiler
   CHIITILER_PORT=13579 CHIITILER_PROCESSES=0 \
     npx tsx src/main.ts &
   cd -
   # render_one.sh <collection dir> <bbox from thumbnails.tsv>
   portolan check --fix
   ```
6. Add the navigation links, asset descriptions, README contents, and the
   logo.
   ```bash
   cd ../east-hampton-catalog
   uv run tools/build_catalog.py finalize
   ```
7. Copy the generated metadata into `catalog/` and run the gates. The
   `--local` run checks every documented query and claim against the staged
   files before they upload.
   ```bash
   uv run tools/build_catalog.py sync
   python3 tests/run_all.py
   python3 tests/test_doc_queries.py --local
   ```
   After the upload, run `python3 tests/test_doc_queries.py` without
   `--local` to check the published files.

## Publish

Uploads go through the `data.source.coop` gateway with the
`source-coop-proxy` AWS profile. Each script is a dry run until you pass
`--confirm`.

```bash
source-coop login
python3 tools/upload_data.py
python3 tools/upload_data.py --confirm
python3 tools/publish.py
python3 tools/publish.py --confirm
```

## Gates

`python3 tests/run_all.py` runs the link check, the publish and upload
contracts, STAC validation, `rashid` conformance, and the documented queries.
CI runs the same gates with `CI_LIGHT=1`, which skips the data files that are
not in git and the documented queries. The Docs workflow runs the documented
queries and claim checks against the published data every week and on pull
requests that touch `catalog/`. A failed weekly run opens a "Documented
queries fail" issue.
