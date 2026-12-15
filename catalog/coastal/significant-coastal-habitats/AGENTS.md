# Agent guide for `significant-coastal-habitats`

Significant Coastal Fish and Wildlife Habitats (SCFWH) in the Town. The [NYS Department of State](https://dos.ny.gov/significant-coastal-fish-wildlife-habitats) designates these habitats and publishes a narrative for each one. [LWRP Section III](https://docs.dos.ny.gov/opd-lwrp/LWRP/East%20Hampton_T/Original/LWRP/Section%20III.pdf) lists sixteen State habitats in the Town and five habitats that the Town designated itself. The layer holds 19 State habitat names under 17 habitat codes, and 5 Town-designated habitats.

Source: ArcGIS layer [21](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/21) of the Town of East Hampton MapServiceForOpenGov service. Producer: Town of East Hampton, Department of Information Technology, GIS Division.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `NAME` | string | State habitat name. A single space for a Town-designated habitat. |
| `TXT` | string | The habitat name without spaces, for example NapeagueBeach. |
| `SCFWH` | string | State habitat code, for example EH-3. The value is 0 for a Town-designated habitat. |
| `LOCALLYSIG` | string | Name of a Town-designated habitat. A single space for a State habitat. |
| `Area_Sq_Ft` | double | Area in square feet, as the Town computed it. |
| `Acres` | double | Area in acres, as the Town computed it. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet');
```

The other layers of [Coastal Management](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet')) WHERE n <> 24;
-->

<!-- claim-check: state-names
SELECT v FROM (SELECT count(DISTINCT NAME) FILTER (WHERE trim(NAME) <> '') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet')) AS m(v) WHERE v IS DISTINCT FROM 19;
-->

<!-- claim-check: state-codes
SELECT v FROM (SELECT count(DISTINCT SCFWH) FILTER (WHERE SCFWH <> '0') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet')) AS m(v) WHERE v IS DISTINCT FROM 17;
-->

<!-- claim-check: local-names
SELECT v FROM (SELECT count(DISTINCT LOCALLYSIG) FILTER (WHERE trim(LOCALLYSIG) <> '') FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/coastal/significant-coastal-habitats/significant-coastal-habitats.parquet')) AS m(v) WHERE v IS DISTINCT FROM 5;
-->
