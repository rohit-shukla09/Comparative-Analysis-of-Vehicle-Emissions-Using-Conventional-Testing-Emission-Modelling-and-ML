import json
import altair as alt
import pandas as pd
import streamlit as st
import insights as I
import visuals as V
from predictor import predict

st.set_page_config(page_title="Vehicle Emissions Analytics", page_icon="🚗", layout="wide")

NAVY, TEAL, ORANGE, GREY = "#1f3a5f", "#2a9d8f", "#e76f51", "#8d99ae"
STATE_COLORS = alt.Scale(domain=I.STATES, range=[NAVY, TEAL, ORANGE])
STATE_HEX = {"California": NAVY, "Florida": TEAL, "Texas": ORANGE}
st.markdown(f"""
<style>
.block-container {{padding-top: 1.2rem; max-width: 1280px;}}
.hero {{background: linear-gradient(120deg,{NAVY},#2b5d8a 60%,{TEAL}); color:#fff; padding:1.7rem 1.9rem; border-radius:14px; margin-bottom:1.1rem;}}
.hero h1 {{color:#fff; font-size:1.9rem; margin:0 0 .35rem 0;}}
.hero p {{color:#e3edf7; margin:0; font-size:1rem;}}
.kpi {{background:#f3f6fa; border-left:6px solid {TEAL}; padding:.9rem 1.1rem; border-radius:10px; height:100%;}}
.kpi .l {{color:#5b6b7b; font-size:.78rem; text-transform:uppercase; letter-spacing:.05em;}}
.kpi .v {{color:{NAVY}; font-size:1.8rem; font-weight:800; line-height:1.2;}}
.kpi .s {{color:#5b6b7b; font-size:.82rem;}}
.card {{background:#fff; border:1px solid #e3e9f0; border-top:4px solid {ORANGE}; padding:.9rem 1.1rem; border-radius:10px; height:100%; box-shadow:0 1px 3px rgba(0,0,0,.05);}}
.card .t {{font-weight:700; color:{NAVY}; margin-bottom:.2rem;}}
.card .b {{color:#334; font-size:.92rem;}}
.note {{background:#fff8e6; border-left:5px solid #f0b429; padding:.7rem 1rem; border-radius:6px; font-size:.88rem; color:#4a3b00; margin-top:.6rem;}}
</style>""", unsafe_allow_html=True)

@st.cache_data
def data():
    return I.load()
M, H = data()

@st.cache_data
def activity():
    return I.load_activity()
C, POP = activity()

def kpi(col, label, value, sub=""):
    col.markdown(f'<div class="kpi"><div class="l">{label}</div><div class="v">{value}</div><div class="s">{sub}</div></div>', unsafe_allow_html=True)
def card(col, title, body):
    col.markdown(f'<div class="card"><div class="t">{title}</div><div class="b">{body}</div></div>', unsafe_allow_html=True)
def note(t): st.markdown(f'<div class="note">{t}</div>', unsafe_allow_html=True)
def header(title, sub): st.markdown(f'<div class="hero"><h1>{title}</h1><p>{sub}</p></div>', unsafe_allow_html=True)
def bn(x): return f"{x / 1e9:,.2f}"
def state_cards(extra=True):
    cols = st.columns(3)
    for col, stt in zip(cols, I.STATES):
        d = M[M.State == stt]
        col.markdown(V.image_html("state", stt, 150), unsafe_allow_html=True)
        counties = ", ".join(sorted(d.County.unique()))
        col.markdown(f"**{stt}**  \n{counties}")
        if extra:
            col.caption(f"CO {bn(d[d.Pollutant == 'CO'].Emission_g.sum())} bn g · NOx {bn(d[d.Pollutant == 'NOx'].Emission_g.sum())} bn g (2025–26)")

def pollutant_picker(key): return st.radio("Pollutant", ["CO", "NOx"], horizontal=True, key=key)

PAGES = ["Overview", "State & county comparison", "County explorer & report", "Temporal patterns", "Vehicles, fuel & roads",
         "Road types", "Emission intensity (g/mile)", "Year-on-year change", "Scenario simulator", "Emission predictor (EPA)",
         "Methodology & limitations", "Data & downloads"]
page = st.sidebar.radio("Navigate", PAGES)
st.sidebar.markdown("---")
st.sidebar.caption("**Comparative Analysis of Vehicle Emissions Using Conventional Testing, Emission Modelling, and Machine Learning Approaches**  \n"
                   "Rohit Shukla · M.Sc. Data Science & Applied Statistics  \nDepartment of Statistics, CUSB · Supervisor: Dr. Indrajeet Kumar")

