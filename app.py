import time
import html
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="TRACE | Root-Cause Intelligence", page_icon="◈", layout="wide")

# --------------------------------------------------
# DATA SOURCES (same files as the original project)
# --------------------------------------------------
ROOT = Path(__file__).resolve().parent

PATHS = {
    "detections": [ROOT / "detections.csv", ROOT / "data" / "detections.csv", ROOT / "outputs" / "detections.csv"],
    "ranking": [ROOT / "root_cause_ranking.csv", ROOT / "reports" / "root_cause_ranking.csv", ROOT / "outputs" / "root_cause_ranking.csv"],
    "features": [ROOT / "features.csv", ROOT / "data" / "features.csv"],
}

SERVICES = ["api", "order", "payment", "inventory"]
EDGES = [("api", "order"), ("order", "payment"), ("order", "inventory")]
POS = {"api": (110, 150), "order": (330, 150), "payment": (570, 70), "inventory": (570, 230)}
C = {"cyan": "#42d9e8", "red": "#ff405d", "green": "#35d39a", "amber": "#ffbd59", "muted": "#8a9bb3"}
esc = html.escape


@st.cache_data(ttl=20)
def read_csv(path, modified):
    return pd.read_csv(path)


def load(key):
    for path in PATHS[key]:
        if path.exists():
            try:
                return read_csv(str(path), path.stat().st_mtime), path
            except Exception as error:
                st.error(f"Cannot read {path.name}: {error}")
    return None, None


def find_col(df, names):
    if df is None:
        return None
    columns = {str(c).lower().strip().replace(" ", "_"): c for c in df.columns}
    for name in names:
        if name in columns:
            return columns[name]
    for key, value in columns.items():
        if any(name in key for name in names):
            return value
    return None


def flag_mask(series):
    if pd.api.types.is_numeric_dtype(series):
        return series.fillna(0) != 0
    return series.astype(str).str.lower().isin(["true", "yes", "anomaly", "1", "-1"])


def norm(s):
    return s.astype(str).str.lower().str.strip()


det, det_path = load("detections")
rank, rank_path = load("ranking")
features, feat_path = load("features")

service_col = find_col(det, ["service", "service_name", "node"])
flag_col = find_col(det, ["is_anomaly", "anomaly", "anomaly_flag", "detected", "prediction"])
time_col = find_col(det, ["timestamp", "datetime", "event_time", "time", "minute"])
score_col = find_col(rank, ["root_cause_score", "anomaly_score", "risk_score", "score", "strength"])
rank_service_col = find_col(rank, ["service", "service_name", "node"])

flags = flag_mask(det[flag_col]) if det is not None and flag_col else None
svc_counts = (
    norm(det.loc[flags, service_col]).value_counts().to_dict()
    if flags is not None and service_col else {}
)
affected = set(svc_counts)
anomaly_count = int(flags.sum()) if flags is not None else 0
total_rows = len(det) if det is not None else 0

R = None
if rank is not None and not rank.empty:
    R = rank.copy()
    if score_col:
        R["_score"] = pd.to_numeric(R[score_col], errors="coerce")
        R = R.sort_values("_score", ascending=False, na_position="last")
    R = R.reset_index(drop=True)

score_map = dict(zip(norm(R[rank_service_col]), R["_score"])) if R is not None and rank_service_col and score_col else {}
lead = str(R.iloc[0][rank_service_col]).lower().strip() if R is not None and rank_service_col else None

D = None
if det is not None and time_col:
    D = det.copy()
    D["_time"] = pd.to_datetime(D[time_col], errors="coerce")
    D = D.dropna(subset=["_time"]).sort_values("_time")
    if D.empty:
        D = None
    else:
        if flag_col:
            D["_flag"] = flag_mask(D[flag_col]).astype(int)
        if service_col:
            D["_svc"] = norm(D[service_col])


# --------------------------------------------------
# STYLE
# --------------------------------------------------
def H(markup):
    """Render HTML safely: collapse lines so Markdown never turns indents into code blocks."""
    st.markdown(" ".join(l.strip() for l in markup.strip().splitlines() if l.strip()), unsafe_allow_html=True)


