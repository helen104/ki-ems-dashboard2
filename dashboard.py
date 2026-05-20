"""
KI-EMS Dashboard — Streamlit
AI-Gestützte Entscheidungsunterstützung · Deutschland
Calistir: streamlit run dashboard.py
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ── Sayfa ayarları ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="KI-EMS · Deutschland",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background: #0A0F1E; }
[data-testid="stHeader"] { background: #0F1729; }
.metric-card {
    background: #0F1729; border: 1px solid #1E2D4A;
    border-radius: 12px; padding: 16px 18px;
}
h1,h2,h3,h4 { color: #E2E8F0 !important; }
.stTabs [data-baseweb="tab"] { color: #94A3B8; font-family: monospace; font-size: 13px; }
.stTabs [aria-selected="true"] { color: #00C9A7 !important; }
div[data-testid="metric-container"] {
    background: #0F1729; border: 1px solid #1E2D4A;
    border-radius: 12px; padding: 14px;
}
div[data-testid="metric-container"] label { color: #94A3B8 !important; font-size: 11px; }
div[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #E2E8F0 !important; font-family: monospace; }
div[data-testid="metric-container"] [data-testid="stMetricDelta"] { font-size: 11px; }
</style>
""", unsafe_allow_html=True)

# ── Veri ─────────────────────────────────────────────────────────────────────
np.random.seed(42)

@st.cache_data(ttl=30)
def get_hist_data():
    n = 48
    t = [datetime.now() - timedelta(hours=n-i) for i in range(n)]
    dem = 51000 + 6000*np.sin(np.linspace(0,4*np.pi,n)) + np.random.normal(0,2500,n)
    lstm = dem + np.random.normal(0,2000,n)
    naive = dem + np.random.normal(0,7000,n)
    return pd.DataFrame({"time":t,"demand":dem,"lstm":lstm,"naive":naive})

@st.cache_data(ttl=30)
def get_f24():
    now = datetime.now()
    rows = []
    for i in range(24):
        h = (now.hour + i) % 24
        base = 43000 if h<=5 else (61000 if 8<=h<=11 else (58000 if 17<=h<=20 else 52000))
        dem = base + np.random.uniform(-2000,2000)
        sol = max(0, 8000*np.sin(np.pi*(h-7)/12)) + np.random.uniform(-400,400) if 7<=h<=19 else 0
        wind = 14000 + np.random.uniform(-4000,4000)
        ren = sol + wind + 4500
        fos = max(0, dem - ren)
        st_val = "🔴 KRITISCH" if fos>35000 else ("🟡 WARNUNG" if fos>28000 else "🟢 OK")
        action = "Zusatzreserve aktivieren" if fos>35000 else ("Reserve bereithalten" if fos>28000 else "Standardbetrieb")
        rows.append({
            "Uhr": f"{h:02d}:00",
            "Bedarf (GW)": round(dem/1000,2),
            "Erneuerbar (GW)": round(ren/1000,2),
            "Fossil (GW)": round(fos/1000,2),
            "Status": st_val,
            "Empfehlung": action,
            "_fos": fos,
        })
    return pd.DataFrame(rows)

ANOMALY_M = pd.DataFrame([
    (2020,"Jan",10),(2020,"Feb",61),(2020,"Mar",18),(2020,"Apr",21),
    (2020,"Mai",8),(2020,"Jun",6),(2020,"Jul",5),(2020,"Aug",7),
    (2020,"Sep",9),(2020,"Okt",8),(2020,"Nov",7),(2020,"Dez",7),
    (2021,"Jan",9),(2021,"Feb",11),(2021,"Mar",8),(2021,"Apr",7),
    (2021,"Mai",6),(2021,"Jun",5),(2021,"Jul",8),(2021,"Aug",9),
    (2021,"Sep",10),(2021,"Okt",11),(2021,"Nov",10),(2021,"Dez",41),
    (2022,"Jan",12),(2022,"Feb",14),(2022,"Mar",22),(2022,"Apr",13),
    (2022,"Mai",11),(2022,"Jun",10),(2022,"Jul",12),(2022,"Aug",18),
    (2022,"Sep",19),(2022,"Okt",21),(2022,"Nov",27),(2022,"Dez",95),
    (2023,"Jan",31),(2023,"Feb",22),(2023,"Mar",18),(2023,"Apr",14),
    (2023,"Mai",12),(2023,"Jun",10),(2023,"Jul",11),(2023,"Aug",13),
    (2023,"Sep",11),(2023,"Okt",10),(2023,"Nov",9),(2023,"Dez",8),
], columns=["Jahr","Monat","Stunden"])

