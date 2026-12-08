"""Pure-pandas helpers (no Streamlit) so the logic can be tested independently of the UI."""
import pandas as pd

STATES = ["California", "Florida", "Texas"]

def load():
    return pd.read_csv("data/moves_monthly.csv.gz"), pd.read_csv("data/moves_hourly.csv.gz")

def tot(df, by, value="Emission_g"):
    return df.groupby(by, as_index=False)[value].sum()

def share(df, by, within):
    t = tot(df, within + [by]); t["Share %"] = t.Emission_g / t.groupby(within).Emission_g.transform("sum") * 100
    return t

def yoy(m):
    t = tot(m, ["State", "County", "Pollutant", "Year"]).pivot_table(index=["State", "County", "Pollutant"], columns="Year", values="Emission_g")
    t["Change %"] = (t[2026] / t[2025] - 1) * 100
    return t.reset_index()

def monthly_cv(m):
    t = tot(m, ["State", "County", "Year", "Month", "Pollutant"])
    return t.groupby(["State", "Pollutant"]).Emission_g.agg(lambda s: s.std() / s.mean() * 100).reset_index(name="CV %")

def headlines(m, h):
    """Data-derived key findings, returned as short sentences."""
    out = []
    for p in ["CO", "NOx"]:
        c = tot(m[m.Pollutant == p], ["State", "County"]).sort_values("Emission_g", ascending=False)
        top = c.iloc[0]; tot_all = c.Emission_g.sum()
        out.append(f"{p}: {top.County} ({top.State}) is the largest of the nine counties, with "
                   f"{top.Emission_g / tot_all * 100:.1f}% of the combined 2025–2026 estimate.")
    for p in ["CO", "NOx"]:
        s = share(m[m.Pollutant == p], "Source type", ["Pollutant"])
        t = s[s["Source type"] == "Passenger truck"].iloc[0]
        out.append(f"Passenger trucks account for {t['Share %']:.1f}% of {p}.")
        f = share(m[m.Pollutant == p], "Fuel", ["Pollutant"]).set_index("Fuel")["Share %"]
        out.append(f"Diesel contributes {f.get('Diesel', 0):.1f}% of {p}; gasoline contributes {f.get('Gasoline', 0):.1f}%.")
        pr = share(m[m.Pollutant == p], "Process", ["Pollutant"]).set_index("Process")["Share %"]
        out.append(f"Start exhaust makes up {pr.get('Start exhaust', 0):.1f}% of {p}, running exhaust {pr.get('Running exhaust', 0):.1f}%.")
    y = yoy(m); g = y.groupby("Pollutant").apply(lambda d: (d[2026].sum() / d[2025].sum() - 1) * 100, include_groups=False)
    out.append(f"Between 2025 and 2026 the MOVES6 estimates fall by {abs(g['CO']):.1f}% for CO and {abs(g['NOx']):.1f}% for NOx across all nine counties.")
    hh = h[h["Day type"] == "Weekday"].groupby(["Pollutant", "Hour"]).Emission_g_per_day.sum().reset_index()
    for p in ["CO", "NOx"]:
        r = hh[hh.Pollutant == p].sort_values("Emission_g_per_day", ascending=False).iloc[0]
        out.append(f"{p}: the weekday peak is MOVES hour {int(r.Hour)} ({int(r.Hour) - 1:02d}:00–{int(r.Hour):02d}:00).")
    return out


COORDS = {"Los Angeles": (34.31, -118.23), "San Diego": (33.03, -116.74), "San Francisco": (37.76, -122.44),
          "Hillsborough": (27.90, -82.35), "Miami-Dade": (25.60, -80.50), "Orange": (28.51, -81.34),
          "Dallas": (32.77, -96.78), "Harris": (29.86, -95.39), "Travis": (30.33, -97.78)}   # approximate centres

