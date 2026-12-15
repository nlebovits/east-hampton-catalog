# Agent guide for `coastal`

The Coastal Erosion Overlay District, the State coastal erosion hazard line, and the habitats and reaches of the Town's Local Waterfront Revitalization Program.

## Collections

| Collection | Title | Geometry | Agent guide |
|---|---|---|---|
| `coastal-erosion-overlay` | Coastal Erosion Overlay District Zones | LineString | [AGENTS.md](coastal-erosion-overlay/AGENTS.md) |
| `ceha-line` | Coastal Erosion Hazard Area Line | LineString | [AGENTS.md](ceha-line/AGENTS.md) |
| `lwrp-reaches` | LWRP Reach Boundaries | MultiPolygon, Polygon | [AGENTS.md](lwrp-reaches/AGENTS.md) |
| `significant-coastal-habitats` | Significant Coastal Fish and Wildlife Habitats | MultiPolygon, Polygon | [AGENTS.md](significant-coastal-habitats/AGENTS.md) |
| `ecological-complexes` | Ecological Complexes | LineString | [AGENTS.md](ecological-complexes/AGENTS.md) |
| `scfwh-coastal-boundary` | SCFWH Coastal Boundary | LineString, MultiLineString | [AGENTS.md](scfwh-coastal-boundary/AGENTS.md) |

## Read the data

Each collection stores its rows in one GeoParquet file at `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/<collection>/<collection>.parquet`.
The [catalog guide](../AGENTS.md) explains the CRS, blank text, join rules,
and the [terms](../LICENSE.md).