# ================================================================== Overview
if page == "Overview":
    header("Vehicle Emissions Analytics", "Modelled CO and NOx from passenger cars and trucks in nine US counties (MOVES6, 2025–2026), "
           "plus machine-learning prediction from EPA certification data.")
    y = I.yoy(M).groupby("Pollutant").apply(lambda d: (d[2026].sum() / d[2025].sum() - 1) * 100, include_groups=False)
    top = I.tot(M[M.Pollutant == "NOx"], "County").sort_values("Emission_g", ascending=False).iloc[0]
    trk = I.share(M[M.Pollutant == "NOx"], "Source type", ["Pollutant"]).set_index("Source type").loc["Passenger truck", "Share %"]
    c = st.columns(4)
    kpi(c[0], "CO, nine counties", f"{bn(M[M.Pollutant == 'CO'].Emission_g.sum())} bn g", f"{y['CO']:+.1f}% from 2025 to 2026")
    kpi(c[1], "NOx, nine counties", f"{bn(M[M.Pollutant == 'NOx'].Emission_g.sum())} bn g", f"{y['NOx']:+.1f}% from 2025 to 2026")
    kpi(c[2], "Passenger trucks, share of NOx", f"{trk:.0f}%", "of modelled NOx")
    kpi(c[3], "Largest NOx county", top.County, f"{top.Emission_g / M[M.Pollutant == 'NOx'].Emission_g.sum() * 100:.0f}% of the nine-county total")
    st.write("")
    state_cards()
    st.write("")
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Where the emissions are")
        p = st.radio("Pollutant", ["CO", "NOx"], horizontal=True, key="map_p")
        t = I.tot(M[M.Pollutant == p], ["State", "County"])
        t["lat"] = t.County.map(lambda k: I.COORDS[k][0]); t["lon"] = t.County.map(lambda k: I.COORDS[k][1])
        t["size"] = 25000 + 160000 * (t.Emission_g / t.Emission_g.max()) ** 0.5
        t["color"] = t.State.map(STATE_HEX)
        st.map(t, latitude="lat", longitude="lon", size="size", color="color", use_container_width=True)
        st.caption("Circle area grows with 2025–2026 emissions. Navy = California, teal = Florida, orange = Texas. Locations are approximate county centres.")
    with right:
        st.subheader("What the data show")
        s = I.headlines(M, H)
        card(st, "Concentrated in a few counties", s[0] + "<br>" + s[1])
        st.write("")
        card(st, "Trucks and gasoline dominate", s[2] + " " + s[5] + "<br>" + s[3])
        st.write("")
        card(st, "Cold starts matter", s[4] + " " + s[7])
        st.write("")
        card(st, "Evening peak", s[-2] + "<br>" + s[-1])
    st.subheader("Combined emissions by state")
    t = I.tot(M, ["State", "Pollutant"]); t["Billion g"] = t.Emission_g / 1e9
    st.altair_chart(alt.Chart(t).mark_bar().encode(x=alt.X("State:N", sort=I.STATES, title=None), y="Billion g:Q",
        color=alt.Color("State:N", scale=STATE_COLORS, legend=None), column=alt.Column("Pollutant:N", title=None),
        tooltip=["State", "Pollutant", alt.Tooltip("Billion g:Q", format=",.2f")]).properties(width=300, height=240))
    st.subheader("Machine-learning side of the thesis")
    a, b = st.columns(2)
    card(a, "CO model", "Random Forest, test R² 0.71 on EPA Procedure 21 certification data. Most influential predictors: certificate manufacturer, model year, "
         "make, displacement, curb weight, test fuel and number of gears.")
    card(b, "NOx model", "Histogram-Based Gradient Boosting, test R² 0.85. Most influential predictors: curb weight, emission standard, certificate manufacturer, "
         "displacement, model year and equivalent test weight.")
    note("MOVES6 values are modelled estimates for three selected counties per state, not complete state inventories. The EPA models describe certification tests, so the two sources are presented side by side and not compared numerically. Importance is predictive association, not causation.")

