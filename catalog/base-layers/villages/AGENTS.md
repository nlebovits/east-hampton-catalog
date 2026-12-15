# Agent guide for `villages`

East Hampton Village and Sag Harbor Village, the incorporated villages that lie partly or fully in the Town. Each village has its own zoning code.

Source: ArcGIS layer [77](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/77) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/villages/villages.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `ID` | int32 | Unlabeled integer from the source. It is 0 in every row. |
| `Village` | string | Village name. |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. |
| `Perimeter` | double | Perimeter in feet, as the Town computed it. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/villages/villages.parquet');
```

The other layers of [Boundaries and Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/villages/villages.parquet')) WHERE n <> 2;
-->

<!-- claim-check: id-is-zero
SELECT ID FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/villages/villages.parquet') WHERE ID IS DISTINCT FROM 0;
-->
