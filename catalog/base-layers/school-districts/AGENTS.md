# Agent guide for `school-districts`

School district boundaries in the Town, for the Amagansett, East Hampton, Montauk, Springs, and Wainscott districts. One polygon has no name.

Source: ArcGIS layer [10](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/10) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/school-districts/school-districts.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `ID` | string | School district name. One row is blank. |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/school-districts/school-districts.parquet');
```

The other layers of [Boundaries and Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/base-layers/school-districts/school-districts.parquet')) WHERE n <> 6;
-->
