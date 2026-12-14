# ELIPS Master Route Percentage: Process and Validation Rules

Master Route Percentage decides **which routes are used in PR creation** and **how big a share each route gets**.

- A route is a sequence of **Master Location** stops: START, optional VIA stops, then END.
- The system builds the **Route Code** and **Route Description** from the stops and **calculates the distance** of the route.
- **Qty Delivery (Trip/Day)** (CR 14-Dec-26): optional number of deliveries per day on the route; PR Creation uses **1** when it is not set.

Mock-up: `master.html#route-percentage` (Master > Route Percentage). Rules live in [`master-route-percentage.js`](../../../../../master-route-percentage.js). UISS: [`docs/functions/01_Master/13_Master_Route_Percentage/uiss/UISS_Screen_Master_Route_Percentage.xlsx`](UISS_Screen_Master_Route_Percentage.xlsx). The screen follows the existing **Route Entry / List Active Route Percentage** screen.

---

## 1. Screen

| Section | Content |
|---|---|
| Route Entry | **Route Code*** (read only, codes joined by `_`, e.g. `A1_A2`); **Location Pick** (searchable, active Master Location, × clears the box); **Route Description*** (read only, names joined by ` - `) |
| Stops table | Move (↑ ↓), Delete (⊗), Code, Location Name, Descr (**START** for the first stop, **END** for the last, **VIA** in between) |
| Below the stops | **Percentage*** and **Distance (Km)** (read only, calculated). Save / Clear |
| List Active Route Percentage | Search, Kolom. Columns: Options (Opsi ▾: Edit, Deactivate), Route Code, Description, Distance (Km), **Percentage (%)** (editable in the list; the header sorts it), plus Created By and Changed Dt via Kolom |
| Footer | "Menampilkan x - y dari z data", **Total Percentage** (green at 100%, otherwise shows the unassigned %), pager |

Distance (Km) is not on the reference screen. It was added because the system has to calculate the distance (see open question 1).

---

## 2. Flow

```mermaid
flowchart TD
  A["Route Entry"] --> P["Location Pick: add a stop"]
  P --> PV{"Active and not the same as the last stop? (max 10)"}
  PV -- No --> PE["Error"]
  PV -- Yes --> B["Stops table; Route Code, Description, Distance rebuilt"]
  B --> M["↑ ↓ reorder / ⊗ remove (rebuilt again)"]
  B --> S["Percentage + Qty Delivery (optional) + Save"]
  S --> V{"≥ 2 stops, no stop twice in a row, code not used by an active route, 0 < % ≤ 100 (2 dec.), total active ≤ 100%, Qty Delivery empty or 1-999?"}
  V -- No --> VE["Error"]
  V -- Yes --> W["Save route (Active), list refreshed"]
  L["List Active Route Percentage"] --> I["Change % in the list (Enter / leave the box)"] --> V2{"0 < % ≤ 100 and total ≤ 100%?"}
  V2 -- No --> IE["Error, old value restored"]
  V2 -- Yes --> W
  L --> Q["Change Qty Delivery in the list"] --> Q2{"Empty or 1-999?"}
  Q2 -- No --> IE
  Q2 -- Yes --> W
  L --> E["Opsi > Edit"] --> A
  L --> D["Opsi > Deactivate"] --> C{"Confirm?"} -- Yes --> X["Inactive: removed from the list and from PR creation"]
  W --> PR["PR creation: Distance × Qty Delivery (not set = 1) × Price per KM per route"]
```

---

## 3. Rules

| ID | Rule |
|---|---|
| RP-01 | A route is built from Master Location stops picked in order. Only **ACTIVE** locations; the same location cannot follow itself; at least 2 and at most 10 stops (max TBD) |
| RP-02 | **Route Code** = stop codes joined by `_`; **Route Description** = location names joined by ` - `. Both are generated and read only |
| RP-03 | Route Code is unique among **active** routes (the code of an inactive route may be used again) |
| RP-04 | **Distance** = sum of the legs. A leg uses the Active **Master Mileage** of From → To; if none, a straight-line estimate from the Master Location coordinates, marked *est.* |
| RP-05 | **Percentage** required, > 0 and ≤ 100, max 2 decimals |
| RP-06 | **Total Percentage** of active routes must not exceed **100%**. Checked on Save and on a change in the list |
| RP-07 | Percentage can be changed directly in the list (saved on Enter or leaving the box). An invalid value is rejected and the old value comes back |
| RP-08 | Opsi > Edit loads the route into Route Entry. Stops and percentage can be changed; version check on save |
| RP-09 | Opsi > Deactivate (with confirmation): the route becomes Inactive, leaves the list and frees its percentage. It is not physically deleted |
| RP-10 | **PR creation** uses only active routes with percentage > 0. CR 14-Dec-26: the PR cost per route = Distance × Qty Delivery × Price per KM (RP-13); the percentage is no longer part of the cost (`split` kept, use TBD - OP-02) |
| RP-11 | List default order: newest first. The Percentage header toggles descending / ascending / default |
| RP-12 | Audit: Created By / Dt on create; Changed By / Dt on every change |
| RP-13 | **Qty Delivery (Trip/Day)** (CR 14-Dec-26): optional, whole number 1 - 999; empty = not set (PR Creation uses 1). Entered in Route Entry or changed directly in the list (Enter / leaving the box); an invalid value is rejected and the old value comes back |

