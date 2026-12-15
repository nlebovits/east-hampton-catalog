# Agent guide for `ceha-line`

The Coastal Erosion Hazard Area (CEHA) line, 61 segments. CEHA is the State designation under Article 34 of the Environmental Conservation Law and 6 NYCRR Part 505. The Town's local erosion law is [Appendix G](https://dos.ny.gov/town-east-hampton-appendix-g-local-erosion-law) of its Local Waterfront Revitalization Program.

Source: ArcGIS layer [30](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/30) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ceha-line/ceha-line.parquet`. One row per source feature, linestring geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `LENGTH` | double | Segment length, as the source records it. |
| `PHOTO` | string | Photo identifier, as the source records it, for example 7-398-83. |
| `SHEET` | string | Map sheet, as the source records it, for example "1 of 59". |
| `TOWN` | string | Town name. East Hampton in every row. |
| `VILLAGE` | string | Village name. A single space outside a village. |
| `COUNTY` | string | County name. Suffolk in every row. |

## Known issues

The Town publishes no definition of this layer. The source does not name the map series behind PHOTO and SHEET, or the unit of LENGTH.

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total length in miles.
SELECT count(*) AS n, round(sum(ST_Length(geometry)) / 5280, 1) AS miles
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ceha-line/ceha-line.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ceha-line/ceha-line.parquet')) WHERE n <> 61;
-->

<!-- claim-check: town-is-east-hampton
SELECT TOWN FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ceha-line/ceha-line.parquet') WHERE TOWN IS DISTINCT FROM 'East Hampton';
-->

<!-- claim-check: county-is-suffolk
SELECT COUNTY FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/ceha-line/ceha-line.parquet') WHERE COUNTY IS DISTINCT FROM 'Suffolk';
-->
