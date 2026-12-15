## This Repository

The metadata for the Portolan mirror of the Town of East Hampton, NY GIS
layers. The data lives in `../east-hampton-staging` and on Source Cooperative.
README.md gives the refresh procedure.

### Edit the source, not the output

`tools/layers.yaml` holds every title, description, provider, and column
meaning. `tools/styles.py` writes every style, and `tools/logo.py` draws the
logo. `collection.json`, `catalog.json`, and the generated `README.md`,
subcatalog `AGENTS.md`, and collection `AGENTS.md` files come from `portolan`
and `tools/build_catalog.py`. A hand edit to them is lost on the next build.
`catalog/AGENTS.md` and `catalog/LICENSE.md` are hand-written.

### Numbers come from queries

Never type a count into `tools/layers.yaml` prose. Write a placeholder such as
`{rows}`, and add a `measures` query when the number is not the row count.
For a claim without a number, such as "every row", add a `checks` query that
returns the rows contradicting it. The build writes both into the
collection's `AGENTS.md` as claim checks, which `tests/test_doc_queries.py`
runs. The test gives each query a fresh DuckDB session, so a check that calls
a spatial function must load the extension itself. The build adds that line.

### Prose checks on generated guides

The org Vale check reads the generated `AGENTS.md` files. Fix a finding in
`tools/layers.yaml` or `tools/build_catalog.py`. A verbatim quote from the
Town may keep its wording. List the rule under that collection's
`prose_exceptions` with the reason. The comment toggle this writes works only
for the org's local styles. Reword around a package rule such as `ai-tells`.

### One publish tool

This catalog publishes with `tools/publish.py` and `tools/upload_data.py`, not
with `portolan push`. The two do not share state.

### The publish boundary

`catalog/` is the published catalog. Everything in it is published, and
nothing outside it ever is. Do not move a file into `catalog/` to make it
publish, and do not add a path outside `publish_dir` to `tools/publish.py`.
The boundary is the only thing standing between a scratch file and a public
bucket, and it holds because it is structural rather than a list of
exclusions.

### Data never enters git

Never commit a GeoParquet, COG, PMTiles, Zarr, or COPC file. If a gate needs
bytes to check, generate them in CI. Git keeps every version of a binary
forever and deleting it later reclaims nothing.

### The conformance allow-list

`ACCEPTED` in `tests/test_conformance.py` ships empty. Never add an entry
without a matching row in `docs/conformance.md` giving the rule, where it
fires, why it is accepted, and the issue tracking its removal.

### Published agent guides

Every claim in a `catalog/**/AGENTS.md` is either quoted from a source or
measured from the data. An invented join key or column name produces a
confident wrong answer that nothing downstream catches.

### The links back to this repository

`catalog/catalog.json` carries a `vcs` link and an `issues` link to this
repository. `tools/build_catalog.py enrich` writes them.
The Portolan spec recommends these two links for a git-backed catalog. See
[git-backed catalogs](https://github.com/portolan-sdi/portolan-spec/blob/main/specs/best-practices/git-backed-catalogs.md),
which merged in August 2026.

Keep both hrefs absolute. The repository sits outside the published catalog,
so a relative href resolves against the public base URL. Each placeholder
holds a `://`, because `tests/test_links.py` treats an href without one as a
path and looks for it on disk.
