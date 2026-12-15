# /// script
# requires-python = ">=3.11"
# dependencies = ["pyarrow>=17", "pyyaml>=6", "duckdb>=1.1"]
# ///
"""Build the East Hampton catalog from a raw extraction.

The catalog has two halves. The data (GeoParquet, PMTiles) lives in a staging
directory outside git and uploads with tools/upload_data.py. The metadata
lives in catalog/ and publishes with tools/publish.py.

tools/layers.yaml is the source of truth for titles, descriptions, providers,
column meanings, and the queries that measure every number the prose states.
Hand-written files (styles, LICENSE.md, the root AGENTS.md) live in catalog/.
This script moves content between the three places:

    prepare   raw extraction + layers.yaml + catalog/ -> staging
    enrich    layers.yaml -> staging collection.json, AGENTS.md, links
    finalize  asset descriptions, README navigation and contents, the
              documentation asset (run after `portolan check --fix`)
    sync      staging catalog.json, collection.json, README.md, AGENTS.md
              and thumbnails -> catalog/

A full refresh:

    portolan extract arcgis <service> ../east-hampton-raw ...   (see README)
    uv run tools/build_catalog.py prepare
    cd ../east-hampton-staging && portolan add . --pmtiles --force --no-thumbnails
    uv run tools/build_catalog.py enrich
    cd ../east-hampton-staging && portolan readme
    (render thumbnails) && portolan check --fix
    uv run tools/build_catalog.py finalize
    uv run tools/build_catalog.py sync
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb
import pyarrow.parquet as pq
import yaml

REPO = Path(__file__).resolve().parent.parent
CONFIG = REPO / "tools" / "layers.yaml"
CATALOG = REPO / "catalog"
RAW = (REPO / ".." / "east-hampton-raw").resolve()
STAGING = (REPO / ".." / "east-hampton-staging").resolve()

GITHUB = "https://github.com/nlebovits/east-hampton-catalog"
PUBLIC = "https://data.source.coop/portolan-mirrors/east-hampton-catalog"
HOSTING = "https://source.coop/portolan-mirrors/east-hampton-catalog"
BROWSER = "https://browser.portolan-sdi.org/#/external/"

# Files in catalog/ that a person writes. prepare copies them into staging so
# that portolan registers them. sync never overwrites them.
HAND_WRITTEN = ("LICENSE.md",)

# Files that portolan generates in staging. sync copies them into catalog/.
GENERATED = ("catalog.json", "collection.json", "README.md", "AGENTS.md")
THUMBNAIL_SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")

LOGO = "_assets/logo.png"


def load_config() -> dict:
    return yaml.safe_load(CONFIG.read_text())


def collection_dir(root: Path, col: dict) -> Path:
    return root / col["group"] / col["id"]


def report() -> dict:
    return json.loads((RAW / ".portolan" / "extraction-report.json").read_text())


def raw_parquet(layer: int) -> Path:
    for entry in report()["layers"]:
        if entry["id"] == layer:
            return RAW / entry["output_path"]
    sys.exit(f"layer {layer} is not in the raw extraction report")


def extraction() -> dict:
    """The facts about this extraction that the prose cites."""
    rep = report()
    return {"extracted": rep["extraction_date"][:10], "cli_version": rep["portolan_version"]}


def geometry_type(stac: dict) -> str:
    value = stac.get("geoparquet:geometry_type", "")
    return ", ".join(value) if isinstance(value, list) else str(value)


def data_url(col: dict) -> str:
    return f"{PUBLIC}/{col['group']}/{col['id']}/{col['id']}.parquet"


# ------------------------------------------------------------------ measures
#
# Every number the prose states comes from a query in layers.yaml. {rows} is
# the row count. A collection's `measures` map a name to a query that returns
# one value. Its `checks` are queries that return the rows contradicting a
# claim. {data} in a query stands for the collection's GeoParquet file.

PLACEHOLDER = re.compile(r"\{(\w+)\}")


def sql_for(query: str, source: str) -> str:
    return " ".join(query.split()).replace("{data}", f"read_parquet('{source}')")


_CON = None


def scalar(query: str, source: str):
    global _CON
    if _CON is None:
        _CON = duckdb.connect()
        _CON.execute("INSTALL spatial; LOAD spatial;")
    return _CON.execute(sql_for(query, source)).fetchall()[0][0]


def show(value) -> str:
    return f"{value:,}" if isinstance(value, int) else str(value)


def literal(value) -> str:
    if isinstance(value, (int, float)):
        return repr(value)
    return "'" + str(value).replace("'", "''") + "'"


def measures(col: dict) -> dict:
    """Measure every value the collection's prose cites, on the staged file."""
    path = str(collection_dir(STAGING, col) / f"{col['id']}.parquet")
    values = {"rows": pq.ParquetFile(path).metadata.num_rows}
    for name, query in col.get("measures", {}).items():
        values[name] = scalar(query, path)
    return values


