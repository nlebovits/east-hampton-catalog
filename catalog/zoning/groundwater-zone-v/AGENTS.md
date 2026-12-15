# Agent guide for `groundwater-zone-v`

Hydrogeologic Zone V, one polygon in the west of the Town. The Town's Local Waterfront Revitalization Program ([Section XII](https://dos.ny.gov/town-east-hampton-section-xii-water-resources-policies-30-40-44)) describes Zone V as a "deep flow recharge" zone under Article 7 of the Suffolk County Sanitary Code.

Source: ArcGIS layer [17](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/17) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/groundwater-zone-v/groundwater-zone-v.parquet`. One row per source feature, polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/groundwater-zone-v/groundwater-zone-v.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/groundwater-zone-v/groundwater-zone-v.parquet')) WHERE n <> 1;
-->

<!-- claim-check: one-polygon
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/groundwater-zone-v/groundwater-zone-v.parquet')) WHERE n <> 1;
-->
