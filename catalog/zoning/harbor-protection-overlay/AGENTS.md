# Agent guide for `harbor-protection-overlay`

The Harbor Protection Overlay District (HPOD), 26 polygons. The Town Code sets out the district in [§§ 255-3-70 to 255-3-75](https://ecode360.com/10414408). The original enacting law is [Appendix C](https://dos.ny.gov/town-east-hampton-appendix-c-harbor-protection-overlay-district) of the Town's Local Waterfront Revitalization Program.

Source: ArcGIS layer [14](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/14) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/harbor-protection-overlay/harbor-protection-overlay.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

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
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/harbor-protection-overlay/harbor-protection-overlay.parquet');
```

The other layers of [Zoning and Overlay Districts](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/zoning/harbor-protection-overlay/harbor-protection-overlay.parquet')) WHERE n <> 26;
-->
