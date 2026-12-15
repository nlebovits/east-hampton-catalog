# Agent guide for `agricultural-overlay`

The Agricultural Overlay District, 20 polygons. Under [§ 255-3-30](https://ecode360.com/10414408) of the Town Code, its purpose is "to reasonably control and, to the extent possible, prevent the unnecessary loss of those currently open lands within the Town containing large and contiguous areas of prime agricultural soils".

Source: ArcGIS layer [67](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/67) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/agricultural-overlay/agricultural-overlay.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. Null in 1 of 20 rows. |
| `Acres` | double | Area in acres, as the Town computed it. Null in 1 of 20 rows. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/agricultural-overlay/agricultural-overlay.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/agricultural-overlay/agricultural-overlay.parquet')) WHERE n <> 20;
-->

<!-- claim-check: area-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Area_Sq_Ft IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/agricultural-overlay/agricultural-overlay.parquet')) AS m(v) WHERE v IS DISTINCT FROM 1;
-->

<!-- claim-check: acres-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Acres IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/agricultural-overlay/agricultural-overlay.parquet')) AS m(v) WHERE v IS DISTINCT FROM 1;
-->
