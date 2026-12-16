"""Premium command-center overview built only from stored project artifacts."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.components.charts import metric_comparison_bar


def _support_chart(result: dict) -> go.Figure | None:
    report = result.get("classification_report", {})
    names = result.get("class_names", [])
    rows = [
        {"Category": name, "Test samples": int(report.get(name, {}).get("support", 0))}
        for name in names
        if int(report.get(name, {}).get("support", 0)) > 0
    ]
    if not rows:
        return None
    frame = pd.DataFrame(rows).sort_values("Test samples", ascending=True)
    fig = go.Figure(go.Bar(
        x=frame["Test samples"], y=frame["Category"], orientation="h",
        marker=dict(color="#27C7D9", line=dict(width=0)),
        hovertemplate="%{y}<br>Held-out test samples: %{x:,}<extra></extra>",
    ))
    fig.update_layout(
        template="plotly_dark", title="Held-out test-set class support",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#B8C9D9"), height=340,
        margin=dict(l=10, r=20, t=55, b=20),
    )
    return fig


def render_command_center(metrics_report: dict | None, artifacts: dict[str, bool]) -> None:
    ready_count = sum(bool(value) for value in artifacts.values())
    total_artifacts = len(artifacts)
    st.markdown(
        f"""
        <section class="command-hero">
          <div class="eyebrow"><span class="eyebrow-dot"></span> THREATSCOPE AI / SECURITY INTELLIGENCE</div>
          <div class="hero-grid">
            <div>
              <div class="hero-kicker">NETWORK DEFENSE // COMMAND CENTER</div>
              <h1>NETWORK THREAT<br><span>INTELLIGENCE</span></h1>
              <p>Investigate network-flow behaviour with an explainable machine-learning
              detection pipeline. Review model evidence, inspect suspicious flows, and
              explore controlled attack simulations.</p>
              <div class="hero-tags"><span>RANDOM FOREST</span><span>XGBOOST</span><span>SOFT VOTING</span><span>SHAP / XAI</span></div>
            </div>
            <div class="hero-orbit" aria-label="Abstract network topology illustration">
              <div class="orbit orbit-a"></div><div class="orbit orbit-b"></div>
              <div class="orbit-core"><span>TS</span></div>
              <i class="node node-a"></i><i class="node node-b"></i><i class="node node-c"></i>
              <i class="node node-d"></i><i class="node node-e"></i>
              <div class="orbit-label">FLOW ANALYSIS<br><b>ML ENGINE</b></div>
            </div>
          </div>
          <div class="hero-footer"><span>MODEL ARTIFACTS <b>{ready_count}/{total_artifacts}</b></span>
          <span>DATA MODE <b>ARTIFACT-BASED / ON-DEMAND</b></span>
          <span>MONITORING <b>DEMO SIMULATION ONLY</b></span></div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    if metrics_report:
        preferred = "voting_ensemble" if "voting_ensemble" in metrics_report else next(iter(metrics_report))
        result = metrics_report[preferred]
        support = sum(
            int(result.get("classification_report", {}).get(name, {}).get("support", 0))
            for name in result.get("class_names", [])
        )
        st.markdown('<div class="section-kicker">01 / MODEL SNAPSHOT</div>', unsafe_allow_html=True)
        cols = st.columns(4)
        cols[0].metric("TEST ACCURACY", f'{result.get("accuracy", 0) * 100:.2f}%')
        cols[1].metric("MACRO F1", f'{result.get("f1_macro", 0) * 100:.2f}%')
        cols[2].metric("TEST FLOWS", f"{support:,}")
        cols[3].metric("THREAT CLASSES", str(len(result.get("class_names", []))))
        st.caption(
            f"Showing stored evaluation results for {preferred.replace('_', ' ').title()}. "
            "Metrics are read from reports/metrics.json; verify dataset provenance in the training log."
        )
        left, right = st.columns([1.2, 1])
        with left:
            st.markdown("#### Model comparison")
            if len(metrics_report) > 1:
                st.plotly_chart(metric_comparison_bar(metrics_report), use_container_width=True)
            else:
                st.info("Only one model evaluation is available.")
        with right:
            st.markdown("#### Test-set class distribution")
            chart = _support_chart(result)
            if chart is not None:
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.info("Class-support data is not present in the saved report.")
    else:
        st.warning("No evaluation report is available. The overview will populate after a model evaluation report is saved.")

    st.markdown('<div class="section-kicker">02 / OPERATIONAL WORKSPACES</div>', unsafe_allow_html=True)
    a, b, c = st.columns(3)
    with a:
        st.markdown('<div class="workspace-tile"><div class="tile-index">A / 01</div><div class="tile-title">TRAFFIC ANALYSIS</div><p>Upload flow records and classify traffic using the persisted ensemble.</p><span>CSV THREAT MONITOR →</span></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="workspace-tile"><div class="tile-index">B / 02</div><div class="tile-title">DETECTION LAB</div><p>Run controlled local demo traffic and inspect model classifications.</p><span>DEMO ENVIRONMENT →</span></div>', unsafe_allow_html=True)
    with c:
        st.markdown('<div class="workspace-tile"><div class="tile-index">C / 03</div><div class="tile-title">MODEL INTELLIGENCE</div><p>Compare evaluation metrics, class-level performance and SHAP evidence.</p><span>MODEL ANALYTICS →</span></div>', unsafe_allow_html=True)

    with st.expander("System artifact inventory"):
        inventory = pd.DataFrame(
            [{"Artifact": name.replace("_", " ").title(), "Status": "Present" if present else "Missing"}
             for name, present in artifacts.items()]
        )
        st.dataframe(inventory, use_container_width=True, hide_index=True)