# ================================================================== County explorer
elif page == "County explorer & report":
    header("County explorer & report", "A one-page profile of any of the nine counties, with a downloadable summary.")
    county = st.selectbox("County", [f"{c}" for s in I.STATES for c in sorted(M[M.State == s].County.unique())],
                          format_func=lambda k: f"{k} ({M[M.County == k].State.iloc[0]})")
    d = M[M.County == county]
    stt = d.State.iloc[0]
    st.markdown(V.image_html("state", stt, 140), unsafe_allow_html=True)
    st.write("")
    c = st.columns(4)
    for col, p in zip(c[:2], ["CO", "NOx"]):
        kpi(col, f"{p}, 2025–26", f"{bn(d[d.Pollutant == p].Emission_g.sum())} bn g")
    y = I.yoy(M); y = y[y.County == county].set_index("Pollutant")["Change %"]
    kpi(c[2], "CO change 2025→26", f"{y['CO']:+.1f}%"); kpi(c[3], "NOx change 2025→26", f"{y['NOx']:+.1f}%")
    st.write("")
    st.subheader("Key findings")
    for s in I.county_summary(M, H, county): st.markdown(f"- {s}")
    t1, t2, t3 = st.tabs(["Monthly", "Vehicle & fuel mix", "Hourly profile"])
    with t1:
        mm = I.tot(d, ["Pollutant", "Year", "Month"]); mm["Million g"] = mm.Emission_g / 1e6
        for col, p in zip(st.columns(2), ["CO", "NOx"]):
            col.altair_chart(alt.Chart(mm[mm.Pollutant == p]).mark_line(point=True).encode(x="Month:O", y="Million g:Q", color=alt.Color("Year:N"),
                tooltip=["Year", "Month", alt.Tooltip("Million g:Q", format=",.0f")]).properties(title=f"{p} (million g per month)", height=260), use_container_width=True)
    with t2:
        dim = st.selectbox("Breakdown", ["Source type", "Fuel", "Road type", "Process"], key="cdim")
        mx = I.share(d, dim, ["Pollutant"])
        st.altair_chart(alt.Chart(mx).mark_bar().encode(x=alt.X("Pollutant:N", title=None), y=alt.Y("Share %:Q", stack="zero"),
            color=f"{dim}:N", tooltip=["Pollutant", dim, alt.Tooltip("Share %:Q", format=".1f")]).properties(height=340, width=420))
    with t3:
        hh = H[H.County == county].groupby(["Pollutant", "Day type", "Hour"], as_index=False).Emission_g_per_day.sum()
        hh["Million g per day"] = hh.Emission_g_per_day / 1e6
        for col, p in zip(st.columns(2), ["CO", "NOx"]):
            col.altair_chart(alt.Chart(hh[hh.Pollutant == p]).mark_line(point=True).encode(x=alt.X("Hour:O", title="MOVES hour (1 = 00:00–01:00)"), y="Million g per day:Q",
                color=alt.Color("Day type:N", scale=alt.Scale(range=[NAVY, ORANGE])), tooltip=["Day type", "Hour", alt.Tooltip("Million g per day:Q", format=",.1f")]
                ).properties(title=f"{p} (representative day)", height=260), use_container_width=True)
    st.download_button("Download county summary (HTML, print to PDF from browser)", I.county_report_html(M, H, county).encode(),
                       f"{county.replace(' ', '_')}_emission_summary.html", "text/html")

# ================================================================== Comparison
elif page == "State & county comparison":
    header("State & county comparison", "How emissions are distributed across the nine selected counties.")
    state_cards(extra=False)
    st.write("")
    p = pollutant_picker("p1")
    yr = st.selectbox("Year", ["2025 + 2026", 2025, 2026])
    d = M[M.Pollutant == p] if yr == "2025 + 2026" else M[(M.Pollutant == p) & (M.Year == yr)]
    t = I.tot(d, ["State", "County"]); t["Billion g"] = t.Emission_g / 1e9
    t["Share of state %"] = t.Emission_g / t.groupby("State").Emission_g.transform("sum") * 100
    st.altair_chart(alt.Chart(t).mark_bar().encode(y=alt.Y("County:N", sort="-x", title=None), x="Billion g:Q",
        color=alt.Color("State:N", scale=STATE_COLORS), tooltip=["State", "County", alt.Tooltip("Billion g:Q", format=",.2f"),
        alt.Tooltip("Share of state %:Q", format=".1f")]).properties(height=360), use_container_width=True)
    a, b = st.columns(2)
    a.subheader("State totals"); a.dataframe(t.groupby("State", as_index=False)["Billion g"].sum().round(2), hide_index=True, use_container_width=True)
    b.subheader("County table"); b.dataframe(t[["State", "County", "Billion g", "Share of state %"]].round(2), hide_index=True, use_container_width=True)

