"""Aggregate the raw MOVES6 emission CSVs into compact tables used by the app.
Usage: python build_moves_data.py <folder containing the three state CSVs>
Monthly totals follow thesis Eq. 3.1: E = N_weekdays*E_weekday + N_weekend*E_weekend (dayID 5 = weekday, 2 = weekend).
"""
import sys, calendar, pathlib, pandas as pd

ACT = {"California": "California_MOVES_Activity.csv", "Florida": "Florida_MOVES_Activity.csv", "Texas": "Texas_MOVES_Activity.csv"}
FILES = {"California": "California_MOVES_Emissions_1.csv", "Florida": "Florida_MOVES_Emission_1.csv",
         "Texas": "Texas_MOVES_Emissions_1.csv"}
USE = ["yearID", "monthID", "dayID", "hourID", "countyID", "pollutantID", "processID",
       "sourceTypeID", "fuelTypeID", "roadTypeID", "emissionQuant"]
COUNTY = {6037: "Los Angeles", 6073: "San Diego", 6075: "San Francisco", 12057: "Hillsborough",
          12086: "Miami-Dade", 12095: "Orange", 48113: "Dallas", 48201: "Harris", 48453: "Travis"}
POLL = {2: "CO", 3: "NOx"}
PROC = {1: "Running exhaust", 2: "Start exhaust"}
SRC = {21: "Passenger car", 31: "Passenger truck"}
FUEL = {1: "Gasoline", 2: "Diesel", 5: "E85", 9: "Electricity"}
ROAD = {1: "Off-network", 2: "Rural restricted", 3: "Rural unrestricted", 4: "Urban restricted", 5: "Urban unrestricted"}

def day_counts(y, m):
    n = calendar.monthrange(y, m)[1]
    wd = sum(calendar.weekday(y, m, d) < 5 for d in range(1, n + 1))
    return {5: wd, 2: n - wd}

def build_activity(folder, d, out):
    """Running-exhaust intensity inputs (thesis Eq. 3.2) and activity tables.
    Emissions: running exhaust, on-network roads. Distance: activityTypeID 1. Population: activityTypeID 6."""
    parts = []
    for state, f in ACT.items():
        a = pd.read_csv(folder / f, na_values=["\\N"], usecols=["yearID", "monthID", "dayID", "hourID", "countyID", "sourceTypeID",
                                                               "fuelTypeID", "roadTypeID", "activityTypeID", "activity"]); a["State"] = state; parts.append(a)
    a = pd.concat(parts, ignore_index=True)
    pop = a[a.activityTypeID == 6].copy()
    pop = pop.assign(County=pop.countyID.map(COUNTY), **{"Source type": pop.sourceTypeID.map(SRC), "Fuel": pop.fuelTypeID.map(FUEL)})
    pop.groupby(["State", "County", "yearID", "Source type", "Fuel"], as_index=False).activity.sum() \
        .rename(columns={"yearID": "Year", "activity": "Population"}).to_csv(out / "moves_population.csv.gz", index=False)
    dist = a[a.activityTypeID == 1].rename(columns={"activity": "miles"})
    keys = ["yearID", "monthID", "dayID", "hourID", "countyID", "sourceTypeID", "fuelTypeID", "roadTypeID"]
    run = d[(d.processID == 1) & (d.roadTypeID > 1)][keys + ["pollutantID", "emissionQuant", "State"]]
    j = run.merge(dist[keys + ["miles"]], on=keys, how="inner")
    assert len(j) == len(run), "every running-exhaust record must have a matching distance record"
    cell = ["State", "countyID", "yearID", "monthID", "dayID", "sourceTypeID", "fuelTypeID", "roadTypeID", "pollutantID"]
    g = j.groupby(cell, as_index=False).agg(E_g=("emissionQuant", "sum"), D_mi=("miles", "sum"))   # sum over the 24 hours of the representative day
    cnt = {(y, m): day_counts(y, m) for y in (2025, 2026) for m in range(1, 13)}
    g["Days"] = [cnt[(y, m)][k] for y, m, k in zip(g.yearID, g.monthID, g.dayID)]
    g["County"] = g.countyID.map(COUNTY); g["Pollutant"] = g.pollutantID.map(POLL); g["Source type"] = g.sourceTypeID.map(SRC)
    g["Fuel"] = g.fuelTypeID.map(FUEL); g["Road type"] = g.roadTypeID.map(ROAD); g["Day type"] = g.dayID.map({5: "Weekday", 2: "Weekend"})
    g = g.rename(columns={"yearID": "Year", "monthID": "Month"})
    g[["State", "County", "Year", "Month", "Day type", "Source type", "Fuel", "Road type", "Pollutant", "E_g", "D_mi", "Days"]] \
        .to_csv(out / "moves_intensity_cells.csv.gz", index=False)

def main(folder):
    folder = pathlib.Path(folder); out = pathlib.Path("data"); out.mkdir(exist_ok=True)
    parts = []
    for state, f in FILES.items():
        d = pd.read_csv(folder / f, usecols=USE, na_values=["\\N"]); d["State"] = state; parts.append(d)
    d = pd.concat(parts, ignore_index=True)
    d["County"] = d.countyID.map(COUNTY); d["Pollutant"] = d.pollutantID.map(POLL)
    d["Process"] = d.processID.map(PROC); d["Source type"] = d.sourceTypeID.map(SRC)
    d["Fuel"] = d.fuelTypeID.map(FUEL); d["Road type"] = d.roadTypeID.map(ROAD)
    d["Day type"] = d.dayID.map({5: "Weekday", 2: "Weekend"})
    assert d[["County", "Pollutant", "Process", "Source type", "Fuel", "Road type", "Day type"]].notna().all().all()
    cnt = {(y, m): day_counts(y, m) for y in (2025, 2026) for m in range(1, 13)}
    d["Days"] = [cnt[(y, m)][k] for y, m, k in zip(d.yearID, d.monthID, d.dayID)]
    d["Emission_g"] = d.emissionQuant * d.Days
    keys = ["State", "County", "yearID", "monthID", "Pollutant", "Process", "Source type", "Fuel", "Road type"]
    d.groupby(keys, as_index=False).Emission_g.sum().rename(columns={"yearID": "Year", "monthID": "Month"}) \
        .to_csv(out / "moves_monthly.csv.gz", index=False)
    # hourly representative-day profile: mean over months of the representative-day emission
    hk = ["State", "County", "yearID", "Day type", "hourID", "Pollutant", "Process", "Source type"]
    h = d.groupby(hk + ["monthID"], as_index=False).emissionQuant.sum().groupby(hk, as_index=False).emissionQuant.mean()
    h.rename(columns={"yearID": "Year", "hourID": "Hour", "emissionQuant": "Emission_g_per_day"}) \
        .to_csv(out / "moves_hourly.csv.gz", index=False)
    build_activity(folder, d, out)
    print("rows:", len(d), "| monthly total CO+NOx (billion g):", round(d.Emission_g.sum() / 1e9, 2))

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads")
