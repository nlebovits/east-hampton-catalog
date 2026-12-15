# Agent guide for `cbrs-units`

Coastal Barrier Resources System (CBRS) units, as the Town serves them with the 2009 flood map. The layer extends across Suffolk County, beyond the Town. The U.S. Fish and Wildlife Service publishes the [current CBRS units](https://www.fws.gov/program/coastal-barrier-resources-act).

Source: ArcGIS layer [34](https://eh-gis.ehamptonny.gov/arcgis/rest/services/MapServiceForOpenGov/MapServer/34) of the Town of East Hampton MapServiceForOpenGov service. Producer: U.S. Fish and Wildlife Service, Coastal Barrier Resources System.

Data: `https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/cbrs-units/cbrs-units.parquet`. One row per source feature, multipolygon and polygon geometry in `geometry`. Read the [catalog quirks](../../AGENTS.md#quirks-that-produce-silently-wrong-answers) first. They explain the CRS units and the blank text.

## Columns

| Column | Type | Meaning |
|---|---|---|
| `OBJECTID` | int64 | ArcGIS object ID in the source layer. |
| `Unit` | string | CBRS unit number. An Otherwise Protected Area number ends in P. |
| `CBRS_Type` | string | "System Unit", where most new federal spending and federal flood insurance are prohibited. "Otherwise Protected Area", where only federal flood insurance is prohibited. |
| `FI_Date` | timestamp[us] | "The date on which the prohibition on Federal flood insurance first took effect for a given area" (USFWS CBRS metadata). |
| `SU_Date` | timestamp[us] | "The date on which prohibitions on Federal expenditures besides flood insurance ... went into effect" (USFWS CBRS metadata). Null for an Otherwise Protected Area. |

## Query with DuckDB

```sql
INSTALL spatial; LOAD spatial;

-- Row count and total area in acres.
SELECT count(*) AS n, round(sum(ST_Area(geometry)) / 43560, 1) AS acres
FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/cbrs-units/cbrs-units.parquet');
```

The other layers of [FEMA Flood Insurance Rate Map, 2009](../AGENTS.md) cover the same Town. Join them on geometry.

<!-- To verify a number or claim in this collection's metadata, run the
matching query below. It returns rows only if the claim is wrong. -->

<!-- claim-check: row-count
SELECT n FROM (SELECT count(*) AS n FROM read_parquet('https://data.source.coop/portolan-mirrors/east-hampton-catalog/fema-dfirm-2009/cbrs-units/cbrs-units.parquet')) WHERE n <> 211;
-->