def render(text: str, values: dict) -> str:
    def sub(m: re.Match) -> str:
        if m.group(1) not in values:
            sys.exit(f"no value for {{{m.group(1)}}} in: {text[:80]}")
        return show(values[m.group(1)])

    return PLACEHOLDER.sub(sub, " ".join(str(text).split()))


def claim_checks(col: dict, values: dict) -> list[tuple[str, str]]:
    """Queries over the published file that return rows when a claim fails."""
    url = data_url(col)
    out = [("row-count", f"SELECT n FROM (SELECT count(*) AS n FROM read_parquet('{url}')) WHERE n <> {values['rows']}")]
    for name, query in col.get("measures", {}).items():
        out.append((
            name.replace("_", "-"),
            f"SELECT v FROM ({sql_for(query, url)}) AS m(v) WHERE v IS DISTINCT FROM {literal(values[name])}",
        ))
    for name, query in col.get("checks", {}).items():
        out.append((name, sql_for(query, url)))
    return out


# ------------------------------------------------------------------- prepare


def providers(cfg: dict, col: dict) -> list[dict]:
    producer = dict(cfg["producers"][col["producer"]])
    result = [producer]
    if col["producer"] != "town":
        result.append(dict(cfg["town_processor"]))
    result.append(dict(cfg["host"]))
    return result


def write_yaml(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=78))


def base_metadata(cfg: dict) -> dict:
    return {
        "contact": cfg["contact"],
        "license": "other",
        "license_url": cfg["license_url"],
    }