# ================================================================== Temporal
elif page == "Temporal patterns":
    header("Temporal patterns", "Monthly totals (weekday/weekend expanded, thesis Eq. 3.1) and representative-day hourly profiles.")
    p = pollutant_picker("p2")
    mt = I.tot(M[M.Pollutant == p], ["State", "Year", "Month"]); mt["Million g"] = mt.Emission_g / 1e6
    st.subheader("Monthly emissions")
    st.altair_chart(alt.Chart(mt).mark_line(point=True).encode(x="Month:O", y="Million g:Q", color=alt.Color("State:N", scale=STATE_COLORS),
        strokeDash="Year:N", tooltip=["State", "Year", "Month", alt.Tooltip("Million g:Q", format=",.0f")]).properties(height=340), use_container_width=True)
    cv = I.monthly_cv(M); cv = cv[cv.Pollutant == p]
    st.caption("Coefficient of variation of county-month totals (thesis Table 4.2):")
    st.dataframe(cv[["State", "CV %"]].round(2), hide_index=True)
    st.subheader("Hourly profile (representative day)")
    c1, c2 = st.columns(2)
    scope = c1.selectbox("Area", ["All nine counties"] + I.STATES); yr = c2.selectbox("Year", [2025, 2026], key="hy")
    hh = H[(H.Pollutant == p) & (H.Year == yr)]
    if scope != "All nine counties": hh = hh[hh.State == scope]
    hh = hh.groupby(["Day type", "Hour"], as_index=False).Emission_g_per_day.sum(); hh["Million g per day"] = hh.Emission_g_per_day / 1e6
    st.altair_chart(alt.Chart(hh).mark_line(point=True).encode(x=alt.X("Hour:O", title="MOVES hour (1 = 00:00–01:00)"), y="Million g per day:Q",
        color=alt.Color("Day type:N", scale=alt.Scale(range=[NAVY, ORANGE])), tooltip=["Day type", "Hour", alt.Tooltip("Million g per day:Q", format=",.1f")]).properties(height=340), use_container_width=True)
    note("These profiles describe modelled emissions by hour. They are not measurements of traffic congestion.")

# ================================================================== Vehicles
elif page == "Vehicles, fuel & roads":
    header("Vehicles, fuel & roads", "Contribution of vehicle type, fuel, road type and emission process.")
    p = pollutant_picker("p3")
    dim = st.selectbox("Breakdown", ["Source type", "Fuel", "Road type", "Process"])
    by = st.selectbox("Compare across", ["State", "County"])
    mode = st.radio("Display", ["Share of total (%)", "Billion g"], horizontal=True)
    t = I.share(M[M.Pollutant == p], dim, [by]); t["Billion g"] = t.Emission_g / 1e9
    yf = "Share %" if mode.startswith("Share") else "Billion g"
    st.altair_chart(alt.Chart(t).mark_bar().encode(x=alt.X(f"{by}:N", title=None), y=alt.Y(f"{yf}:Q", stack="zero"), color=f"{dim}:N",
        tooltip=[by, dim, alt.Tooltip("Share %:Q", format=".1f"), alt.Tooltip("Billion g:Q", format=",.2f")]).properties(height=420), use_container_width=True)
    st.dataframe(t[[by, dim, "Billion g", "Share %"]].round(2), hide_index=True, use_container_width=True)
    if dim == "Fuel":
        note("Electricity shows zero tailpipe CO and NOx. This is not life-cycle emissions, since power generation is outside this tailpipe comparison.")

# ================================================================== Road types
elif page == "Road types":
    header("Road types", "MOVES6 splits activity into five road types. Here is what each looks like and how much it contributes.")
    c1, c2 = st.columns(2)
    p = c1.radio("Pollutant", ["CO", "NOx"], horizontal=True, key="rt_p")
    scope = c2.selectbox("Area", ["All nine counties"] + I.STATES, key="rt_s")
    mm = M[M.Pollutant == p]; cc = C[C.Pollutant == p]
    if scope != "All nine counties": mm = mm[mm.State == scope]; cc = cc[cc.State == scope]
    em = mm.groupby("Road type").Emission_g.sum(); em_sh = em / em.sum() * 100
    cc = cc.assign(Dw=cc.D_mi * cc.Days, Ew=cc.E_g * cc.Days)
    vm = cc.groupby("Road type").Dw.sum(); vm_sh = vm / vm.sum() * 100
    gpm = cc.groupby("Road type").apply(lambda x: x.Ew.sum() / x.Dw.sum(), include_groups=False)
    cols = st.columns(5)
    for col, (rid, (name, desc)) in zip(cols, I.ROAD_INFO.items()):
        col.markdown(V.image_html("road", rid, 110), unsafe_allow_html=True)
        col.markdown(f"**{name}**")
        col.caption(desc)
        col.markdown(f"{em_sh.get(name, 0):.1f}% of {p}  \n" + (f"{vm_sh.get(name, 0):.1f}% of miles" if rid > 1 else "no road miles"))
    st.write("")
    sh = pd.concat([em_sh.rename("Share %").reset_index().assign(Measure="Share of emissions"),
                    vm_sh.rename("Share %").reset_index().assign(Measure="Share of miles")])
    order = [v[0] for v in I.ROAD_INFO.values()]
    st.altair_chart(alt.Chart(sh).mark_bar().encode(x=alt.X("Measure:N", title=None, axis=alt.Axis(labels=False)), y=alt.Y("Share %:Q"),
        color=alt.Color("Measure:N", scale=alt.Scale(range=[NAVY, TEAL])), column=alt.Column("Road type:N", sort=order, title=None),
        tooltip=["Road type", "Measure", alt.Tooltip("Share %:Q", format=".1f")]).properties(width=120, height=260))
    top_e = em_sh.idxmax(); top_v = vm_sh.idxmax()
    off = em_sh.get("Off-network", 0)
    st.markdown(f"- {top_e} roads contribute the largest share of {p} ({em_sh.max():.1f}%); {top_v} roads carry the most miles ({vm_sh.max():.1f}%).")
    st.markdown(f"- Off-network activity (parking, idling, starts) contributes {off:.1f}% of {p} without any road miles.")
    fmt = ".2f" if p == "CO" else ".3f"
    if len(gpm):
        st.markdown("- Running-exhaust rate (total grams ÷ total miles) by road type, g/mile: " + ", ".join(f"{k} {format(v, fmt)}" for k, v in gpm.items()) + ".")
    note("Illustrations are drawings for orientation. To use real photographs, put road_1.jpg to road_5.jpg in the images folder. "
         "Road-type shares are model results for the selected counties, not measured traffic counts.")

