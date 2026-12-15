# Agent guide for `coastal-erosion-overlay`

Shoreline segments of the Coastal Erosion Overlay District, which the Town Code sets out in [§ 255-3-80](https://ecode360.com/10414408) and the sections after it. Each segment lies in one of four zones. The zone definitions come from the legend of the Town's [Use District Map](https://ehamptonny.gov/DocumentCenter/View/1427/LegendRevisions-Sheet-PDF).

Source: ArcGIS layer [13](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/13) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/coastal-erosion-overlay/coastal-erosion-overlay.parquet`. One row per source feature, linestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `Zone` | int16 | Coastal Erosion Overlay District zone. 1 is the ocean littoral zone, mostly free of erosion control structures. 2 is the bay littoral zone, mostly free of erosion control structures. 3 is the bay littoral zone with isolated erosion control structures. 4 is the bay littoral zone with numerous erosion control structures. |
| `Object_ID` | int64 | A second object ID from the source. Its origin is not published. |
| `ZoneSheets` | string | Map sheet number, as text. The source does not name the map series. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/coastal-erosion-overlay/coastal-erosion-overlay.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/coastal-erosion-overlay/coastal-erosion-overlay.parquet')) WHERE n <> 478;
-->
