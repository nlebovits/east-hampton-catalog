# Agent guide for `conservation`

Conservation easements, trails, soils, and Peconic Estuary resource areas.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `scenic-conservation-easements` | Scenic and Conservation Easements | MultiPolygon, Polygon | [AGENTS.md](scenic-conservation-easements/AGENTS.md) |
| `protected-vegetation-buffers` | Protected Vegetation Buffer Areas | Polygon | [AGENTS.md](protected-vegetation-buffers/AGENTS.md) |
| `trails` | Trails | LineString, MultiLineString | [AGENTS.md](trails/AGENTS.md) |
| `soils` | Soils | Polygon | [AGENTS.md](soils/AGENTS.md) |
| `pep-cnras` | Peconic Estuary Critical Natural Resource Areas | MultiPolygon, Polygon | [AGENTS.md](pep-cnras/AGENTS.md) |
| `pep-boundary` | Peconic Estuary Boundary | Polygon | [AGENTS.md](pep-boundary/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
