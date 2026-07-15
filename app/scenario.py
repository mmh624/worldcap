"""
"如果...会怎样" 情景模拟器 — 核心创新功能
─────────────────────────────────────────────────────────
用户可手动调整任意球队的攻防评分、状态值，实时观察预测结果变化。
支持假设场景（如：某核心受伤、某队退赛、增强某队实力等）。
灵敏度分析：拖动滑块改变参数，实时更新夺冠概率。
─────────────────────────────────────────────────────────
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go


def render_scenario(data: dict):
    scored = data["scored"]
    original_mc = data["mc_results"]

    st.markdown("## 🔬 情景模拟器")
    st.markdown(
        "<p style='color:#888'>调整球队参数，实时观察预测变化 | "
        "探索「如果...会怎样」的假设场景</p>",
        unsafe_allow_html=True,
    )

    # ── 快捷预设场景 ──────────────────────────────
    st.markdown("### ⚡ 快捷预设场景")
    preset = st.selectbox(
        "选择一个假设场景",
        [
            "自定义调整",
            "🌟 场景1：东道主美国实力大增（+20%）",
            "💔 场景2：阿根廷核心缺阵（攻防-15%）",
            "🔥 场景3：法国状态火热（近期状态+25%）",
            "🌊 场景4：巴西全面复苏（所有维度+10%）",
            "⚡ 场景5：亚洲球队集体崛起（日韩+15%）",
        ],
        index=0,
    )

    st.divider()

    # ── 参数调整面板 ──────────────────────────────
    st.markdown("### 🎛️ 球队参数调整")
    st.markdown(
        "<p style='color:#888; font-size:12px'>拖动滑块调整参数（0-100），点击「运行模拟」查看结果</p>",
        unsafe_allow_html=True,
    )

    # 选择要调整的球队（最多3支）
    all_teams = sorted(scored.to_dict("records"), key=lambda x: x["overall_score"], reverse=True)
    team_options = [f"{t['flag']} {t['name']} (评分{t['overall_score']:.1f})" for t in all_teams]
    team_id_map = {opt: t for opt, t in zip(team_options, all_teams)}

    col_sel1, col_sel2, col_sel3 = st.columns(3)
    with col_sel1:
        sel1 = st.selectbox("调整球队1", team_options, index=0)
    with col_sel2:
        sel2 = st.selectbox("调整球队2", ["不调整"] + team_options, index=0)
    with col_sel3:
        sel3 = st.selectbox("调整球队3", ["不调整"] + team_options, index=0)

    adjustments = {}
    selected_sels = [(sel1, team_id_map[sel1])]
    if sel2 != "不调整":
        selected_sels.append((sel2, team_id_map[sel2]))
    if sel3 != "不调整":
        selected_sels.append((sel3, team_id_map[sel3]))

    # 为每个选中球队显示调整滑块
    for sel_label, team in selected_sels:
        tid = team["id"]
        st.markdown(f"#### {team['flag']} {team['name']}")

        # 应用预设
        preset_adj = _get_preset_adjustment(preset, tid)

        ac1, ac2, ac3, ac4, ac5 = st.columns(5)
        with ac1:
            atk_val = st.slider(
                "进攻评分", 30, 100,
                int(team["attack_score"] + preset_adj.get("attack", 0)),
                key=f"atk_{tid}",
            )
        with ac2:
            def_val = st.slider(
                "防守评分", 30, 100,
                int(team["defense_score"] + preset_adj.get("defense", 0)),
                key=f"def_{tid}",
            )
        with ac3:
            ply_val = st.slider(
                "球员班底", 30, 100,
                int(team["player_strength"] + preset_adj.get("player", 0)),
                key=f"ply_{tid}",
            )
        with ac4:
            form_val = st.slider(
                "近期状态", 30, 100,
                int(team["recent_form"] + preset_adj.get("form", 0)),
                key=f"form_{tid}",
            )
        with ac5:
            st.metric("原始综合", f"{team['overall_score']:.1f}")

        adjustments[tid] = {
            "attack_score": atk_val,
            "defense_score": def_val,
            "player_strength": ply_val,
            "recent_form": form_val,
            "name": team["name"],
            "flag": team["flag"],
        }

    st.divider()

    # ── 运行模拟 ──────────────────────────────────
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        run_sim = st.button("🚀 运行情景模拟", type="primary")
    with col_info:
        n_sims_scenario = st.slider(
            "模拟次数", 500, 5000, 2000, step=500,
            help="更多次数更精确但更慢，建议2000次"
        )

    if run_sim:
        with st.spinner(f"正在进行{n_sims_scenario}次蒙特卡洛模拟..."):
            result = _run_scenario_simulation(
                scored, adjustments, n_sims=n_sims_scenario
            )
            st.session_state["scenario_result"] = result

    # ── 展示结果 ──────────────────────────────────
    if "scenario_result" in st.session_state:
        result = st.session_state["scenario_result"]
        _render_scenario_results(result, original_mc, adjustments)


def _get_preset_adjustment(preset: str, team_id: str) -> dict:
    """根据预设场景返回参数调整值"""
    presets = {
        "🌟 场景1：东道主美国实力大增（+20%）": {
            "USA": {"attack": 15, "defense": 12, "player": 10, "form": 15},
        },
        "💔 场景2：阿根廷核心缺阵（攻防-15%）": {
            "ARG": {"attack": -14, "defense": -13, "player": -10, "form": -12},
        },
        "🔥 场景3：法国状态火热（近期状态+25%）": {
            "FRA": {"attack": 5, "defense": 5, "player": 5, "form": 25},
        },
        "🌊 场景4：巴西全面复苏（所有维度+10%）": {
            "BRA": {"attack": 10, "defense": 10, "player": 10, "form": 10},
        },
        "⚡ 场景5：亚洲球队集体崛起（日韩+15%）": {
            "JPN": {"attack": 12, "defense": 12, "player": 10, "form": 15},
            "KOR": {"attack": 12, "defense": 12, "player": 10, "form": 15},
        },
    }
    scenario = presets.get(preset, {})
    return scenario.get(team_id, {})


def _run_scenario_simulation(scored: pd.DataFrame, adjustments: dict, n_sims: int = 2000) -> dict:
    """运行调整后的情景模拟"""
    from models.team_rating import compute_overall_scores
    from models.champion import run_monte_carlo

    modified = scored.copy()
    for tid, adj in adjustments.items():
        mask = modified["id"] == tid
        for col in ["attack_score", "defense_score", "player_strength", "recent_form"]:
            if col in adj:
                modified.loc[mask, col] = adj[col]

    modified_scored = compute_overall_scores(modified)
    mc = run_monte_carlo(modified_scored, n_sims=n_sims)

    return {
        "mc": mc,
        "modified_scored": modified_scored,
        "adjustments": adjustments,
    }


def _render_scenario_results(result: dict, original_mc: dict, adjustments: dict):
    """展示情景模拟对比结果"""
    new_mc = result["mc"]
    new_probs = new_mc["probs_df"]
    orig_probs = original_mc["probs_df"]

    st.markdown("### 📊 情景模拟结果")

    # ── 冠军对比 ──────────────────────────────────
    new_champ = new_probs.iloc[0]
    orig_champ = orig_probs.iloc[0]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"""
        <div class='metric-card' style='text-align:center'>
            <p style='color:#888; font-size:13px; margin:0'>原始预测冠军</p>
            <h2 style='color:#4a6fa5; font-size:28px; margin:8px 0'>{orig_champ['flag']} {orig_champ['name']}</h2>
            <p style='color:#FFA500; font-size:18px'>{orig_champ['champion_prob']:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        changed = new_champ["id"] != orig_champ["id"]
        color = "#FF6B6B" if changed else "#90EE90"
        label = "🔄 冠军变更！" if changed else "✅ 冠军不变"
        st.markdown(f"""
        <div class='metric-card' style='text-align:center; border-color:{color}'>
            <p style='color:{color}; font-size:13px; margin:0'>{label}</p>
            <h2 style='color:#FFD700; font-size:28px; margin:8px 0'>{new_champ['flag']} {new_champ['name']}</h2>
            <p style='color:#FFA500; font-size:18px'>{new_champ['champion_prob']:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ── TOP10对比图表 ──────────────────────────────
    st.markdown("### 📈 夺冠概率变化对比 (TOP 10)")

    merged = new_probs.head(15).merge(
        orig_probs[["id", "champion_prob"]].rename(columns={"champion_prob": "orig_prob"}),
        on="id", how="left"
    )
    merged["change"] = merged["champion_prob"] - merged["orig_prob"]
    merged["display"] = merged["flag"] + " " + merged["name"]
    top10_display = merged.head(10)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=top10_display["orig_prob"],
        y=top10_display["display"],
        orientation="h",
        name="原始概率",
        marker_color="rgba(74,111,165,0.6)",
        text=[f"{v:.1f}%" for v in top10_display["orig_prob"]],
        textposition="outside",
    ))
    fig.add_trace(go.Bar(
        x=top10_display["champion_prob"],
        y=top10_display["display"],
        orientation="h",
        name="情景概率",
        marker_color=[
            "#FFD700" if i == 0 else "#FFA500" if i < 3 else "#90EE90"
            for i in range(len(top10_display))
        ],
        text=[f"{v:.1f}%" for v in top10_display["champion_prob"]],
        textposition="outside",
    ))
    fig.update_layout(
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        xaxis=dict(title="夺冠概率 (%)", gridcolor="#1a2040", color="#e0e0e0"),
        yaxis=dict(autorange="reversed", gridcolor="#1a2040", color="#e0e0e0"),
        height=420,
        margin=dict(l=10, r=60, t=10, b=30),
        legend=dict(font=dict(color="#e0e0e0"), bgcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── 变化最大的球队 ────────────────────────────
    st.markdown("### 🔀 概率变化最大的球队")
    change_df = merged.copy()
    change_df["abs_change"] = change_df["change"].abs()
    change_df = change_df.sort_values("abs_change", ascending=False).head(8)

    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=change_df["change"],
        y=[f"{r['flag']} {r['name']}" for _, r in change_df.iterrows()],
        orientation="h",
        marker_color=["#90EE90" if v > 0 else "#FF6B6B" for v in change_df["change"]],
        text=[f"{v:+.2f}%" for v in change_df["change"]],
        textposition="outside",
    ))
    fig2.add_vline(x=0, line_color="#888", line_width=1)
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,14,26,0.8)",
        font=dict(color="#e0e0e0"),
        xaxis=dict(title="概率变化 (%)", gridcolor="#1a2040", color="#e0e0e0"),
        yaxis=dict(gridcolor="#1a2040", color="#e0e0e0"),
        height=350,
        margin=dict(l=10, r=60, t=10, b=30),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # ── 调整摘要 ──────────────────────────────────
    with st.expander("📝 本次调整摘要"):
        for tid, adj in adjustments.items():
            st.markdown(f"**{adj['flag']} {adj['name']}**：")
            st.markdown(
                f"- 进攻：{adj['attack_score']}  防守：{adj['defense_score']}  "
                f"球员：{adj['player_strength']}  状态：{adj['recent_form']}"
            )
        st.markdown(f"- 模拟次数：{new_mc['n_sims']:,}次")
