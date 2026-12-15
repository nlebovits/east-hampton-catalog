# Agent guide for `wetlands`

Town-mapped wetlands from surveys, and the State and federal wetland inventories clipped to the Town.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `town-wetlands` | Town Surveyed Wetlands | MultiPolygon, Polygon | [AGENTS.md](town-wetlands/AGENTS.md) |
| `watercourses` | Watercourses | LineString | [AGENTS.md](watercourses/AGENTS.md) |
| `upland-areas` | Upland Areas | MultiPolygon, Polygon | [AGENTS.md](upland-areas/AGENTS.md) |
| `dec-tidal-wetlands` | NYSDEC Tidal Wetlands | Polygon | [AGENTS.md](dec-tidal-wetlands/AGENTS.md) |
| `dec-freshwater-wetlands` | NYSDEC Freshwater Wetlands | Polygon | [AGENTS.md](dec-freshwater-wetlands/AGENTS.md) |
| `nwi-wetlands` | National Wetlands Inventory | Polygon | [AGENTS.md](nwi-wetlands/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/wetlands/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
