# Agent guide for `scenic-conservation-easements`

Scenic and conservation easements that the Town digitized, 1,410 polygons. The Town's [Community Preservation Fund plan](https://ehamptonny.gov/DocumentCenter/View/1198/The-Community-Preservation-Fund-Project-Plan-PDF) lists scenic and conservation easements among its preservation tools. The layer has no attributes.

Source: ArcGIS layer [54](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/54) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/scenic-conservation-easements/scenic-conservation-easements.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/scenic-conservation-easements/scenic-conservation-easements.parquet');
```

The other layers of [Conservation and Recreation](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/scenic-conservation-easements/scenic-conservation-easements.parquet')) WHERE n <> 1410;
-->