# ================================================================== Intensity
elif page == "Emission intensity (g/mile)":
    header("Emission intensity (g/mile)", "Running-exhaust grams per mile for passenger cars and trucks, plus the mileage and vehicle population behind them.")
    method = st.radio("Method", ["Thesis method (reproduces Figures 4.18–4.19)", "Mileage-weighted fleet average"], horizontal=True)
    thesis = method.startswith("Thesis")
    st.caption("Thesis method: average of cell-level ratios (Eq. 3.2). Mileage-weighted: total grams divided by total miles.")
    t1, t2, t3 = st.tabs(["By county & vehicle type", "By road type", "Mileage & vehicles"])
    with t1:
        for col, p in zip(st.columns(2), ["CO", "NOx"]):
            g = I.intensity(C[C.Pollutant == p], ["State", "County", "Source type"], thesis)
            order = [k for s_ in I.STATES for k in sorted(M[M.State == s_].County.unique())]
            col.altair_chart(alt.Chart(g).mark_bar().encode(x=alt.X("County:N", sort=order, title=None), y=alt.Y("g/mile:Q", title=f"{p} g/mile"),
                color=alt.Color("Source type:N", scale=alt.Scale(range=[NAVY, ORANGE])), xOffset="Source type:N",
                tooltip=["State", "County", "Source type", alt.Tooltip("g/mile:Q", format=".3f")]).properties(title=f"{p} intensity", height=300), use_container_width=True)
        tab = I.intensity(C, ["State", "County", "Source type", "Pollutant"], thesis).pivot_table(index=["State", "County"], columns=["Pollutant", "Source type"], values="g/mile")
        st.dataframe(tab.round(3), use_container_width=True)
    with t2:
        ids = {v[0]: k for k, v in I.ROAD_INFO.items()}
        for col, p in zip(st.columns(2), ["CO", "NOx"]):
            g = I.intensity(C[C.Pollutant == p], ["Road type", "Source type"], thesis)
            col.altair_chart(alt.Chart(g).mark_bar().encode(x=alt.X("Road type:N", sort=[v[0] for k, v in I.ROAD_INFO.items() if k > 1], title=None), y=alt.Y("g/mile:Q", title=f"{p} g/mile"),
                color=alt.Color("Source type:N", scale=alt.Scale(range=[NAVY, ORANGE])), tooltip=["Road type", "Source type", alt.Tooltip("g/mile:Q", format=".3f")]).properties(title=f"{p} by road type", height=300), use_container_width=True)
        rc = st.columns(4)
        for col, rid in zip(rc, [2, 3, 4, 5]):
            col.markdown(V.image_html("road", rid, 90), unsafe_allow_html=True); col.caption(I.ROAD_INFO[rid][0])
    with t3:
        v = I.vmt(C, ["State", "County", "Year"]); v["Billion miles"] = v.Miles / 1e9
        st.subheader("Vehicle miles travelled")
        st.altair_chart(alt.Chart(v).mark_bar().encode(x=alt.X("County:N", sort="-y", title=None), y="Billion miles:Q", color=alt.Color("State:N", scale=STATE_COLORS),
            xOffset="Year:N", opacity=alt.Opacity("Year:N"), tooltip=["State", "County", "Year", alt.Tooltip("Billion miles:Q", format=".2f")]).properties(height=300), use_container_width=True)
        st.subheader("Vehicle population")
        pp = POP.groupby(["County", "Year", "Fuel"], as_index=False).Population.sum(); pp = pp[pp.Year == 2026]
        st.altair_chart(alt.Chart(pp).mark_bar().encode(x=alt.X("County:N", sort="-y", title=None), y=alt.Y("Population:Q", title="Vehicles (2026)"), color="Fuel:N",
            tooltip=["County", "Fuel", alt.Tooltip("Population:Q", format=",.0f")]).properties(height=300), use_container_width=True)
        fm = C[C.Pollutant == "CO"].assign(Miles=lambda x: x.D_mi * x.Days).groupby("Fuel").Miles.sum(); fm = fm / fm.sum() * 100
        st.write("Share of miles by fuel: " + ", ".join(f"{k} {v:.1f}%" for k, v in fm.items()))
    note("The two methods answer different questions. The thesis method gives every cell (month, day type, fuel, road type) equal weight, so low-mileage cells "
         "such as diesel and E85, and zero-emission electric cells, count as much as gasoline. The mileage-weighted rate reflects how the fleet actually drives. "
         "Both are running-exhaust only and exclude off-network activity.")

