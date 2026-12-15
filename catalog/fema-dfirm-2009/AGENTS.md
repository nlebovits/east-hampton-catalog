# Agent guide for `fema-dfirm-2009`

The Suffolk County Digital Flood Insurance Rate Map effective September 25, 2009, as the Town serves it. Each layer extends across Suffolk County, beyond the Town.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `flood-zones` | FEMA Flood Zones, 2009 | Polygon | [AGENTS.md](flood-zones/AGENTS.md) |
| `limwa` | Limit of Moderate Wave Action, 2009 | LineString, MultiLineString | [AGENTS.md](limwa/AGENTS.md) |
| `cbrs-units` | Coastal Barrier Resources System Units | MultiPolygon, Polygon | [AGENTS.md](cbrs-units/AGENTS.md) |
| `shoreline` | FIRM Shoreline, 2009 | LineString, MultiLineString | [AGENTS.md](shoreline/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