### Messages

| Case | Message |
|---|---|
| Stops | Location {code} is not an active location in Master Location. · Location {code} is already the last stop of the route. · A route can have at most 10 locations. · Route must have at least 2 locations (start and end). · Location {code} cannot follow itself. Please change the order. |
| Duplicate | Route {code} already exists. Please edit the existing route. |
| Percentage | Percentage is required. · Percentage must be a number greater than 0 and at most 100, with max 2 decimals. · Total percentage of active routes would be {t}%. The maximum is 100%. |
| Qty Delivery | Qty Delivery must be a whole number from 1 to 999, or empty (PR Creation then uses 1). |
| Concurrency | Error in Update because of concurrency check. |
| Success | Route {code} has been successfully created / updated. · Route {code} has been deactivated and is no longer used in PR creation. |

---

## 4. Open questions

1. **Distance calculation:** should distance come from Master Mileage (per leg), from a map service (e.g. Google Maps road distance), or both? The mock-up uses Master Mileage and falls back to a straight-line estimate. Where must the distance be shown, and is it used in PR creation (e.g. for the Mileage price)?
2. **What does the percentage split?** For example, the daily QTY of PR creation per trucking company, or the total trips of the month. Must the total be exactly 100% before PR creation can run?
3. **"(Full)" in the description:** the reference shows "Depo Sunter - (Full) CY TMMIN Sunter 1 - …". Does a stop carry a container status (Full / Empty)? If yes, where is it chosen?
4. **Per trucking company / period:** is the percentage one global list, or per trucking company / per month?
5. **Same location twice:** may a route visit the same location again later (e.g. A1_A2_A1)? The mock-up allows it, but not twice in a row.
6. **Location names:** A2 was renamed "PORT AREA PATIMBAN" (was "PATIMBAN PORT"). A1 (PORT AREA PRIOK), X1 and D3 were added to Master Location as sample data.
7. **Qty Delivery (CR 14-Dec-26):** is the Qty Delivery one value per route for all trucking companies (mock-up) or per route and trucking company? Is 999 the right upper limit? (UISS OP-07)

## Database mapping (ELIPS schema, review 14-Nov-2026)

The UISS of this function were revised against `docs/db/ELIPS_Schema.sql` ([DB-R1]) and the conflicts were resolved by the decision of
14-Nov-2026 ([DB-R2]): **the existing application logic is kept**; where the existing table cannot hold it a DB change request (DCR) is raised
([../../review/12-db-change-requests.md](../../../../review/12-db-change-requests.md)). No sample data was available: value lists / status codes stay TBD.

- **UISS_Screen_Master_Route_Percentage** - tables: `ielp.MS_LOCATION`, `ielp.MS_ROUTE_DETAIL`, `ielp.MS_ROUTE_HEADER`, `ielp.MS_ROUTE_PERCENTAGE_HIST`
  - G-MRP-01 Route stops: Existing logic kept: route = ordered stops (Location Pick) with leg distance (master-route-percentage.js). **DCR-14**: CREATE ielp.MS_ROUTE_STOP (ROUTE_HEADER_ID varchar(10), SEQ_NO int, LOCATION_ID varchar(10), STOP_TYPE varchar(10), LEG_KM decimal(9,2), audit) - PK ROUTE_HEADER_ID + SEQ_NO
  - G-MRP-02 Distance: Existing logic kept: route distance (sum of legs, 2 decimals) on the route. **DCR-15**: ADD ielp.MS_ROUTE_HEADER.DISTANCE_KM decimal(9,2), DISTANCE_EST_FLG varchar(1)
  - G-MRP-04 Qty Delivery (CR 14-Dec-26): Existing logic kept: Qty Delivery per route, optional, default 1 in PR Creation. **DCR-45**: ADD ielp.MS_ROUTE_HEADER.QTY_DELIVERY int NULL
  - G-MRP-03 Percentage storage: Existing logic kept: percentage 0 < % <= 100 with 2 decimals; stored in MS_ROUTE_HEADER.ROUTE_PERCENTAGE_VALUE (float). (no DB change)

Full lists: [../../review/07-gap-analysis.md](../../../../review/07-gap-analysis.md), [../../review/12-db-change-requests.md](../../../../review/12-db-change-requests.md), [../../review/10-tbd-list.md](../../../../review/10-tbd-list.md).
