"""Interactive aggregate care transition analytics dashboard."""
from io import BytesIO
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from src.analytics import (INDICATORS, filter_dates, observed_date_range, rolling_frame,
                           detect_anomalies, correlation_results, change_points)
from src.data_loader import load_all_data

st.set_page_config(page_title="Care Transition Analytics", page_icon="📊", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1.5rem;max-width:1500px}
[data-testid="stMetric"]{background:#f4f7fb;color:#172536;padding:14px 16px;border-radius:10px;min-height:112px}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"]{color:#172536 !important}
[data-testid="stMetricLabel"]{white-space:normal !important;overflow:visible !important;text-overflow:clip !important;line-height:1.25}
[data-testid="stMetricValue"]{font-size:clamp(1.15rem,2vw,1.8rem);white-space:normal;overflow-wrap:anywhere}
</style>
""", unsafe_allow_html=True)
st.sidebar.title("Care Transition Analytics")
st.sidebar.caption("Aggregate reporting · analytical workspace")
page=st.sidebar.radio("Workspace",["Executive overview","Trends","Anomalies","Statistics","Change points","Compare periods","Reports & data"])

@st.cache_data(show_spinner="Loading source tables…")
def get_data(): return load_all_data()
try: data=get_data()
except (FileNotFoundError,ValueError) as exc:
    st.error(f"Could not load project CSVs: {exc}"); st.stop()
df=data["cleaned"].sort_values("Date"); dates=observed_date_range(df)
date_range=st.sidebar.date_input("Observed date range",(dates[0].date(),dates[1].date()),min_value=dates[0].date(),max_value=dates[1].date())
if not isinstance(date_range,(tuple,list)) or len(date_range)!=2: st.info("Choose both dates."); st.stop()
view=filter_dates(df,*date_range)
if view.empty: st.warning("No observations in the selected range."); st.stop()
metrics={INDICATORS[1]:"Avg. CBP custody",INDICATORS[3]:"Avg. HHS care",INDICATORS[0]:"Apprehensions",INDICATORS[2]:"Transfers",INDICATORS[4]:"Discharges"}
st.title("Care Transition Efficiency & Placement Outcome Analytics")
st.caption(f"{len(view):,} observed records · {view.Date.min():%b %d, %Y} – {view.Date.max():%b %d, %Y}. Missing source dates are excluded; no values are imputed.")

if page=="Executive overview":
    cols=st.columns(5)
    for c,(col,label) in zip(cols,metrics.items()):
        series=view[col].dropna(); val=series.mean() if "Average" in label else series.sum()
        c.metric(label,f"{val:,.1f}" if "Average" in label else f"{val:,.0f}")
    st.subheader("Observed indicators")
    sel=st.multiselect("Indicators",INDICATORS,default=[INDICATORS[1],INDICATORS[3]])
    for col in sel:
        plot=rolling_frame(view,col); fig=go.Figure()
        fig.add_scatter(x=plot.Date,y=plot[col],mode="lines+markers",name="Observed")
        fig.add_scatter(x=plot.Date,y=plot["7-observation average"],mode="lines",name="7-observation average")
        fig.add_scatter(x=plot.Date,y=plot["30-observation average"],mode="lines",name="30-observation average")
        fig.update_layout(title=col,xaxis_title="Observed date",yaxis_title="Reported count",hovermode="x unified"); st.plotly_chart(fig,use_container_width=True)
    changes=[]
    for col in INDICATORS:
        s=view[col].dropna()
        if len(s)>1 and s.iloc[0]!=0: changes.append((col,(s.iloc[-1]/s.iloc[0]-1)*100))
    if changes:
        col,pct=min(changes,key=lambda x:x[1]); st.info(f"Across the selected observations, {col} has the largest first-to-last decline ({pct:.1f}%). This compares endpoints and is sensitive to the selected dates.")
    st.caption("Averages describe observed reporting records, not person-level outcomes. Activity counts and stock counts have different meanings.")
elif page=="Trends":
    col=st.selectbox("Indicator",INDICATORS); tab1,tab2=st.tabs(["Observed and rolling","Monthly / quarterly"])
    with tab1:
        p=rolling_frame(view,col); st.line_chart(p.set_index("Date")[[col,"7-observation average","30-observation average"]])
        st.caption("Rolling windows count observed rows, not calendar days; irregular dates remain irregular.")
    with tab2:
        p=view.assign(Month=view.Date.dt.to_period("M").astype(str),Quarter=view.Date.dt.to_period("Q").astype(str))
        freq=st.radio("Aggregation",["Month","Quarter"],horizontal=True); summary=p.groupby(freq)[col].agg(['mean','median','min','max','std','count']).reset_index()
        st.plotly_chart(go.Figure(go.Scatter(x=summary[freq],y=summary['mean'],mode="lines+markers")),use_container_width=True); st.dataframe(summary,hide_index=True,use_container_width=True)
elif page=="Anomalies":
    col=st.selectbox("Indicator",INDICATORS); anomalies=detect_anomalies(view,col)
    p=view[["Date",col]].copy(); fig=go.Figure(go.Scatter(x=p.Date,y=p[col],mode="lines+markers",name="Observed"))
    if not anomalies.empty: fig.add_scatter(x=anomalies.Date,y=anomalies[col],mode="markers",marker={"color":"red","size":11},name="Flagged")
    st.plotly_chart(fig,use_container_width=True); st.dataframe(anomalies,hide_index=True,use_container_width=True)
    st.caption("Flags use global 1.5×IQR and prior-observation rolling z-score (>3) or robust MAD (>3.5). Flags are statistical signals, not verified incidents; rolling windows use observations.")
elif page=="Statistics":
    cols=INDICATORS; corr,pvals=correlation_results(view,cols); st.subheader("Pearson correlations")
    st.plotly_chart(go.Figure(go.Heatmap(z=corr.values,x=corr.columns,y=corr.index,zmin=-1,zmax=1,colorscale="RdBu")),use_container_width=True)
    st.write("Pearson p-values (pairwise observations)"); st.dataframe(pvals,use_container_width=True)
    st.write("Spearman rank correlation"); st.dataframe(view[cols].corr(method="spearman"),use_container_width=True)
    st.caption("P-values assume independent paired observations; serial dependence and multiple comparisons can make them optimistic. Correlation does not establish causation.")
    a,b=st.columns(2); pre=view[view.Date<pd.Timestamp("2025-01-01")]; during=view[view.Date.dt.year==2025]
    a.metric("Pre-2025 rows",len(pre)); b.metric("2025 rows",len(during)); st.dataframe(pd.DataFrame({"Before 2025":pre[cols].mean(),"During 2025":during[cols].mean(),"Difference":during[cols].mean()-pre[cols].mean()}),use_container_width=True)
elif page=="Change points":
    col=st.selectbox("Indicator",INDICATORS); cp=change_points(view,col)
    if cp.empty: st.info("At least 24 observed values are needed for this scan.")
    else:
        st.dataframe(cp,hide_index=True,use_container_width=True); fig=go.Figure(go.Scatter(x=view.Date,y=view[col],mode="lines+markers")); fig.add_vline(x=cp.Date.iloc[0],line_dash="dash",annotation_text="Candidate split"); st.plotly_chart(fig,use_container_width=True)
    st.caption("Method: scans a single split with at least 12 observations per side and selects the split with greatest reduction in within-segment sum of squares. Exploratory descriptive scan; no significance test or causal/policy interpretation.")
elif page=="Compare periods":
    st.subheader("Compare two date ranges")
    ranges=[]
    for i in [1,2]:
        st.markdown(f"**Period {i}**"); ranges.append(st.date_input(f"Start and end · period {i}",(dates[0].date(),dates[1].date()),key=f"range{i}"))
    if all(len(r)==2 for r in ranges):
        frames=[filter_dates(df,*r) for r in ranges]; rows=[]
        for col in INDICATORS:
            x,y=frames[0][col].dropna(),frames[1][col].dropna()
            for stat in ["mean","median","min","max","std"]: rows.append({"Indicator":col,"Statistic":stat,"Period 1":getattr(x,stat)(),"Period 2":getattr(y,stat)()})
        st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
        st.caption("Percent change is omitted where the period 1 value is zero or undefined; comparisons describe observed rows only.")
        st.bar_chart(pd.DataFrame({c:[f[c].mean() for f in frames] for c in INDICATORS},index=["Period 1","Period 2"]))
else:
    st.subheader("Download reports and filtered data")
    st.download_button("Download filtered observations CSV",view.to_csv(index=False).encode(),"filtered_observations.csv","text/csv")
    xlsx=BytesIO()
    with pd.ExcelWriter(xlsx,engine="openpyxl") as writer:
        view.to_excel(writer,index=False,sheet_name="Observations")
        view.groupby(view.Date.dt.to_period("M").astype(str))[INDICATORS].mean().to_excel(writer,sheet_name="Monthly averages")
        view[INDICATORS].corr().to_excel(writer,sheet_name="Pearson correlation")
        detect_anomalies(view,st.selectbox("Anomaly indicator in workbook",INDICATORS)).to_excel(writer,index=False,sheet_name="Anomalies")
    st.download_button("Download Excel analytical workbook",xlsx.getvalue(),"care_transition_analysis.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    pdf=BytesIO(); c=canvas.Canvas(pdf,pagesize=letter); y=740
    for line in ["Care Transition Analytics — Executive Report","",f"Observed period: {view.Date.min():%Y-%m-%d} to {view.Date.max():%Y-%m-%d}",f"Records: {len(view)}","","KPI summary (averages for stock indicators; sums for activity indicators):"]+[f"{label}: {(view[col].mean() if 'Average' in label else view[col].sum()):,.2f}" for col,label in metrics.items()]+["","Limitations: Aggregate reporting does not show individual processing or reunification duration.","Missing dates are not interpolated. Correlations do not establish causation.","Anomaly flags and change points are exploratory and require verification."]:
        c.drawString(48,y,line[:110]); y-=18
    c.save(); st.download_button("Download PDF executive report",pdf.getvalue(),"executive_report.pdf","application/pdf")
    st.caption("Workbook and PDF summarize the selected date range and the displayed aggregate dataset.")