def county_summary(m, h, county):
    """Plain-language findings for one county."""
    st_ = m[m.County == county].State.iloc[0]
    out = []
    for p in ["CO", "NOx"]:
        d = m[m.Pollutant == p]
        c = tot(d, ["State", "County"]); mine = c[c.County == county].Emission_g.iloc[0]
        rank = int((c.Emission_g > mine).sum()) + 1
        state_share = mine / c[c.State == st_].Emission_g.sum() * 100
        dc = d[d.County == county]
        sh = lambda col: share(dc, col, ["Pollutant"]).set_index(col)["Share %"]
        src, fuel, proc, road = sh("Source type"), sh("Fuel"), sh("Process"), sh("Road type")
        y = yoy(m); ch = y[(y.County == county) & (y.Pollutant == p)]["Change %"].iloc[0]
        hh = h[(h.County == county) & (h.Pollutant == p) & (h["Day type"] == "Weekday")].groupby("Hour").Emission_g_per_day.sum()
        pk = int(hh.idxmax())
        out.append(f"{p}: {mine / 1e9:.2f} billion g over 2025–2026, ranked {rank} of 9 counties and {state_share:.1f}% of the three-county {st_} total.")
        out.append(f"{p}: passenger trucks {src.get('Passenger truck', 0):.1f}%, diesel {fuel.get('Diesel', 0):.1f}%, start exhaust {proc.get('Start exhaust', 0):.1f}%; "
                   f"largest road type is {road.idxmax()} ({road.max():.1f}%).")
        out.append(f"{p}: estimated change 2025→2026 is {ch:+.1f}%; weekday peak at MOVES hour {pk} ({pk - 1:02d}:00–{pk:02d}:00).")
    return out

def county_report_html(m, h, county):
    st_ = m[m.County == county].State.iloc[0]
    rows = "".join(f"<li>{s}</li>" for s in county_summary(m, h, county))
    return (f"<html><head><meta charset='utf-8'><title>{county} county emissions summary</title>"
            "<style>body{font-family:Arial;max-width:800px;margin:2rem auto;line-height:1.5}h1{color:#1f3a5f}</style></head><body>"
            f"<h1>{county} County, {st_}: MOVES6 emission summary</h1>"
            "<p>Passenger cars and passenger trucks, CO and NOx, 2025–2026. Modelled estimates, not measurements.</p>"
            f"<ul>{rows}</ul><p><i>Source: MOVES6 output, thesis Eq. 3.1 weekday/weekend expansion.</i></p></body></html>")

def scenario(m, cut_truck=0, cut_car=0, cut_diesel=0, cut_start=0):
    """Illustrative what-if: multiplicative cuts applied to matching rows of the MOVES table (not a MOVES re-run)."""
    f = (1 - m["Source type"].map({"Passenger truck": cut_truck, "Passenger car": cut_car}).fillna(0) / 100) \
        * (1 - (m.Fuel == "Diesel") * cut_diesel / 100) * (1 - (m.Process == "Start exhaust") * cut_start / 100)
    s = m.assign(Scenario_g=m.Emission_g * f)
    t = s.groupby(["State", "Pollutant"], as_index=False)[["Emission_g", "Scenario_g"]].sum()
    t["Reduction %"] = (1 - t.Scenario_g / t.Emission_g) * 100
    return t


# ------------------------------------------------------------------ activity-based measures
def load_activity():
    return pd.read_csv("data/moves_intensity_cells.csv.gz"), pd.read_csv("data/moves_population.csv.gz")

def intensity(c, by, thesis=True):
    """Running-exhaust g/mile. thesis=True: mean of cell ratios (E/D per year-month-day type-county-source-fuel-road),
    which reproduces thesis Figures 4.18-4.19. thesis=False: total grams / total miles (VMT-weighted)."""
    c = c[c.D_mi > 0]
    if thesis:
        c = c.assign(r=c.E_g / c.D_mi)
        return c.groupby(by, as_index=False).r.mean().rename(columns={"r": "g/mile"})
    c = c.assign(Ew=c.E_g * c.Days, Dw=c.D_mi * c.Days)
    g = c.groupby(by, as_index=False)[["Ew", "Dw"]].sum(); g["g/mile"] = g.Ew / g.Dw
    return g[by + ["g/mile"]]

def vmt(c, by):
    """Vehicle miles travelled (miles), day-weighted, on-network roads."""
    d = c[c.Pollutant == "CO"].assign(Miles=lambda x: x.D_mi * x.Days)
    return d.groupby(by, as_index=False).Miles.sum()

ROAD_INFO = {1: ("Off-network", "Parking, idling and engine starts away from roads."),
             2: ("Rural restricted", "Rural interstates and freeways with controlled access."),
             3: ("Rural unrestricted", "Rural arterials, collectors and local roads."),
             4: ("Urban restricted", "Urban freeways and expressways with controlled access."),
             5: ("Urban unrestricted", "Urban arterials, collectors and local streets.")}