def clean_parquet(src: Path, dest: Path, drop: list[str]) -> list[str]:
    """Copy src to dest without the drop columns, then Hilbert-sort it.

    Returns the names of the columns removed. Skips the rewrite when dest is
    newer than src, so that a metadata-only rerun does not force a retile.
    """
    removed = [c for c in drop if c in pq.read_schema(src).names]
    if dest.exists() and dest.stat().st_mtime > src.stat().st_mtime:
        return removed
    table = pq.read_table(src)
    table = table.drop_columns(removed)
    dest.parent.mkdir(parents=True, exist_ok=True)
    unsorted = dest.with_suffix(".unsorted.parquet")
    # The schema metadata holds the GeoParquet "geo" key, so it survives.
    pq.write_table(table, unsorted, compression="zstd")
    subprocess.run(
        ["gpio", "sort", "hilbert", str(unsorted), str(dest), "--overwrite"],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    unsorted.unlink()
    return removed


def prepare(cfg: dict) -> None:
    if not (STAGING / "catalog.json").exists():
        subprocess.run(
            [
                "portolan", "init", str(STAGING), "--auto",
                "--id", cfg["catalog"]["id"],
                "--title", cfg["catalog"]["title"],
                "--license", "other", "--license-url", cfg["license_url"],
            ],
            check=True,
        )

    run = extraction()
    root_values = run | {"collections": len(cfg["collections"])}
    root_meta = base_metadata(cfg) | {
        "title": cfg["catalog"]["title"],
        "description": render(cfg["catalog"]["description"], root_values),
        "keywords": cfg["catalog"]["keywords"],
        "providers": [cfg["producers"]["town"], cfg["host"]],
        "source_url": cfg["source_service"],
        "attribution": "Town of East Hampton, NY",
        "processing_notes": render(cfg["catalog"]["processing_notes"], root_values),
        "known_issues": render(cfg["catalog"]["known_issues"], root_values),
    }
    write_yaml(STAGING / ".portolan" / "metadata.yaml", root_meta)

    for name in HAND_WRITTEN:
        if (CATALOG / name).exists():
            shutil.copy2(CATALOG / name, STAGING / name)

    for group, sub in cfg["subcatalogs"].items():
        write_yaml(
            STAGING / group / ".portolan" / "metadata.yaml",
            base_metadata(cfg) | {
                "title": sub["title"],
                "description": " ".join(sub["description"].split()),
                "keywords": sub["keywords"],
            },
        )

    for col in cfg["collections"]:
        dest = collection_dir(STAGING, col)
        drop = cfg["drop_columns"] + col.get("drop", [])
        removed = clean_parquet(raw_parquet(col["layer"]), dest / f"{col['id']}.parquet", drop)
        values = measures(col)
        layer_url = f"{cfg['source_service']}/{col['layer']}"
        notes = (
            f"Extracted from [ArcGIS layer {col['layer']}]({layer_url}) of the "
            f"Town's MapServiceForOpenGov service on {run['extracted']} with "
            f"`portolan extract arcgis`. Kept in the source CRS, EPSG:2263. "
            f"Removed columns that hold no data or that ArcGIS computes from "
            f"the geometry: {', '.join(removed) or 'none'}. Rows sorted on a "
            f"Hilbert curve with gpio. Built by `tools/build_catalog.py` in "
            f"[nlebovits/east-hampton-catalog]({GITHUB})."
        )
        description = (
            render(col["description"], values)
            + " Read [AGENTS.md](AGENTS.md) for the column meanings and "
            "tested queries."
        )
        meta = base_metadata(cfg) | {
            "title": col["title"],
            "description": description,
            "keywords": col.get("keywords", ["East Hampton", cfg["subcatalogs"][col["group"]]["title"]]),
            "providers": providers(cfg, col),
            "source_url": layer_url,
            "attribution": cfg["producers"][col["producer"]]["name"],
            "processing_notes": notes,
        }
        if col.get("known_issues"):
            meta["known_issues"] = render(col["known_issues"], values)
        write_yaml(dest / ".portolan" / "metadata.yaml", meta)

        src = collection_dir(CATALOG, col) / "styles"
        if src.is_dir():
            shutil.copytree(src, dest / "styles", dirs_exist_ok=True)
        print(f"prepared {col['group']}/{col['id']} (removed: {', '.join(removed) or '-'})")


# -------------------------------------------------------------------- enrich

QUIRKS = "../../AGENTS.md#quirks-that-produce-silently-wrong-answers"


def collection_agents_md(cfg: dict, col: dict, stac: dict, values: dict) -> str:
    """The agent guide for one collection, built from layers.yaml and the STAC.

    The conventions every collection shares (CRS units, blank text, the bbox
    column, join rules) live once in the root AGENTS.md. This file holds what
    is specific to the collection.
    """
    url = data_url(col)
    sub = cfg["subcatalogs"][col["group"]]
    off = col.get("prose_exceptions", {})
    lines = [f"<!-- vale {rule} = NO -->" for rule in off]
    lines += [
        f"# Agent guide for `{col['id']}`",
        "",
        " ".join(render(col["description"], values).split()),
        "",
        f"Source: ArcGIS layer [{col['layer']}]({cfg['source_service']}/{col['layer']}) "
        f"of the Town of East Hampton MapServiceForOpenGov service. Producer: "
        f"{cfg['producers'][col['producer']]['name']}.",
        "",
        f"Data: `{url}`. One row per source feature, "
        f"{' and '.join(geometry_type(stac).lower().split(', ')) or 'mixed'} geometry in "
        f"`geometry`. Read the [catalog quirks]({QUIRKS}) first. They explain "
        "the CRS units and the blank text.",
        "",
        "## Columns",
        "",
        "| Column | Type | Meaning |",
        "|---|---|---|",
    ]
    for c in stac.get("table:columns", []):
        if c["name"] in ("geometry", "bbox"):
            continue
        desc = " ".join(str(c.get("description", "")).split()).replace("|", "\\|")
        lines.append(f"| `{c['name']}` | {c.get('type', '')} | {desc} |")
    if col.get("known_issues"):
        lines += ["", "## Known issues", "", render(col["known_issues"], values)]
    if "Line" in geometry_type(stac):
        measure = ("Row count and total length in miles.",
                   "round(sum(ST_Length(geometry)) / 5280, 1) AS miles")
    else:
        measure = ("Row count and total area in acres.",
                   "round(sum(ST_Area(geometry)) / 43560, 1) AS acres")
    lines += [
        "",
        "## Query with DuckDB",
        "",
        "```sql",
        "INSTALL spatial; LOAD spatial;",
        "",
        f"-- {measure[0]}",
        f"SELECT count(*) AS n, {measure[1]}",
        f"FROM read_parquet('{url}');",
    ]
    for recipe in col.get("recipes", []):
        lines += ["", f"-- {recipe['title']}", recipe["sql"].strip().replace("{url}", url)]
    lines += ["```", ""]
    lines += [
        f"The other layers of [{sub['title']}](../AGENTS.md) cover the same Town. "
        "Join them on geometry.",
        "",
        "<!-- To verify a number or claim in this collection's metadata, run the",
        "matching query below. It returns rows only if the claim is wrong. -->",
        "",
    ]
    for name, query in claim_checks(col, values):
        # The check must run on its own in a fresh DuckDB session.
        setup = "INSTALL spatial; LOAD spatial;\n" if re.search(r"\bST_", query) else ""
        lines += [f"<!-- claim-check: {name}", f"{setup}{query};", "-->", ""]
    return "\n".join(lines)


def subcatalog_agents_md(cfg: dict, group: str) -> str:
    sub = cfg["subcatalogs"][group]
    cols = [c for c in cfg["collections"] if c["group"] == group]
    lines = [
        f"# Agent guide for `{group}`",
        "",
        " ".join(sub["description"].split()),
        "",
        "## Collections",
        "",
        "| Collection | Title | Geometry | Agent guide |",
        "|---|---|---|---|",
    ]
    for col in cols:
        stac = json.loads((collection_dir(STAGING, col) / "collection.json").read_text())
        geom = geometry_type(stac)
        lines.append(f"| `{col['id']}` | {col['title']} | {geom} | [AGENTS.md]({col['id']}/AGENTS.md) |")
    lines += [
        "",
        "## Read the data",
        "",
        f"Each collection stores its rows in one GeoParquet file at `{PUBLIC}/{group}/<collection>/<collection>.parquet`.",
        "The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,",
        "and the [terms](../LICENSE.md).",
        "",
    ]
    return "\n".join(lines)


def browser_url(rel_path: str) -> str:
    return BROWSER + f"{PUBLIC}/{rel_path}".removeprefix("https://")


def navigation(rel_path: str) -> list[dict]:
    """The four links every catalog and collection carries."""
    return [
        {"rel": "alternate", "href": browser_url(rel_path), "type": "text/html",
         "title": "Open in the Portolan browser"},
        {"rel": "vcs", "href": GITHUB, "type": "text/html", "title": "Source repository"},
        {"rel": "issues", "href": f"{GITHUB}/issues", "type": "text/html", "title": "Report a problem"},
        {"rel": "about", "href": HOSTING, "type": "text/html", "title": "Hosting page on Source Cooperative"},
    ]


def set_navigation(path: Path) -> None:
    stac = json.loads(path.read_text())
    rel_path = path.relative_to(STAGING).as_posix()
    owned = {"vcs", "issues", "about"}
    keep = [
        l for l in stac["links"]
        if l["rel"] not in owned
        and not (l["rel"] == "alternate" and l.get("href", "").startswith(BROWSER))
    ]
    stac["links"] = keep + navigation(rel_path)
    path.write_text(json.dumps(stac, indent=2) + "\n")


def enrich(cfg: dict) -> None:
    for col in cfg["collections"]:
        path = collection_dir(STAGING, col) / "collection.json"
        stac = json.loads(path.read_text())
        values = measures(col)
        meanings = col.get("columns", {})
        for c in stac.get("table:columns", []):
            if c["name"] in meanings:
                c["description"] = render(meanings[c["name"]], values)
            elif c["name"] == "geometry":
                c["description"] = "Feature geometry in EPSG:2263 (US survey feet)."
            elif c["name"] == "bbox":
                c["description"] = "Bounding box of the geometry, for spatial filters."
        missing = [
            c["name"] for c in stac.get("table:columns", []) if not c.get("description")
        ]
        if missing:
            sys.exit(f"{col['id']}: no description for {missing} in layers.yaml")
        path.write_text(json.dumps(stac, indent=2) + "\n")
        set_navigation(path)
        (path.parent / "AGENTS.md").write_text(collection_agents_md(cfg, col, stac, values))
        print(f"enriched {col['group']}/{col['id']}")

    for group in cfg["subcatalogs"]:
        (STAGING / group / "AGENTS.md").write_text(subcatalog_agents_md(cfg, group))
        set_navigation(STAGING / group / "catalog.json")
        print(f"enriched {group}")

    root = STAGING / "catalog.json"
    stac = json.loads(root.read_text())
    keep = [l for l in stac["links"] if l["rel"] != "self"]
    keep += [
        {"rel": "self", "href": f"{PUBLIC}/catalog.json", "type": "application/json"},
    ]
    stac["links"] = keep
    root.write_text(json.dumps(stac, indent=2) + "\n")
    set_navigation(root)
    shutil.copy2(CATALOG / "AGENTS.md", STAGING / "AGENTS.md")
    print("enriched catalog.json links")


# ------------------------------------------------------------------ finalize

THUMBNAIL_DESCRIPTION = (
    "Preview of the default style over the Esri World Light Gray Canvas "
    "basemap, rendered with chiitiler."
)


def multihash(path: Path) -> str:
    return "1220" + hashlib.sha256(path.read_bytes()).hexdigest()


def describe_assets(cfg: dict, col: dict, stac: dict, directory: Path) -> None:
    for key, asset in stac["assets"].items():
        roles = asset.get("roles", [])
        if "data" in roles:
            asset["title"] = f"{col['title']} (GeoParquet)"
            asset["description"] = (
                f"Every feature of ArcGIS layer {col['layer']}, in EPSG:2263. "
                "`table:columns` describes each column."
            )
        elif "visual" in roles:
            asset["title"] = f"{col['title']} (vector tiles)"
            asset["description"] = (
                "PMTiles vector tiles of the same features, in Web Mercator, "
                "for web maps."
            )
        elif "style" in roles:
            style = json.loads((directory / asset["href"]).read_text())
            asset["title"] = style.get("name", asset.get("title", key))
            asset["description"] = style.get("metadata", {}).get("description", asset["title"])
        elif "thumbnail" in roles:
            asset["title"] = f"{col['title']} thumbnail"
            asset["description"] = THUMBNAIL_DESCRIPTION
    readme = directory / "README.md"
    stac["assets"]["documentation"] = {
        "href": "./README.md",
        "type": "text/markdown",
        "roles": ["documentation"],
        "title": f"{col['title']} README",
        "description": "Description, schema, quick start, and provenance of this collection.",
        "file:size": readme.stat().st_size,
        "file:checksum": multihash(readme),
    }


def nav_line(rel_path: str) -> str:
    return (
        f"[Open in data browser]({browser_url(rel_path)}) · "
        f"[Source repository]({GITHUB}) · "
        f"[Report a problem]({GITHUB}/issues) · "
        f"[Hosting repository]({HOSTING})"
    )


def add_nav(text: str, rel_path: str) -> str:
    """Put the navigation line under the title. Idempotent."""
    line = nav_line(rel_path)
    lines = text.split("\n")
    if line in lines:
        return text
    assert lines[0].startswith("# "), lines[0]
    return "\n".join([lines[0], "", line, *lines[1:]])


def replace_section(text: str, heading: str, body: str, before: str) -> str:
    """Replace a '## heading' section, or insert it before another heading."""
    pattern = re.compile(rf"^## {re.escape(heading)}\n.*?(?=^## |\Z)", re.M | re.S)
    block = f"## {heading}\n\n{body.strip()}\n\n"
    if pattern.search(text):
        return pattern.sub(lambda m: block, text, count=1)
    marker = f"\n## {before}\n"
    assert marker in text, f"no '## {before}' heading"
    return text.replace(marker, f"\n{block}## {before}\n", 1)


def first_sentence(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", " ".join(text.split()))
    m = re.match(r"(.+?\.)(\s|$)", text)
    return (m.group(1) if m else text).replace("|", "\\|")


def finalize_readme(cfg: dict, path: Path, rel_dir: str, kind: str) -> None:
    text = path.read_text()
    json_name = "collection.json" if kind == "collection" else "catalog.json"
    text = add_nav(text, f"{rel_dir}/{json_name}".lstrip("/"))
    if kind == "root":
        rows = ["| Subcatalog | Holds | Docs |", "|---|---|---|"]
        for group, sub in cfg["subcatalogs"].items():
            rows.append(
                f"| [{sub['title']}]({browser_url(f'{group}/catalog.json')}) | "
                f"{first_sentence(sub['description'])} | "
                f"[README]({group}/README.md) · [AGENTS]({group}/AGENTS.md) |"
            )
        text = replace_section(text, "Contents", "\n".join(rows), before="Source")
    elif kind == "subcatalog":
        group = rel_dir
        rows = ["| Collection | Holds | Docs |", "|---|---|---|"]
        for col in [c for c in cfg["collections"] if c["group"] == group]:
            rows.append(
                f"| [{col['title']}]({browser_url(f'{group}/{col['id']}/collection.json')}) | "
                f"{first_sentence(render(col['description'], measures(col)))} | "
                f"[README]({col['id']}/README.md) · [AGENTS]({col['id']}/AGENTS.md) |"
            )
        text = replace_section(text, "Collections", "\n".join(rows), before="Coverage")
    else:
        cid = rel_dir.split("/")[-1]
        url = f"{PUBLIC}/{rel_dir}/{cid}.parquet"
        # portolan readme writes a relative path that only resolves beside the
        # file (portolan-cli#1152). Read the published URL instead.
        quick = (
            "```python\n"
            "import duckdb\n\n"
            "con = duckdb.connect()\n"
            "con.sql(\"INSTALL spatial; LOAD spatial;\")\n"
            f"print(con.sql(\"SELECT * FROM read_parquet('{url}') LIMIT 5\"))\n"
            "```"
        )
        text = re.sub(r"```python\n.*?```", lambda m: quick, text, count=1, flags=re.S)
        text = drop_section(text, "STAC Metadata")
        text = re.sub(r"^(- \*\*Bounding Box\*\*: )(\[[^\]\n]+\])$", r"\1`\2`", text, flags=re.M)
        if "- **Start**: open" in text and "- **End**: ongoing" in text:
            text = drop_section(text, "Temporal Coverage")
        stac = json.loads((path.parent / "collection.json").read_text())
        rows = ["| File | Size |", "|---|---|"]
        for asset in stac["assets"].values():
            if "documentation" in asset.get("roles", []):
                continue
            href = asset["href"].removeprefix("./")
            size = asset.get("file:size")
            rows.append(f"| [{href}]({PUBLIC}/{rel_dir}/{href}) | {human(size) if size else '-'} |")
        text = replace_section(text, "Files", "\n".join(rows), before="Quick Start")
        root_issues = render(cfg["catalog"]["known_issues"], {})
        if root_issues in text:
            text = text.replace(root_issues, (
                "The catalog-wide caveats apply. Read the [terms](../../LICENSE.md) "
                f"and the [catalog quirks]({QUIRKS})."))
    path.write_text(text)


def drop_section(text: str, heading: str) -> str:
    return re.sub(rf"^## {re.escape(heading)}\n.*?(?=^## |^---$|\Z)", "", text, count=1, flags=re.M | re.S)


def human(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def finalize(cfg: dict) -> None:
    # portolan readme lists child links relative to the catalog root
    # (portolan-cli#1114, #1147) and adds no navigation links. This stage
    # rebuilds both from layers.yaml. Remove it once the CLI does both.
    # tools/logo.py draws the logo into catalog/. `portolan logo` copies it to
    # _assets/ and writes the root icon link. It runs after `portolan add`,
    # which would otherwise scan the image as a data file.
    subprocess.run(["portolan", "logo", str(CATALOG / LOGO)], cwd=STAGING, check=True,
                   stdout=subprocess.DEVNULL)
    finalize_readme(cfg, STAGING / "README.md", "", "root")
    for group in cfg["subcatalogs"]:
        finalize_readme(cfg, STAGING / group / "README.md", group, "subcatalog")
    for col in cfg["collections"]:
        directory = collection_dir(STAGING, col)
        finalize_readme(cfg, directory / "README.md", f"{col['group']}/{col['id']}", "collection")
        path = directory / "collection.json"
        stac = json.loads(path.read_text())
        describe_assets(cfg, col, stac, directory)
        path.write_text(json.dumps(stac, indent=2) + "\n")
        print(f"finalized {col['group']}/{col['id']}")


# ---------------------------------------------------------------------- sync


def sync(cfg: dict) -> None:
    for path in sorted(STAGING.rglob("*")):
        rel = path.relative_to(STAGING)
        if any(part.startswith(".") for part in rel.parts) or not path.is_file():
            continue
        is_generated = path.name in GENERATED
        is_thumbnail = path.suffix.lower() in THUMBNAIL_SUFFIXES and rel.parts[0] != "_assets"
        if not (is_generated or is_thumbnail):
            continue
        # The root AGENTS.md is hand-written in catalog/.
        if rel == Path("AGENTS.md"):
            continue
        dest = CATALOG / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
    print(f"synced generated metadata into {CATALOG}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("stage", choices=["prepare", "enrich", "finalize", "sync"])
    args = parser.parse_args()
    cfg = load_config()
    {"prepare": prepare, "enrich": enrich, "finalize": finalize, "sync": sync}[args.stage](cfg)


if __name__ == "__main__":
    main()
