# Agent guide for `lwrp-reaches`

The geographic reaches of the Town's [Local Waterfront Revitalization Program](https://dos.ny.gov/location/town-east-hampton-local-waterfront-revitalization-program) (LWRP). The LWRP divides the Town's coast into twelve reaches. [Section I](https://docs.dos.ny.gov/opd-lwrp/LWRP/East%20Hampton_T/Original/LWRP/Section%20I.pdf) of the LWRP names them.

Source: ArcGIS layer [22](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/22) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/lwrp-reaches/lwrp-reaches.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `ID` | string | Reach identifier, "REACH 1" to "REACH 12". |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/lwrp-reaches/lwrp-reaches.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/lwrp-reaches/lwrp-reaches.parquet')) WHERE n <> 24;
-->

<!-- claim-check: reach-ids
SELECT ID FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/lwrp-reaches/lwrp-reaches.parquet') WHERE ID IS NULL OR ID NOT IN (SELECT 'REACH ' || i FROM range(1, 13) AS r(i));
-->