# ================================================================== YoY
elif page == "Year-on-year change":
    header("Year-on-year change, 2025 → 2026", "Absolute levels and percentage change for each county.")
    p = pollutant_picker("p4")
    t = I.yoy(M); t = t[t.Pollutant == p].rename(columns={2025: "y2025", 2026: "y2026"}).copy()
    t["2025"] = t.y2025 / 1e6; t["2026"] = t.y2026 / 1e6
    order = alt.EncodingSortField(field="2025", order="descending")
    base = alt.Chart(t).encode(y=alt.Y("County:N", sort=order, title=None))
    chart = base.mark_rule(color=GREY, strokeWidth=3).encode(x=alt.X("2026:Q", title="Million g"), x2="2025:Q") \
        + base.mark_circle(size=140, color=NAVY).encode(x="2025:Q", tooltip=["State", "County", alt.Tooltip("2025:Q", format=",.0f")]) \
        + base.mark_circle(size=140, color=ORANGE).encode(x="2026:Q", tooltip=["State", "County", alt.Tooltip("2026:Q", format=",.0f"), alt.Tooltip("Change %:Q", format=".2f")])
    st.altair_chart(chart.properties(height=360), use_container_width=True)
    st.caption("Navy dot = 2025, orange dot = 2026. The line shows the reduction.")
    c = t[["State", "County", "2025", "2026", "Change %"]].sort_values("2025", ascending=False)
    st.dataframe(c.style.format({"2025": "{:,.0f}", "2026": "{:,.0f}", "Change %": "{:.2f}"}), hide_index=True, use_container_width=True)
    note("The reductions are what MOVES6 produces under the chosen simulation inputs. They do not by themselves show that any specific policy or fleet change caused them.")

# ================================================================== Scenario
elif page == "Scenario simulator":
    header("Scenario simulator", "Explore how targeted reductions would change the nine-county totals.")
    c = st.columns(4)
    ct = c[0].slider("Passenger-truck emissions cut (%)", 0, 100, 20)
    cc = c[1].slider("Passenger-car emissions cut (%)", 0, 100, 0)
    cd = c[2].slider("Diesel emissions cut (%)", 0, 100, 0)
    cs = c[3].slider("Start-exhaust cut (%)", 0, 100, 0)
    r = I.scenario(M, ct, cc, cd, cs)
    k = st.columns(2)
    for col, p in zip(k, ["CO", "NOx"]):
        x = r[r.Pollutant == p]; kpi(col, f"{p} reduction, nine counties", f"{(1 - x.Scenario_g.sum() / x.Emission_g.sum()) * 100:.1f}%",
                                       f"{bn(x.Emission_g.sum() - x.Scenario_g.sum())} bn g avoided over 2025–2026")
    st.write("")
    long = r.melt(["State", "Pollutant"], ["Emission_g", "Scenario_g"], "Case", "g")
    long["Case"] = long.Case.map({"Emission_g": "Baseline", "Scenario_g": "Scenario"}); long["Billion g"] = long.g / 1e9
    st.altair_chart(alt.Chart(long).mark_bar().encode(x=alt.X("Case:N", title=None, sort=["Baseline", "Scenario"]), y="Billion g:Q", color=alt.Color("Case:N", scale=alt.Scale(domain=["Baseline", "Scenario"], range=[NAVY, TEAL])),
        column=alt.Column("State:N", title=None), row=alt.Row("Pollutant:N", title=None), tooltip=["State", "Pollutant", "Case", alt.Tooltip("Billion g:Q", format=",.2f")]).properties(width=150, height=140))
    note("This is an illustrative what-if: the percentage cuts are applied directly to the matching MOVES6 rows. It is not a new MOVES6 run, and it does not model how such cuts could be achieved or any rebound in activity.")

