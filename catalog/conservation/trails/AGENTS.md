# Agent guide for `trails`

Trails, dirt roads, and paths in the Town, 1,112 segments. The Town states that it collected the data from 2012. It calls the data "DRAFT" and says the data keeps changing. The Town's [Trail Maps](https://www.ehamptonny.gov/532/Trail-Maps) page has the printed trail guides.

Source: ArcGIS layer [43](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/43) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet`. One row per source feature, linestring and multilinestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Trail_Name` | string | Trail name. Null for 234 segments. |
| `Trail_Loca` | string | Trail location or area name. |
| `Trail_Type` | string | Trail type, for example Hiking Trail or Dirt Road. Null for 13 segments and blank text for 8. |
| `Trail_Blaz` | string | Blaze color and shape, as free text. |
| `Trail_Stat` | string | Status. Open, Closed, NotPublic, Proposed, Trial, or Other. |
| `Miles` | double | Segment length in miles. |
| `Feet` | double | Segment length in feet. |

## Known issues

Trail_Blaz is free text. It holds 91 distinct values with inconsistent spelling and some junk values.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet');
```

The other layers of [Conservation and Recreation](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet')) WHERE n <> 1112;
-->

<!-- claim-check: name-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Trail_Name IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet')) AS m(v) WHERE v IS DISTINCT FROM 234;
-->

<!-- claim-check: blaz-distinct
SELECT v FROM (SELECT count(DISTINCT Trail_Blaz) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet')) AS m(v) WHERE v IS DISTINCT FROM 91;
-->

<!-- claim-check: type-null
SELECT v FROM (SELECT count(*) FILTER (WHERE Trail_Type IS NULL) FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet')) AS m(v) WHERE v IS DISTINCT FROM 13;
-->

<!-- claim-check: type-blank
SELECT v FROM (SELECT count(*) FILTER (WHERE trim(Trail_Type) = '') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet')) AS m(v) WHERE v IS DISTINCT FROM 8;
-->

<!-- claim-check: status-values
SELECT Trail_Stat FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/conservation/trails/trails.parquet') WHERE Trail_Stat NOT IN ('Open', 'Closed', 'NotPublic', 'Proposed', 'Trial', 'Other');
-->