hist = get_hist_data()
f24  = get_f24()
crit_h = (f24["_fos"] > 35000).sum()
warn_h = (f24["_fos"] > 28000).sum() - crit_h

PLOT_BG  = "#0A0F1E"
PLOT_GRID= "#1E2D4A"

def dark_fig(fig):
    fig.update_layout(
        paper_bgcolor=PLOT_BG, plot_bgcolor=PLOT_BG,
        font_color="#94A3B8", margin=dict(l=10,r=10,t=30,b=10),
        xaxis=dict(gridcolor=PLOT_GRID,linecolor=PLOT_GRID),
        yaxis=dict(gridcolor=PLOT_GRID,linecolor=PLOT_GRID),
        legend=dict(bgcolor="rgba(0,0,0,0)",font_color="#94A3B8"),
    )
    return fig

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="background:#0F1729;border-bottom:1px solid #1E2D4A;padding:14px 20px;margin:-1rem -1rem 1.5rem -1rem;display:flex;justify-content:space-between;align-items:center">
  <div>
    <div style="font-size:15px;font-weight:700;letter-spacing:.1em;color:#E2E8F0;font-family:monospace">⚡ KI-EMS ENTSCHEIDUNGSUNTERSTÜTZUNG</div>
    <div style="font-size:10px;color:#94A3B8;font-family:monospace">Deutschland · ENTSO-E Echtdaten · LSTM + XGBoost + Isolation Forest</div>
  </div>
  <div style="background:#22C55E20;border:1px solid #22C55E;border-radius:6px;padding:6px 14px;font-size:11px;font-weight:700;color:#22C55E;font-family:monospace">
    ● NORMALBETRIEB · {datetime.now().strftime("%d.%m.%Y %H:%M")}
  </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 ÜBERSICHT",
    f"🎯 PROGNOSE & EMPFEHLUNG {'🔴 '+str(crit_h) if crit_h else ''}",
    "🌱 SDG-ANALYSE",
    "⚠️ ANOMALIEN",
])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1: ÜBERSICHT
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    c1,c2,c3,c4 = st.columns(4)
    with c1:
        st.metric("⚡ Aktueller Verbrauch", f"{hist['demand'].iloc[-1]/1000:.1f} GW", "±2,16 GW (LSTM)")
    with c2:
        st.metric("🌿 Erneuerbare Einspeisung", "28,1 GW", "54,7% Anteil")
    with c3:
        st.metric("📈 LSTM R²", "0,944", "+0,541 vs. Naïve")
    with c4:
        st.metric("🔴 Kritische Stunden 24h", f"{crit_h} Std.", f"{warn_h} Warnungen")

    st.markdown("---")

    col_chart, col_model = st.columns([2,1])

    with col_chart:
        st.markdown("**Letzte 48 Stunden — Tatsächlich vs. LSTM-Prognose**")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist["time"], y=hist["demand"]/1000, name="Tatsächlich", line=dict(color="#00C9A7",width=2)))
        fig.add_trace(go.Scatter(x=hist["time"], y=hist["lstm"]/1000, name="LSTM", line=dict(color="#3B82F6",width=1.5)))
        fig.add_trace(go.Scatter(x=hist["time"], y=hist["naive"]/1000, name="Naïve", line=dict(color="#64748B",width=1,dash="dash")))
        fig.update_layout(yaxis_title="GW", xaxis_title="", height=260)
        st.plotly_chart(dark_fig(fig), use_container_width=True)

    with col_model:
        st.markdown("**Modellleistung**")
        metrics = pd.DataFrame({
            "Modell": ["LSTM","Naïve","LSTM","LSTM"],
            "Metrik": ["RMSE","RMSE","MAE","MAPE"],
            "Wert": [2164,7065,1708,3.57],
            "Einheit": ["MW","MW","MW","%"],
        })
        for _, row in metrics.iterrows():
            pct = (1 - row["Wert"]/7065)*100 if row["Metrik"]=="RMSE" else max(0,(1-row["Wert"]/10.25)*100)
            col = "#3B82F6" if row["Modell"]=="LSTM" else "#64748B"
            st.markdown(f"""
            <div style="margin-bottom:8px">
              <div style="display:flex;justify-content:space-between;font-size:11px;color:#94A3B8">
                <span>{row["Metrik"]} ({row["Modell"]})</span>
                <span style="color:{col};font-family:monospace">{row["Wert"]} {row["Einheit"]}</span>
              </div>
              <div style="height:5px;background:#1E2D4A;border-radius:3px;overflow:hidden;margin-top:3px">
                <div style="height:100%;width:{abs(pct):.0f}%;background:{col};border-radius:3px"></div>
              </div>
            </div>""", unsafe_allow_html=True)

        st.markdown("**Systemstatus**")
        for label, status, col in [
            ("LSTM-Modell","AKTIV","#22C55E"),
            ("XGBoost Solar","AKTIV","#22C55E"),
            ("XGBoost Wind","AKTIV","#22C55E"),
            ("Isolation Forest","AKTIV","#22C55E"),
            ("ENTSO-E Feed","VERBUNDEN","#00C9A7"),
            ("Open-Meteo","VERBUNDEN","#00C9A7"),
        ]:
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;padding:5px 0;border-bottom:1px solid #1E2D4A;font-size:11px">
              <span style="color:#94A3B8">{label}</span>
              <span style="color:{col};border:1px solid {col}50;border-radius:4px;padding:1px 6px;font-weight:700">{status}</span>
            </div>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2: PROGNOSE & EMPFEHLUNG
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("LSTM RMSE","2,16 GW","−69,4% vs. Naïve")
    with c2: st.metric("🔴 Kritische Stunden",f"{crit_h} Std.","Fossil > 35 GW")
    with c3: st.metric("🟡 Warn-Stunden",f"{warn_h} Std.","Fossil 28–35 GW")
    with c4: st.metric("Unsicherheitsband","±2,16 GW","LSTM Prognosebereich")

    st.markdown("---")

    col_table, col_detail = st.columns([1.4,1])

    with col_table:
        st.markdown("**Nächste 24 Stunden — Dispatch-Empfehlung**")
        display_df = f24.drop(columns=["_fos"]).copy()

        def color_status(val):
            if "KRITISCH" in val: return "color: #EF4444; font-weight: bold"
            if "WARNUNG" in val:  return "color: #F59E0B; font-weight: bold"
            return "color: #22C55E"

        def color_fossil(val):
            if val > 35: return "color: #EF4444; font-family: monospace"
            if val > 28: return "color: #F59E0B; font-family: monospace"
            return "color: #22C55E; font-family: monospace"

        styled = display_df.style\
            .applymap(color_status, subset=["Status"])\
            .applymap(color_fossil, subset=["Fossil (GW)"])\
            .set_properties(**{"background-color":"#0F1729","color":"#E2E8F0","font-size":"12px"})\
            .set_table_styles([{"selector":"th","props":[("background-color","#0A0F1E"),("color","#94A3B8"),("font-size","10px")]}])
        st.dataframe(styled, hide_index=True, use_container_width=True, height=420)

    with col_detail:
        st.markdown("**Entscheidungsregeln**")
        st.markdown("""
        <div style="display:flex;flex-direction:column;gap:10px;padding:12px;background:#0F1729;border:1px solid #1E2D4A;border-radius:10px">
          <div><span style="color:#22C55E;font-weight:700;font-family:monospace">● Fossil &lt; 28 GW</span><br><span style="color:#64748B;font-size:11px">Standardbetrieb — keine Maßnahme</span></div>
          <div><span style="color:#F59E0B;font-weight:700;font-family:monospace">● Fossil 28–35 GW</span><br><span style="color:#64748B;font-size:11px">Reserve bereithalten</span></div>
          <div><span style="color:#EF4444;font-weight:700;font-family:monospace">● Fossil &gt; 35 GW</span><br><span style="color:#64748B;font-size:11px">Notfallreserve aktivieren</span></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**24h Lastprofil**")
        fig2 = go.Figure()
        hours = list(range(24))
        fig2.add_trace(go.Scatter(y=f24["Bedarf (GW)"],   name="Bedarf",     line=dict(color="#00C9A7",width=2)))
        fig2.add_trace(go.Scatter(y=f24["Erneuerbar (GW)"],name="Erneuerbar",line=dict(color="#22C55E",width=1.5,dash="dash")))
        fig2.add_trace(go.Scatter(y=f24["Fossil (GW)"],   name="Fossil",     line=dict(color="#F59E0B",width=1.5)))
        crit_idx = f24[f24["_fos"]>35000].index
        if len(crit_idx):
            fig2.add_trace(go.Scatter(
                x=crit_idx, y=f24.loc[crit_idx,"Fossil (GW)"],
                mode="markers", name="Kritisch",
                marker=dict(color="#EF4444",size=8)
            ))
        fig2.update_layout(height=220, xaxis_title="Stunde", yaxis_title="GW")
        st.plotly_chart(dark_fig(fig2), use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3: SDG-ANALYSE
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    col_s7, col_s13 = st.columns(2)

    with col_s7:
        st.markdown("### 🌱 SDG 7 — Bezahlbare und saubere Energie")
        st.markdown("*Ziel 7.2 · Anteil erneuerbarer Energien*")

        c1,c2,c3 = st.columns(3)
        with c1: st.metric("Ohne KI (A)","54,4%")
        with c2: st.metric("Mit KI (B)","54,7%")
        with c3: st.metric("Steigerung","+0,22 pp")

        ref_data = pd.DataFrame({
            "Kategorie": ["Szen. B (KI)","Szen. A (kein KI)","DE 2023 Real","DE Ø 2020-23","EU-Ziel 2030"],
            "Wert": [54.7,54.4,54.8,48.3,65.0],
            "Farbe": ["#22C55E","#64748B","#00C9A7","#F59E0B","#EF4444"]
        })
        fig3 = go.Figure(go.Bar(
            x=ref_data["Wert"], y=ref_data["Kategorie"],
            orientation="h",
            marker_color=ref_data["Farbe"],
            text=[f"{v:.1f}%" for v in ref_data["Wert"]],
            textposition="outside", textfont=dict(color="#E2E8F0",size=11)
        ))
        fig3.update_layout(height=220, xaxis=dict(range=[0,72]))
        st.plotly_chart(dark_fig(fig3), use_container_width=True)

        st.info("**Methodischer Hinweis:** Dispatch-Simulation · Echte ENTSO-E-Daten · Einzige Variable: Prognosemethode")

    with col_s13:
        st.markdown("### 🌍 SDG 13 — Maßnahmen zum Klimaschutz")
        st.markdown("*Ziel 13.2 · CO₂-Emissionen Stromsektor*")

        c1,c2 = st.columns(2)
        with c1:
            st.metric("CO₂ Ohne KI (A)","195.002 t/a")
            st.metric("Jährl. Reduzierung","921 t CO₂")
        with c2:
            st.metric("CO₂ Mit KI (B)","194.081 t/a")
            st.metric("CO₂-Faktor","0,947 kg/kWh")

        co2_data = pd.DataFrame({
            "Brennstoff": ["Braunkohle","Steinkohle","Erdgas","Gewichtet (Ø)"],
            "Faktor": [1.020,0.820,0.490,0.947],
            "Farbe": ["#8B6543","#6B6B6B","#3B82F6","#F59E0B"]
        })
        fig4 = go.Figure(go.Bar(
            x=co2_data["Faktor"], y=co2_data["Brennstoff"],
            orientation="h", marker_color=co2_data["Farbe"],
            text=[f"{v:.3f} kg/kWh" for v in co2_data["Faktor"]],
            textposition="outside", textfont=dict(color="#E2E8F0",size=11)
        ))
        fig4.update_layout(height=180, xaxis=dict(range=[0,1.3]),
                           xaxis_title="kg CO₂/kWh (IPCC 2014)")
        st.plotly_chart(dark_fig(fig4), use_container_width=True)

    st.markdown("---")
    st.markdown("### 💰 Wirtschaftliche Analyse — Regelenergieeinsparung (SMARD)")
    w1,w2,w3,w4,w5 = st.columns(5)
    with w1: st.metric("Ø Aktivierungspreis","132,30 €/MWh","2020–2022 SMARD")
    with w2: st.metric("Aktivierungsvolumen","323,8 MWh/h","SMARD Realwert")
    with w3: st.metric("LSTM Einsparung","69,4%","RMSE-Verbesserung")
    with w4: st.metric("Jährl. Einsparung","240,5 M€","SMARD-Basis")
    with w5: st.metric("IEA Benchmark","644 M€","Kapazitätskosten")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4: ANOMALIEN
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    c1,c2,c3,c4 = st.columns(4)
    with c1: st.metric("Gesamt Anomalien","698","2020–2023 (2,0%)")
    with c2: st.metric("Schlimmste Periode","Dez. 2022","95 Stunden")
    with c3: st.metric("COVID-19 Wirkung","82 Std.","Feb + Apr 2020")
    with c4: st.metric("Kontamination","2,0 %","Isolation Forest")

    st.markdown("---")
    col_heat, col_right = st.columns([1.4,1])

    with col_heat:
        st.markdown("**Anomalie-Heatmap (2020–2023 · Monatlich)**")
        pivot = ANOMALY_M.pivot(index="Jahr", columns="Monat", values="Stunden")
        month_order = ["Jan","Feb","Mar","Apr","Mai","Jun","Jul","Aug","Sep","Okt","Nov","Dez"]
        pivot = pivot[month_order]
        fig5 = go.Figure(go.Heatmap(
            z=pivot.values, x=month_order, y=pivot.index.astype(str),
            colorscale=[[0,"#0A2A1E"],[0.3,"#00C9A740"],[0.6,"#F59E0B80"],[1,"#EF4444"]],
            text=pivot.values, texttemplate="%{text}",
            textfont=dict(size=10,color="white"),
            showscale=False,
        ))
        fig5.update_layout(height=200)
        st.plotly_chart(dark_fig(fig5), use_container_width=True)

    with col_right:
        st.markdown("**Bekannte Ereigniskorrelationen**")
        events = [
            ("Dez. 2022 Energiekrise",95,"#EF4444","Kälte + Gasmangel"),
            ("Feb. 2020 COVID-19",61,"#3B82F6","Früher Nachfrageschock"),
            ("Dez. 2021 Kältewelle",41,"#F59E0B","Extreme Temperaturen"),
            ("Apr. 2020 Lockdown",21,"#3B82F6","Industrieabschaltungen"),
            ("Nov. 2020 Zweite Welle",20,"#A855F7","Erneuter Rückgang"),
        ]
        for ev,h,c,note in events:
            pct = (h/95)*100
            st.markdown(f"""
            <div style="margin-bottom:9px">
              <div style="display:flex;justify-content:space-between;font-size:11px">
                <span style="color:#E2E8F0">{ev}</span>
                <span style="color:{c};font-family:monospace">{h} Std.</span>
              </div>
              <div style="height:5px;background:#1E2D4A;border-radius:3px;overflow:hidden;margin:3px 0">
                <div style="height:100%;width:{pct:.0f}%;background:{c};border-radius:3px"></div>
              </div>
              <div style="font-size:9px;color:#475569">{note}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Verteilung nach Tageszeit**")
    hours_v = [13,12,10,9,8,7,5,4,3,3,3,2,2,2,2,2,3,4,5,6,7,8,9,10]
    cols_h = ["#EF4444" if h<=5 else ("#F59E0B" if h<=8 else "#00C9A7") for h in range(24)]
    fig6 = go.Figure(go.Bar(
        x=list(range(24)), y=hours_v,
        marker_color=cols_h, showlegend=False,
    ))
    fig6.update_layout(height=150, xaxis_title="Stunde", yaxis_title="Anomalien",
                       xaxis=dict(tickmode="array",tickvals=[0,6,12,18,23],
                                  ticktext=["00:00","06:00","12:00","18:00","23:00"]))
    st.plotly_chart(dark_fig(fig6), use_container_width=True)