# ================================================================== Predictor
elif page == "Emission predictor (EPA)":
    header("Emission predictor (EPA certification data)", "CO → Random Forest · NOx → Histogram-Based Gradient Boosting, trained on Test Procedure 21.")
    opts = json.load(open("options.json")); ref = pd.read_csv("epa_p21_reference.csv")

    def vehicle_form(k):
        mfr = st.selectbox("Certificate manufacturer", opts["Certificate Manufacturer Name"], key=k + "m")
        make = st.selectbox("Vehicle make", opts["make_by_manufacturer"].get(mfr, opts["Represented Test Vehicle Make"]), key=k + "k")
        vclass = st.selectbox("Vehicle class", opts["Vehicle Class"], key=k + "c")
        a, b = st.columns(2)
        hyb = a.selectbox("Hybrid?", opts["Hybrid Yes/No?"], key=k + "h")
        trans = b.selectbox("Transmission", opts["Transmission Type"], key=k + "t")
        gears = a.number_input("Gears", 1, 10, 8, key=k + "g")
        tf = opts["Test Fuel"]; fuel = b.selectbox("Test fuel code", tf, index=tf.index("61") if "61" in tf else 0, key=k + "f")
        std = st.selectbox("Emission standard", opts["Emission Standard Level Description"], key=k + "s")
        region = a.selectbox("Region", opts["Certification Region"], key=k + "r")
        year = b.slider("Model year", 2014, 2027, 2023, key=k + "y")
        disp = a.number_input("Displacement (L)", 1.0, 6.4, 2.5, 0.1, key=k + "d")
        curb = b.number_input("Curb weight (lbs)", 2500, 9300, 4000, 50, key=k + "w")
        etw = st.number_input("Equivalent test weight (lbs)", 2875, 9500, 4250, 125, key=k + "e")
        return {"Model Year": year, "Displacement (L)": disp, "Curb Weight (lbs.)": curb, "Equivalent Test Weight (lbs.)": etw,
                "Number of Gears": gears, "Certificate Manufacturer Name": mfr, "Represented Test Vehicle Make": make, "Vehicle Class": vclass,
                "Hybrid Yes/No?": hyb, "Transmission Type": trans, "Test Fuel": fuel, "Emission Standard Level Description": std, "Certification Region": region}

    tab1, tab2, tab3 = st.tabs(["Single vehicle", "Compare two vehicles", "Model performance"])
    with tab1:
        l, r = st.columns([2, 3])
        with l: v = vehicle_form("A")
        with st.spinner("Loading models (the first run may take a minute while they are prepared for your Python version)..."):
            co, co_lo, co_hi = predict("CO", **v); nx, nx_lo, nx_hi = predict("NOx", **v)
        with r:
            a, b = st.columns(2)
            kpi(a, "Predicted CO", f"{co:.3f}", f"approx. 90% band {co_lo:.3f} – {co_hi:.3f}")
            kpi(b, "Predicted NOx", f"{nx:.4f}", f"approx. 90% band {nx_lo:.4f} – {nx_hi:.4f}")
            peers = ref[ref["Vehicle Class"] == v["Vehicle Class"]]
            pc = (peers["CO"].dropna() < co).mean() * 100; pn = (peers["NOX"].dropna() < nx).mean() * 100
            st.write(f"Within certification records of class {v['Vehicle Class']}, this vehicle's predicted CO is higher than {pc:.0f}% of records and its predicted NOx is higher than {pn:.0f}%.")
            sweep = pd.DataFrame([{"Model year": yy, "CO": predict("CO", **{**v, "Model Year": yy})[0], "NOx": predict("NOx", **{**v, "Model Year": yy})[0]} for yy in range(2014, 2028)])
            s1, s2 = st.columns(2)
            s1.altair_chart(alt.Chart(sweep).mark_line(point=True, color=NAVY).encode(x="Model year:O", y="CO:Q").properties(title="CO by model year (other inputs fixed)", height=230), use_container_width=True)
            s2.altair_chart(alt.Chart(sweep).mark_line(point=True, color=ORANGE).encode(x="Model year:O", y="NOx:Q").properties(title="NOx by model year (other inputs fixed)", height=230), use_container_width=True)
    with tab2:
        l, r = st.columns(2)
        with l: st.markdown("**Vehicle A**"); va = vehicle_form("CA")
        with r: st.markdown("**Vehicle B**"); vb = vehicle_form("CB")
        pa = {p: predict(p, **va)[0] for p in ["CO", "NOx"]}; pb = {p: predict(p, **vb)[0] for p in ["CO", "NOx"]}
        k = st.columns(2)
        for col, p, f in zip(k, ["CO", "NOx"], ["{:.3f}", "{:.4f}"]):
            diff = (pb[p] / pa[p] - 1) * 100 if pa[p] > 0 else float("nan")
            kpi(col, f"{p}: A vs B", f"{f.format(pa[p])} vs {f.format(pb[p])}", f"B is {diff:+.0f}% relative to A")
        cmp_ = pd.DataFrame([{"Vehicle": n, "Pollutant": p, "Predicted": pr[p]} for n, pr in [("A", pa), ("B", pb)] for p in ["CO", "NOx"]])
        for col, p in zip(st.columns(2), ["CO", "NOx"]):
            col.altair_chart(alt.Chart(cmp_[cmp_.Pollutant == p]).mark_bar().encode(x=alt.X("Vehicle:N", title=None), y=alt.Y("Predicted:Q", title=f"Predicted {p}"),
                color=alt.Color("Vehicle:N", scale=alt.Scale(domain=["A", "B"], range=[NAVY, ORANGE]), legend=None)).properties(height=240), use_container_width=True)
    with tab3:
        st.dataframe(pd.DataFrame([["CO", "Procedure 21", "Random Forest", 0.2024, 0.1960, 0.7103], ["NOx", "Procedure 21", "Hist. Gradient Boosting", 0.009098, 0.007699, 0.8516],
            ["CO", "All procedures", "Random Forest", 0.5972, 0.5218, 0.7311], ["NOx", "All procedures", "Random Forest", 0.008036, 0.009671, 0.6671]],
            columns=["Pollutant", "Dataset", "Selected model", "CV RMSE", "Test RMSE", "Test R²"]), hide_index=True, use_container_width=True)
        st.markdown("Selection used mean grouped 5-fold CV RMSE, grouped by Certified Test Group. Metrics are those reported in the thesis (Tables 4.6 and 4.7).")
        st.markdown("**Most influential predictors (permutation importance, thesis Sections 4.4.2 and 4.4.4).** CO: certificate manufacturer, model year, make, displacement, curb weight, test fuel, number of gears. "
                    "NOx: curb weight, emission standard, certificate manufacturer, displacement, model year, equivalent test weight.")
    note("Predictions reflect patterns in certification test data, not on-road emissions, and are associations, not causal effects. Values are in the units recorded in the analysed workbook. Accuracy is lower for rare, high-emitting vehicles.")

