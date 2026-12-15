# Agent guide for `base-layers`

Town, village, and service district boundaries from the Town's "EH Base Layers" group and the related top-level layers.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `town-boundary` | Town Boundary | Polygon | [AGENTS.md](town-boundary/AGENTS.md) |
| `villages` | Villages | Polygon | [AGENTS.md](villages/AGENTS.md) |
| `gardiners-island` | Gardiners Island Boundary | Polygon | [AGENTS.md](gardiners-island/AGENTS.md) |
| `municipal-boundary-lines` | Municipal Boundary Lines | LineString | [AGENTS.md](municipal-boundary-lines/AGENTS.md) |
| `fire-districts` | Fire Districts | MultiPolygon, Polygon | [AGENTS.md](fire-districts/AGENTS.md) |
| `school-districts` | School Districts | MultiPolygon, Polygon | [AGENTS.md](school-districts/AGENTS.md) |
| `historic-districts` | Historic Districts | MultiPolygon, Polygon | [AGENTS.md](historic-districts/AGENTS.md) |
| `waterbodies` | Waterbodies | MultiPolygon, Polygon | [AGENTS.md](waterbodies/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
