"""冠军预测页面 — 视觉增强版"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def render_champion(data: dict):
    champion = data["champion_pred"]
    mc = data["mc_results"]
    probs_df = mc["probs_df"]
    scored = data["scored"]
    n_sims = mc["n_sims"]

    st.markdown("## 🥇 冠军预测")
    st.markdown(
        f"<p style='color:#888'>{n_sims:,}次蒙特卡洛模拟 | Wilson 95%置信区间 | "
        f"固定随机种子42保证可复现</p>",
        unsafe_allow_html=True,
    )

    # ── 冠军大展示（增强版）────────────────────────
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown(f"""
        <style>
        @keyframes champion-glow {{
            0%, 100% {{ box-shadow: 0 0 30px rgba(255,215,0,0.3); }}
            50% {{ box-shadow: 0 0 60px rgba(255,215,0,0.5), 0 0 80px rgba(255,165,0,0.2); }}
        }}
        .champion-hero {{
            background: linear-gradient(135deg, #1a1400, #3d2c00, #1a1400);
            border: 2px solid #FFD700;
            border-radius: 20px;
            padding: 32px;
            text-align: center;
            animation: champion-glow 3s ease-in-out infinite;
            position: relative;
            overflow: hidden;
        }}
        .champion-hero::before {{
            content: '';
            position: absolute;
            top: -50%; left: -50%;
            width: 200%; height: 200%;
            background: radial-gradient(circle, rgba(255,215,0,0.06) 0%, transparent 50%);
        }}
        </style>
        <div class='champion-hero'>
            <div style='position:relative; z-index:1'>
                <div style='font-size:96px; margin:8px 0; filter:drop-shadow(0 0 15px rgba(255,215,0,0.5))'>{champion['champion_flag']}</div>
                <h1 style='font-size:44px; color:#FFD700; margin:4px 0;
                           text-shadow:0 0 20px rgba(255,215,0,0.4)'>{champion['champion_name']}</h1>
                <p style='color:#FFA500; font-size:28px; font-weight:bold; margin:8px 0'>
                    夺冠概率 {champion['champion_prob']:.1f}%
                </p>
                <p style='color:#aaa; font-size:14px'>95% Wilson CI: [{champion['ci_lower']:.1f}%, {champion['ci_upper']:.1f}%]</p>
                <p style='color:#888; font-size:13px'>综合实力评分：{champion['overall_score']:.1f} / 100</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 夺冠路径 + 概率仪表盘 ──────────────────────
    col_path, col_gauge = st.columns([2, 1])
    with col_path:
        st.markdown("### 🗺️ 预测夺冠路径")
        path = champion.get("path", [])
        for i, p in enumerate(path):
            is_final = (p["round"] == "决赛")
            icon = "🏆" if is_final else f"{i+1}️⃣"
            border_color = "#FFD700" if is_final else "#4a6fa5"
            bg = "rgba(255,215,0,0.08)" if is_final else "#1a2040"
            shadow = "box-shadow:0 0 15px rgba(255,215,0,0.2);" if is_final else ""
            st.markdown(f"""
            <div style='background:{bg}; border-left:4px solid {border_color};
                        border-radius:8px; padding:14px 18px; margin:8px 0; {shadow}
                        display:flex; justify-content:space-between; align-items:center;
                        transition:all 0.2s ease'>
                <span style='color:{border_color}; font-weight:bold; font-size:15px'>{icon} {p['round']}</span>
                <span style='color:#e0e0e0'>击败 <b>{p['opponent']}</b></span>
                <span style='color:#FFD700; font-size:24px; font-weight:bold'>{p['score']}</span>
                <span style='color:#888; font-size:12px'>{p['decided_by']}</span>
            </div>
            """, unsafe_allow_html=True)

    with col_gauge:
        st.markdown("### 📊 概率仪表盘")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=champion['champion_prob'],
            delta={"reference": 100 / 48, "valueformat": ".1f",
                   "font": {"color": "#aaa"}},
            title={"text": f"夺冠概率<br><span style='font-size:11px'>（均等概率={100/48:.1f}%）</span>",
                   "font": {"color": "#FFD700", "size": 14}},
            number={"suffix": "%", "font": {"color": "#FFD700", "size": 36}},
            gauge={
                "axis": {"range": [0, 40], "tickcolor": "#888",
                         "tickfont": {"color": "#888"}},
                "bar": {"color": "#FFD700", "thickness": 0.6},
                "bgcolor": "#1a2040",
                "bordercolor": "#FFD700",
                "borderwidth": 2,
                "steps": [
                    {"range": [0, 100/48], "color": "#1a2040"},
                    {"range": [100/48, 20], "color": "#2a3560"},
                    {"range": [20, 40], "color": "#3a4570"},
                ],
            }
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            height=280,
            margin=dict(l=20, r=20, t=50, b=20),
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.divider()

    # ── 概率热力矩阵（创新功能）────────────────────
    st.markdown("### 🔥 各阶段晋级概率热力矩阵")
    _render_prob_heatmap(probs_df)

    st.divider()

    # ── TOP 10 夺冠概率详情 ──────────────────────
    st.markdown("### 📈 完整概率排行榜 (TOP 10)")
    top10 = probs_df.head(10).copy()

    col_table, col_funnel = st.columns([2, 1])
    with col_table:
        display = top10[["rank","flag","name","group","champion_prob","final_prob","semi_prob","quarter_prob","ci_lower","ci_upper","overall_score"]].copy()
        display.columns = ["排名","旗帜","球队","小组","夺冠%","决赛%","四强%","八强%","CI下限","CI上限","综合评分"]
        st.dataframe(
            display.style.background_gradient(subset=["夺冠%"], cmap="YlOrBr"),
            use_container_width=True,
            hide_index=True,
        )

    with col_funnel:
        c = probs_df.iloc[0]
        fig_funnel = go.Figure(go.Funnel(
            y=["八强概率", "四强概率", "决赛概率", "夺冠概率"],
            x=[c["quarter_prob"], c["semi_prob"], c["final_prob"], c["champion_prob"]],
            textinfo="value+percent initial",
            marker=dict(color=["#4a6fa5", "#FFA500", "#FF8C00", "#FFD700"]),
            textfont=dict(size=13, color="white"),
        ))
        fig_funnel.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            height=300,
            margin=dict(l=10, r=10, t=10, b=10),
            title=dict(text=f"{c['flag']} {c['name']} 各阶段概率", font=dict(color="#FFD700", size=14)),
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

    st.divider()

    # ── Qwen推理报告 ──────────────────────────────
    st.markdown("### 🤖 AI推理分析报告")
    st.markdown(
        "<p style='color:#888; font-size:12px'>由通义千问 Qwen-Max 生成 | "
        "支持多章节专业分析</p>",
        unsafe_allow_html=True,
    )
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        gen_report = st.button("生成 Qwen 推理报告", type="primary")
    with col_info:
        from config.settings import QWEN_API_KEY
        if QWEN_API_KEY:
            st.success(f"Qwen模型：qwen-max | 已配置API Key")
        else:
            st.info("未配置API Key，将使用规则模板生成报告")

    if gen_report or "champion_report" not in st.session_state:
        with st.spinner("正在生成推理报告..."):
            from backend.services.qwen_service import generate_champion_report
            report = generate_champion_report(champion, scored)
            st.session_state["champion_report"] = report

    if "champion_report" in st.session_state:
        st.markdown(st.session_state["champion_report"])
        st.download_button(
            label="📥 下载预测报告 (Markdown)",
            data=st.session_state["champion_report"],
            file_name="world_cup_2026_champion_prediction.md",
            mime="text/markdown",
        )

    st.divider()

    # ── AI对话式问答（创新功能）─────────────────────
    st.markdown("### 💬 AI对话式分析")
    st.markdown(
        "<p style='color:#888; font-size:12px'>向AI分析师提问任何关于预测的问题</p>",
        unsafe_allow_html=True,
    )

    example_qs = [
        "为什么这个球队最有可能夺冠？",
        "哪支球队是最大的黑马？",
        "东道主美国有多大机会？",
        "亚洲球队中谁最有可能走远？",
    ]
    sel_q = st.selectbox("快速提问", ["自定义问题..."] + example_qs)

    if sel_q != "自定义问题...":
        user_question = sel_q
    else:
        user_question = st.text_input(
            "输入你的问题",
            placeholder="例如：为什么法国不是冠军？阿根廷卫冕的可能性有多大？",
        )

    if st.button("🤖 提问AI分析师", type="primary") and user_question:
        with st.spinner("Qwen-Max 正在分析..."):
            from backend.services.qwen_service import ask_question
            answer = ask_question(
                user_question,
                champion,
                probs_df.head(10).to_dict("records"),
            )
            st.markdown(answer)


def _render_prob_heatmap(probs_df: pd.DataFrame):
    """TOP10球队在各阶段的晋级概率热力图"""
    top10 = probs_df.head(10).copy()
    stages = ["quarter_prob", "semi_prob", "final_prob", "champion_prob"]
    stage_labels = ["八强", "四强", "决赛", "夺冠"]

    z = []
    y_labels = []
    for _, row in top10.iterrows():
        z.append([row[s] for s in stages])
        y_labels.append(f"{row['flag']} {row['name']}")

    fig = go.Figure(go.Heatmap(
        z=z,
        x=stage_labels,
        y=y_labels,
        colorscale=[[0, "#0a0e1a"], [0.3, "#1a2040"], [0.6, "#4a6fa5"], [1, "#FFD700"]],
        text=[[f"{v:.1f}%" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(size=11, color="#e0e0e0"),
        showscale=True,
        colorbar=dict(
            title=dict(text="概率%", font=dict(color="#FFD700")),
            tickfont=dict(color="#888"),
        ),
        hovertemplate="<b>%{y}</b><br>%{x}: %{z:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(10,14,26,0.9)",
        font=dict(color="#e0e0e0"),
        height=380,
        margin=dict(l=10, r=20, t=10, b=30),
        xaxis=dict(color="#FFD700", side="top"),
        yaxis=dict(color="#e0e0e0", autorange="reversed"),
    )
    st.plotly_chart(fig, use_container_width=True)
"""冠军预测页面"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def render_champion(data: dict):
    champion = data["champion_pred"]
    mc = data["mc_results"]
    probs_df = mc["probs_df"]
    scored = data["scored"]
    n_sims = mc["n_sims"]

    st.markdown("## 🥇 冠军预测")
    st.markdown(
        f"<p style='color:#888'>{n_sims:,}次蒙特卡洛模拟 | Wilson 95%置信区间 | 固定随机种子42保证可复现</p>",
        unsafe_allow_html=True,
    )

    # ── 冠军大展示 ─────────────────────────────────
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown(f"""
        <div class='champion-banner'>
            <div style='font-size:80px; margin:10px 0'>{champion['champion_flag']}</div>
            <h1 style='font-size:40px; color:#FFD700; margin:0'>{champion['champion_name']}</h1>
            <p style='color:#FFA500; font-size:24px; font-weight:bold; margin:8px 0'>夺冠概率 {champion['champion_prob']:.1f}%</p>
            <p style='color:#888'>95% Wilson CI: [{champion['ci_lower']:.1f}%, {champion['ci_upper']:.1f}%]</p>
            <p style='color:#aaa'>综合实力评分：{champion['overall_score']:.1f} / 100</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 夺冠路径 ──────────────────────────────────
    col_path, col_gauge = st.columns([2, 1])
    with col_path:
        st.markdown("### 🗺️ 预测夺冠路径")
        path = champion.get("path", [])
        for i, p in enumerate(path):
            is_final = (p["round"] == "决赛")
            icon = "🏆" if is_final else f"{i+1}️⃣"
            border_color = "#FFD700" if is_final else "#4a6fa5"
            st.markdown(f"""
            <div style='background:#1a2040; border-left:4px solid {border_color}; 
                        border-radius:8px; padding:12px 16px; margin:8px 0;
                        display:flex; justify-content:space-between; align-items:center'>
                <span style='color:{border_color}; font-weight:bold; font-size:15px'>{icon} {p['round']}</span>
                <span style='color:#e0e0e0'>击败 <b>{p['opponent']}</b></span>
                <span style='color:#FFD700; font-size:22px; font-weight:bold'>{p['score']}</span>
                <span style='color:#888; font-size:12px'>{p['decided_by']}</span>
            </div>
            """, unsafe_allow_html=True)

    with col_gauge:
        st.markdown("### 📊 概率仪表盘")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=champion['champion_prob'],
            delta={"reference": 100 / 48, "valueformat": ".1f"},
            title={"text": f"夺冠概率<br><span style='font-size:12px'>（均等概率={100/48:.1f}%）</span>",
                   "font": {"color": "#FFD700"}},
            number={"suffix": "%", "font": {"color": "#FFD700", "size": 32}},
            gauge={
                "axis": {"range": [0, 40], "tickcolor": "#888"},
                "bar": {"color": "#FFD700"},
                "bgcolor": "#1a2040",
                "bordercolor": "#FFD700",
                "steps": [
                    {"range": [0, 100/48], "color": "#1a2040"},
                    {"range": [100/48, 20], "color": "#2a3560"},
                    {"range": [20, 40], "color": "#3a4570"},
                ],
            }
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            height=280,
            margin=dict(l=20, r=20, t=40, b=20),
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.divider()

    # ── TOP 10 夺冠概率详情 ──────────────────────
    st.markdown("### 📈 完整概率排行榜 (TOP 10)")
    top10 = probs_df.head(10).copy()

    col_table, col_funnel = st.columns([2, 1])
    with col_table:
        display = top10[["rank","flag","name","group","champion_prob","final_prob","semi_prob","quarter_prob","ci_lower","ci_upper","overall_score"]].copy()
        display.columns = ["排名","旗帜","球队","小组","夺冠%","决赛%","四强%","八强%","CI下限","CI上限","综合评分"]
        st.dataframe(
            display.style.background_gradient(subset=["夺冠%"], cmap="YlOrBr"),
            use_container_width=True,
            hide_index=True,
        )

    with col_funnel:
        # 漏斗图
        c = probs_df.iloc[0]
        fig_funnel = go.Figure(go.Funnel(
            y=["八强概率", "四强概率", "决赛概率", "夺冠概率"],
            x=[c["quarter_prob"], c["semi_prob"], c["final_prob"], c["champion_prob"]],
            textinfo="value+percent initial",
            marker=dict(color=["#4a6fa5", "#FFA500", "#FF8C00", "#FFD700"]),
        ))
        fig_funnel.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            height=280,
            margin=dict(l=10, r=10, t=10, b=10),
            title=dict(text=f"{c['flag']} {c['name']} 各阶段概率", font=dict(color="#FFD700")),
        )
        st.plotly_chart(fig_funnel, use_container_width=True)

    st.divider()

    # ── Qwen推理报告 ──────────────────────────────
    st.markdown("### 🤖 AI推理分析报告")
    col_btn, col_info = st.columns([1, 3])
    with col_btn:
        gen_report = st.button("生成 Qwen 推理报告", type="primary")
    with col_info:
        from config.settings import QWEN_API_KEY
        if QWEN_API_KEY:
            st.success("Qwen API 已配置，将生成AI分析")
        else:
            st.info("未配置API Key，将使用规则模板生成报告")

    if gen_report or "champion_report" not in st.session_state:
        with st.spinner("正在生成推理报告..."):
            from backend.services.qwen_service import generate_champion_report
            report = generate_champion_report(champion, scored)
            st.session_state["champion_report"] = report

    if "champion_report" in st.session_state:
        st.markdown(st.session_state["champion_report"])

        # 下载按钮
        st.download_button(
            label="📥 下载预测报告 (Markdown)",
            data=st.session_state["champion_report"],
            file_name="world_cup_2026_champion_prediction.md",
            mime="text/markdown",
        )