# ================================================================== Methodology
elif page == "Methodology & limitations":
    header("Methodology & limitations", "How the numbers in this site were produced.")
    st.markdown("""
**MOVES6 component.** Nine counties (California: Los Angeles, San Diego, San Francisco; Florida: Hillsborough, Miami-Dade, Orange;
Texas: Dallas, Harris, Travis), 2025 and 2026, CO and NOx, passenger cars and passenger trucks. Output rows are representative weekday and weekend
hours. Monthly emissions are expanded as **E = N<sub>weekday</sub>·E<sub>weekday</sub> + N<sub>weekend</sub>·E<sub>weekend</sub>** (thesis Eq. 3.1)
and then summed. The totals reproduced here match thesis Tables 4.1–4.3.

**EPA component.** Light-duty certification records for Test Procedure 21 (CO: 3,862 records / 1,441 test groups; NOx: 3,847 / 1,437).
Models were compared with grouped cross-validation by Certified Test Group, and the lowest mean CV RMSE was selected.
""", unsafe_allow_html=True)
    st.subheader("Limitations")
    st.markdown("""
- County totals are not complete state inventories, and the two data sources are not on a common measurement scale.
- g/mile covers running exhaust on roads only; starts and off-network emissions have no matching mileage, and the thesis method and the mileage-weighted method give different values.
- Vehicle illustrations are drawings; add photos to the images folder to replace them.
- MOVES6 values are modelled estimates conditional on the simulation inputs; year-on-year decreases are not causal evidence.
- The scenario simulator applies percentage cuts to model output and is illustrative only.
- EPA predictions describe certification tests rather than real-world driving, and errors are larger for high emitters.
- Permutation importance shows predictive association, not causation.
""")

# ================================================================== Data
else:
    header("Data & downloads", "Aggregated tables behind every chart.")
    f = st.multiselect("Filter state", I.STATES, default=I.STATES)
    d = M[M.State.isin(f)]
    st.dataframe(d.head(500), use_container_width=True)
    st.download_button("Download monthly table (CSV)", d.to_csv(index=False).encode(), "moves_monthly.csv", "text/csv")
    st.download_button("Download intensity cells (CSV)", C.to_csv(index=False).encode(), "moves_intensity_cells.csv", "text/csv")
    st.download_button("Download vehicle population (CSV)", POP.to_csv(index=False).encode(), "moves_population.csv", "text/csv")
    st.download_button("Download hourly table (CSV)", H.to_csv(index=False).encode(), "moves_hourly.csv", "text/csv")