st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');
:root{--bg:#060a12;--panel:#0d1724;--line:#1f3045;--text:#e6eef8;--muted:#8a9bb3;--cyan:#42d9e8;--red:#ff405d;--green:#35d39a;--amber:#ffbd59}
.stApp{background:radial-gradient(1100px 520px at 8% -12%,rgba(66,217,232,.11),transparent 60%),radial-gradient(800px 460px at 105% 0%,rgba(255,64,93,.07),transparent 60%),var(--bg);color:var(--text)}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
 background-image:linear-gradient(rgba(66,217,232,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(66,217,232,.045) 1px,transparent 1px);
 background-size:46px 46px;animation:drift 40s linear infinite;
 -webkit-mask-image:radial-gradient(ellipse at 50% 0%,#000 25%,transparent 75%);mask-image:radial-gradient(ellipse at 50% 0%,#000 25%,transparent 75%)}
@keyframes drift{to{background-position:46px 46px}}
.stApp p,.stApp label,.stApp div,.stApp h1,.stApp h2,.stApp h3,.stApp button,.stApp span:not([data-testid="stIconMaterial"]){font-family:'IBM Plex Sans',sans-serif}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#08111c;border-right:1px solid var(--line)}
.block-container{padding-top:1.2rem;max-width:1480px}
.mono{font-family:'IBM Plex Mono',monospace!important}
.brand{font-size:30px;font-weight:700;letter-spacing:-.03em;line-height:1.1}
.brand b{color:var(--cyan)}
.sub{color:var(--muted);font-size:13px;margin-top:4px}
.live{display:inline-flex;gap:8px;align-items:center;padding:7px 12px;border:1px solid #23485a;border-radius:99px;color:#bff7f7;font-size:12px}
.dot{width:7px;height:7px;background:var(--green);border-radius:50%;animation:glow 1.6s infinite}
@keyframes glow{50%{box-shadow:0 0 0 7px #35d39a00,0 0 12px #35d39a}}
.ticker{overflow:hidden;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:14px 0 18px;padding:7px 0;background:#08111ccc}
.ticker-track{display:flex;width:max-content;animation:tick 45s linear infinite}
.ticker-track span{font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:#9fb6cf;white-space:pre}
@keyframes tick{to{transform:translateX(-50%)}}
.card{background:linear-gradient(150deg,#122236,#0b1522);border:1px solid var(--line);border-radius:14px;padding:16px;min-height:108px}
.lbl{font-size:12px;color:var(--muted)}
.val{font-family:'IBM Plex Mono',monospace;font-size:27px;font-weight:500;margin-top:6px;overflow-wrap:anywhere}
.note{font-size:12px;color:var(--muted);margin-top:4px}
.panel{background:linear-gradient(150deg,#0f1c2c,#0a131f);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:10px 0 14px}
.panel h4{margin:0;font-size:15px;font-weight:600}
.svc-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-top:6px}
.svc{border:1px solid #284058;border-radius:12px;padding:10px 12px;background:#0c1826}
.svc.bad{border-color:var(--red);animation:alert 1.8s infinite}
@keyframes alert{50%{box-shadow:0 0 22px #ff405d55}}
.svc .n{font-family:'IBM Plex Mono',monospace;font-size:13px}
.svc .s{font-size:11.5px;color:var(--muted);margin-top:3px}
.steps{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
.step{border:1px solid var(--line);border-radius:12px;padding:12px;background:#0b1522;animation:active 7.5s infinite}
.step i{font-style:normal;font-family:'IBM Plex Mono',monospace;color:var(--cyan);font-size:12px}
.step div{font-weight:600;margin:4px 0 2px}
@keyframes active{0%,18%{border-color:var(--cyan);box-shadow:0 0 18px #42d9e833}22%,100%{border-color:var(--line);box-shadow:none}}
.rc{display:flex;gap:14px;align-items:center;border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:8px 0;background:#0c1726}
.rc.top{border-color:#ff405d88;background:linear-gradient(120deg,#2a1220,#0c1726 55%)}
.rc-rank{font-family:'IBM Plex Mono',monospace;font-size:22px;color:var(--muted);width:42px}
.rc.top .rc-rank{color:var(--red)}
.rc-body{flex:1}
.rc-top{display:flex;justify-content:space-between;gap:10px;font-weight:700;font-size:17px}
.rc-score{font-family:'IBM Plex Mono',monospace;font-size:13px;color:var(--cyan)}
.bar{height:7px;background:#1d2c3e;border-radius:9px;overflow:hidden;margin:8px 0 6px}
.bar div{height:100%;background:linear-gradient(90deg,var(--cyan),var(--red));transform-origin:left;animation:grow 1.1s ease-out both}
@keyframes grow{from{transform:scaleX(0)}}
.stButton>button,.stDownloadButton>button{background:#102739;color:#e8fbff;border:1px solid #2a5368;border-radius:10px}
.stButton>button:hover{border-color:var(--cyan);color:var(--cyan)}
div[data-testid="stTabs"] button[aria-selected="true"]{color:var(--cyan)}
@media (max-width:900px){.svc-row,.steps{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
</style>""", unsafe_allow_html=True)


# --------------------------------------------------
# COMPONENTS
# --------------------------------------------------
def card(label, value, note, color=C["cyan"]):
    H(f'<div class="card"><div class="lbl">{label}</div><div class="val" style="color:{color}">{value}</div><div class="note">{note}</div></div>')


def topology_svg(active=None, height=300):
    active = affected if active is None else set(active)
    focus = max(active, key=lambda x: score_map.get(x, -1) if pd.notna(score_map.get(x, -1)) else -1) if active else None
    o = [f'<svg viewBox="0 0 760 300" width="100%" height="{height}" xmlns="http://www.w3.org/2000/svg" style="font-family:IBM Plex Mono,monospace">',
         '<defs><filter id="gl"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>']
    for i, (a, b) in enumerate(EDGES):
        (x1, y1), (x2, y2) = POS[a], POS[b]
        d, back = f"M{x1} {y1} L{x2} {y2}", f"M{x2} {y2} L{x1} {y1}"
        hot = b == focus
        o.append(f'<path d="{d}" stroke="#1c2f44" stroke-width="4" fill="none"/>')
        o.append(f'<path d="{d}" stroke="{C["red"] if hot else C["cyan"]}" stroke-opacity=".6" stroke-width="2" stroke-dasharray="6 10" fill="none">'
                 f'<animate attributeName="stroke-dashoffset" from="0" to="-32" dur="1.6s" repeatCount="indefinite"/></path>')
        o.append(f'<circle r="4" fill="{C["cyan"]}" filter="url(#gl)"><animateMotion dur="{2.4 + i * .4}s" repeatCount="indefinite" path="{d}"/></circle>')
        if hot:  # impact travels back upstream from the flagged service
            o.append(f'<circle r="5" fill="{C["red"]}" filter="url(#gl)"><animateMotion dur="1.8s" repeatCount="indefinite" path="{back}"/></circle>')
    for s, (x, y) in POS.items():
        bad = s == focus
        col = C["red"] if bad else (C["amber"] if s in active else C["green"])
        if bad:
            o.append(f'<circle cx="{x}" cy="{y}" r="40" fill="none" stroke="{col}" stroke-width="2">'
                     f'<animate attributeName="r" values="40;60" dur="1.4s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values=".9;0" dur="1.4s" repeatCount="indefinite"/></circle>')
        o.append(f'<circle cx="{x}" cy="{y}" r="40" fill="#0d1b2a" stroke="{col}" stroke-width="2"/>')
        o.append(f'<text x="{x}" y="{y + 4}" fill="#e6eef8" font-size="12" font-weight="600" text-anchor="middle">{s.upper()}</text>')
        sc = score_map.get(s)
        if sc is not None and pd.notna(sc):
            o.append(f'<text x="{x}" y="{y + 60}" fill="{C["muted"]}" font-size="10.5" text-anchor="middle">score {sc:.4f}</text>')
        if s == lead:
            o.append(f'<text x="{x}" y="{y - 50}" fill="{C["amber"]}" font-size="10.5" text-anchor="middle">▲ top candidate</text>')
    o.append(f'<g font-size="11" fill="{C["muted"]}"><circle cx="680" cy="120" r="5" fill="{C["cyan"]}"/><text x="692" y="124">request flow</text>'
             f'<circle cx="680" cy="145" r="5" fill="{C["red"]}"/><text x="692" y="149">likely source</text>'
             f'<circle cx="680" cy="170" r="5" fill="{C["amber"]}"/><text x="692" y="174">affected</text><circle cx="680" cy="195" r="5" fill="{C["green"]}"/><text x="692" y="199">no flag</text></g></svg>')
    return "".join(o)


def topology_panel(active=None, title="Service dependency map"):
    active = affected if active is None else set(active)
    focus = max(active, key=lambda x: score_map.get(x, -1) if pd.notna(score_map.get(x, -1)) else -1) if active else None
    cells = []
    for s in SERVICES:
        bad = s == focus
        state = ("Likely source · " if bad else "Affected · ") + f"{svc_counts.get(s, 0)} flagged rows" if s in active else "No flag in saved output"
        mark = f'<span style="color:{C["red"] if bad else (C["amber"] if s in active else C["green"])}">●</span>'
        cells.append(f'<div class="svc {"bad" if bad else ""}"><div class="n">{mark} {s.upper()}</div><div class="s">{state}</div></div>')
    H(f'<div class="panel"><h4>{title}</h4><div class="note">Arrows follow the documented dependencies. Pulsing red = highest-ranked flagged service. Amber = flagged but lower ranked.</div>'
      f'{topology_svg(active)}<div class="svc-row">{"".join(cells)}</div></div>')


def activity_chart(d, height=240):
    if d is None or "_flag" not in d:
        st.info("Add a timestamp and anomaly column to detections.csv to see activity over time.")
        return
    if "_svc" in d:
        p = d.pivot_table(index=pd.Grouper(key="_time", freq="1min"), columns="_svc", values="_flag", aggfunc="sum").fillna(0)
        st.area_chart(p, height=height)
    else:
        st.area_chart(d.set_index("_time")["_flag"].resample("1min").sum(), color=C["red"], height=height)


def table(df, title):
    st.markdown(f"**{title}**")
    if df is None or df.empty:
        st.info("No saved output available.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
with st.sidebar:
    H('<div class="brand">◈ TRACE</div><div class="sub">Root-cause intelligence for distributed services</div>')
    st.write("")
    page = st.radio("Navigate", ["Command Center", "Incident Replay", "Anomaly Explorer", "Root-Cause Intelligence", "How TRACE Works", "Data Diagnostics"])
    st.divider()
    for label, p in [("detections.csv", det_path), ("root_cause_ranking.csv", rank_path), ("features.csv", feat_path)]:
        H(f'<div class="note"><span style="color:{C["green"] if p else C["red"]}">●</span> <span class="mono">{label}</span></div>')
    st.write("")
    if st.button("↻ Reload project data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()
    st.caption("All figures come from the saved project outputs. Nothing is simulated.")


# --------------------------------------------------
# HEADER + TICKER
# --------------------------------------------------
H(f"""<div style="display:flex;justify-content:space-between;align-items:flex-end;gap:14px;flex-wrap:wrap">
<div><div class="brand">TRACE <b>/</b> System Intelligence</div>
<div class="sub">Detect anomalies, follow how they propagate, and decide which service to investigate first.</div></div>
<div class="live"><span class="dot"></span>Analysis console · {len(SERVICES)} services monitored</div></div>""")

tick = [f"detections {total_rows} rows", f"anomaly flags {anomaly_count}", f"affected {len(affected & set(SERVICES))}/4",
        f"top candidate {lead.upper() if lead else '—'}", "detector Isolation Forest", "graph NetworkX", "source saved project outputs"]
text = "   ◈   ".join(tick) + "   ◈   "
H(f'<div class="ticker"><div class="ticker-track"><span>{esc(text)}</span><span>{esc(text)}</span></div></div>')

if det is None and rank is None and features is None:
    st.error("No project CSV outputs found. Place detections.csv and reports/root_cause_ranking.csv next to app.py, then press Reload project data.")
    st.code("TRACE/\n    app.py\n    detections.csv\n    reports/\n        root_cause_ranking.csv")
    st.stop()


# --------------------------------------------------
# PAGES
# --------------------------------------------------
if page == "Command Center":
    c = st.columns(4)
    with c[0]:
        card("Detection records", total_rows if det is not None else "—", "Rows in detections.csv")
    with c[1]:
        pct = f"{anomaly_count / total_rows:.1%} of records" if total_rows else "From anomaly column"
        card("Anomaly flags", anomaly_count if det is not None else "—", pct, C["red"])
    with c[2]:
        card("Affected services", f"{len(affected & set(SERVICES))}/4" if det is not None else "—", "Services with flagged rows", C["amber"])
    with c[3]:
        card("Top root-cause candidate", lead.upper() if lead else "—",
             f"Score {score_map.get(lead, float('nan')):.4f}" if lead in score_map else "From ranking file", C["red"])

    topology_panel()

    left, right = st.columns([1.4, 1])
    with left:
        H('<div class="panel"><h4>Anomaly activity per minute</h4><div class="note">Stacked by service, from saved detections</div></div>')
        activity_chart(D)
    with right:
        H('<div class="panel"><h4>Investigate first</h4><div class="note">Ranking prioritises the investigation; it does not prove the cause.</div></div>')
        if R is not None and rank_service_col:
            mx = R["_score"].max() if "_score" in R else None
            for i, row in R.head(4).iterrows():
                sc = row["_score"] if "_score" in R else None
                w = sc / mx * 100 if sc is not None and pd.notna(sc) and mx and mx > 0 else 0
                H(f'<div class="rc {"top" if i == 0 else ""}"><div class="rc-rank">{i + 1}</div><div class="rc-body">'
                  f'<div class="rc-top"><span>{esc(str(row[rank_service_col]).upper())}</span><span class="rc-score">{esc(str(row[score_col])) if score_col else "—"}</span></div>'
                  f'<div class="bar"><div style="width:{w:.1f}%"></div></div></div></div>')
        else:
            st.info("No saved ranking candidate found.")

elif page == "Incident Replay":
    st.subheader("Incident replay")
    st.caption("Plays back the saved detections.csv in time order so you can watch the incident unfold. It is a replay of recorded output, not live traffic.")
    if D is None or "_flag" not in D:
        st.info("Replay needs a timestamp column and an anomaly column in detections.csv.")
    else:
        stamps = D["_time"].drop_duplicates().tolist()
        n = len(stamps)
        a, b, c = st.columns([3, 1, 1])
        pos = a.slider("Replay position", 0, max(n - 1, 1), n - 1) if n > 1 else 0
        speed = b.select_slider("Speed", ["0.5x", "1x", "2x", "4x"], value="1x")
        c.write("")
        play = c.button("▶ Play replay", use_container_width=True)
        stage = st.empty()

        def frame(i):
            t = stamps[i]
            upto = D[D["_time"] <= t]
            now = upto[upto["_time"] == t]
            active = set(now.loc[now["_flag"] == 1, "_svc"]) if "_svc" in now else set()
            with stage.container():
                k = st.columns(4)
                with k[0]:
                    card("Replay clock", t.strftime("%H:%M:%S"), t.strftime("%d %b %Y"))
                with k[1]:
                    card("Events processed", len(upto), f"of {len(D)} records")
                with k[2]:
                    card("Flags so far", int(upto["_flag"].sum()), "Cumulative", C["red"])
                with k[3]:
                    card("Flagged at this moment", ", ".join(sorted(active)).upper() or "None", "Services in this timestamp", C["amber"])
                topology_panel(active, "Propagation at this moment")
                activity_chart(upto, 200)

        if play:
            step = max(1, n // 80)
            delay = {"0.5x": .6, "1x": .3, "2x": .15, "4x": .07}[speed]
            for i in range(0, n, step):
                frame(i)
                time.sleep(delay)
            frame(n - 1)
        else:
            frame(pos)

elif page == "Anomaly Explorer":
    st.subheader("Anomaly explorer")
    if det is None:
        st.info("detections.csv not found.")
    elif flag_col is None:
        st.warning("No recognisable anomaly column, so all records are shown.")
        table(det, "Saved records")
    else:
        flagged = det.loc[flags].copy()
        left, right = st.columns([1, 2.2])
        with left:
            card("Flagged rows", len(flagged), f"of {len(det)} records", C["red"])
            if svc_counts:
                st.markdown("**Flags by service**")
                st.bar_chart(pd.Series(svc_counts, name="flags"), color=C["red"], height=230)
        with right:
            if service_col:
                options = sorted(set(norm(flagged[service_col])))
                chosen = st.multiselect("Services", options, default=options)
                if chosen:
                    flagged = flagged[norm(flagged[service_col]).isin(chosen)]
            q = st.text_input("Search rows", placeholder="Type any value, e.g. payment or 500")
            if q:
                flagged = flagged[flagged.astype(str).apply(lambda r: r.str.contains(q, case=False, regex=False).any(), axis=1)]
            table(flagged, f"Flagged anomaly records ({len(flagged)})")
            if not flagged.empty:
                st.download_button("⬇ Download filtered rows", flagged.to_csv(index=False), "trace_flagged.csv", "text/csv")
            else:
                st.success("No flagged rows match the current filters.")

elif page == "Root-Cause Intelligence":
    st.subheader("Root-cause intelligence")
    if R is None:
        st.info("Root-cause ranking CSV not found or empty.")
    else:
        mx = R["_score"].max() if "_score" in R else None
        for i, row in R.head(5).iterrows():
            name = str(row[rank_service_col]) if rank_service_col else f"Candidate {i + 1}"
            key = name.lower().strip()
            sc = row["_score"] if "_score" in R else None
            w = sc / mx * 100 if sc is not None and pd.notna(sc) and mx and mx > 0 else 0
            callers = ", ".join(a.upper() for a, b in EDGES if b == key) or "none"
            deps = ", ".join(b.upper() for a, b in EDGES if a == key) or "none"
            H(f'<div class="rc {"top" if i == 0 else ""}"><div class="rc-rank">{i + 1}</div><div class="rc-body">'
              f'<div class="rc-top"><span>{esc(name.upper())}</span><span class="rc-score">score {esc(str(row[score_col])) if score_col else "—"}</span></div>'
              f'<div class="bar"><div style="width:{w:.1f}%"></div></div>'
              f'<div class="note">Flagged rows: {svc_counts.get(key, 0)} &nbsp;|&nbsp; Called by: {callers} &nbsp;|&nbsp; Depends on: {deps}</div></div></div>')
        st.caption("Bar length is relative to the top score. Scores rank where to look first; they are not probabilities.")
        table(R.drop(columns="_score", errors="ignore"), "Full root-cause ranking")

elif page == "How TRACE Works":
    st.subheader("How TRACE works")
    steps = [("Telemetry", "Response time, errors and resource metrics per service"),
             ("Features", "Raw data turned into numeric features"),
             ("Isolation Forest", "Flags unusual behaviour, e.g. 100 ms jumping to 2000 ms"),
             ("Dependency graph", "NetworkX: API → Order → Payment / Inventory"),
             ("Root-cause ranking", "Anomaly evidence + graph position = investigation order")]
    H('<div class="steps">' + "".join(
        f'<div class="step" style="animation-delay:{i * 1.5}s"><i>{i + 1:02d}</i><div>{t}</div><div class="note">{d}</div></div>'
        for i, (t, d) in enumerate(steps)) + "</div>")
    st.write("")
    a, b = st.columns(2)
    with a:
        H('<div class="panel"><h4>Why it matters</h4><div class="note" style="font-size:13.5px;line-height:1.6">'
          'When one service slows down, the whole app feels slow and engineers have to hunt for the source by hand. '
          'TRACE combines machine learning, graph theory and root-cause analysis so the question changes from '
          '"something is wrong" to "which service should we check first, and why?"</div></div>')
    with b:
        H('<div class="panel"><h4>Tech stack</h4><div class="note" style="font-size:13.5px;line-height:1.9">'
          '<span class="mono">Python</span> main language<br><span class="mono">Pandas / NumPy</span> data processing<br>'
          '<span class="mono">Scikit-learn</span> Isolation Forest<br><span class="mono">NetworkX</span> dependency graph<br>'
          '<span class="mono">Streamlit</span> this dashboard</div></div>')

else:
    st.subheader("Data diagnostics")
    status = pd.DataFrame([
        {"Output": n, "Status": "FOUND" if p else "NOT FOUND", "Path": str(p) if p else "—"}
        for n, p in [("detections", det_path), ("ranking", rank_path), ("features", feat_path)]
    ])
    st.dataframe(status, use_container_width=True, hide_index=True)
    H(f'<div class="note">Detected columns → service: <span class="mono">{service_col}</span>, anomaly: <span class="mono">{flag_col}</span>, '
      f'time: <span class="mono">{time_col}</span>, score: <span class="mono">{score_col}</span></div>')
    for name, df in [("Detections", det), ("Ranking", rank), ("Features", features)]:
        with st.expander(name):
            if df is None:
                st.write("File not found.")
            else:
                st.write("Rows:", len(df), "Columns:", list(df.columns))
                st.dataframe(df.head(10), use_container_width=True, hide_index=True)
    st.info("If your output files live elsewhere, edit PATHS near the top of app.py. Missing metrics are never invented.")

H('<hr style="border-color:#1f3045;margin-top:30px"><div class="note">TRACE · Isolation Forest + NetworkX + Streamlit · built on saved project outputs</div>')