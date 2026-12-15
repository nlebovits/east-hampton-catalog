# Agent guide for `zoning`

Use districts, overlay districts, and groundwater protection areas. The Town Code and the official Use District Map govern. These layers are not the legal zoning.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `zoning-districts` | Zoning Districts | MultiPolygon, Polygon | [AGENTS.md](zoning-districts/AGENTS.md) |
| `harbor-protection-overlay` | Harbor Protection Overlay District | MultiPolygon, Polygon | [AGENTS.md](harbor-protection-overlay/AGENTS.md) |
| `water-recharge-overlay` | Water Recharge Overlay District | Polygon | [AGENTS.md](water-recharge-overlay/AGENTS.md) |
| `agricultural-overlay` | Agricultural Overlay District | MultiPolygon, Polygon | [AGENTS.md](agricultural-overlay/AGENTS.md) |
| `recreational-overlay` | Recreational Overlay District | Polygon | [AGENTS.md](recreational-overlay/AGENTS.md) |
| `special-groundwater-protection-areas` | Special Groundwater Protection Areas | Polygon | [AGENTS.md](special-groundwater-protection-areas/AGENTS.md) |
| `groundwater-zone-v` | Hydrogeologic Zone V | Polygon | [AGENTS.md](groundwater-zone-v/AGENTS.md) |
| `critical-environmental-areas` | Critical Environmental Areas | MultiPolygon, Polygon | [AGENTS.md](critical-environmental-areas/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
