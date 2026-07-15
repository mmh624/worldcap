"""首页总览页面 — 视觉增强版"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def render_home(data: dict):
    champion = data["champion_pred"]
    mc = data["mc_results"]
    probs_df = mc["probs_df"]
    scored = data["scored"]
    n_sims = mc["n_sims"]
    metadata = data["metadata"]

    # ── 顶部英雄区（增强版）─────────────────────────
    st.markdown(f"""
    <style>
    @keyframes shimmer {{
        0% {{ background-position: -200% 0; }}
        100% {{ background-position: 200% 0; }}
    }}
    @keyframes float {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-6px); }}
    }}
    @keyframes pulse-glow {{
        0%, 100% {{ box-shadow: 0 0 20px rgba(255,215,0,0.2); }}
        50% {{ box-shadow: 0 0 40px rgba(255,215,0,0.4); }}
    }}
    .hero-banner {{
        background: linear-gradient(135deg, #0a0e1a 0%, #1a1400 30%, #3d2c00 50%, #1a1400 70%, #0a0e1a 100%);
        background-size: 200% 200%;
        animation: shimmer 8s ease-in-out infinite;
        border: 2px solid #FFD700;
        border-radius: 20px;
        padding: 32px 24px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }}
    .hero-banner::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,215,0,0.06) 0%, transparent 60%);
        animation: pulse-glow 3s ease-in-out infinite;
    }}
    .float-icon {{
        animation: float 3s ease-in-out infinite;
        display: inline-block;
    }}
    .stat-card {{
        background: linear-gradient(135deg, #1a2040, #0f1628);
        border: 1px solid #2a3560;
        border-radius: 16px;
        padding: 20px 16px;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }}
    .stat-card:hover {{
        border-color: #FFD700;
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(255,215,0,0.15);
    }}
    .stat-card::after {{
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,215,0,0.05), transparent);
        transition: left 0.5s;
    }}
    .stat-card:hover::after {{
        left: 100%;
    }}
    .timeline-item {{
        background: #1a2040;
        border-left: 3px solid #FFD700;
        border-radius: 0 8px 8px 0;
        padding: 10px 14px;
        margin: 6px 0;
        transition: all 0.2s ease;
    }}
    .timeline-item:hover {{
        background: #1e2850;
        border-left-width: 5px;
    }}
    </style>

    <div class='hero-banner'>
        <div style='position:relative; z-index:1'>
            <div class='float-icon' style='font-size:64px'>⚽</div>
            <h1 style='font-size:44px; margin:8px 0; color:#FFD700; 
                       text-shadow:0 0 30px rgba(255,215,0,0.4)'>
                2026 FIFA 世界杯
            </h1>
            <p style='color:#bbb; font-size:17px; margin:4px 0'>
                美国 · 加拿大 · 墨西哥 &nbsp;|&nbsp; 2026.06.11 - 07.19
            </p>
            <p style='color:#FFD700; font-size:15px; margin:8px 0 4px'>
                四层可解释预测 Agent &nbsp;|&nbsp; 蒙特卡洛 × {n_sims:,} 次模拟
            </p>
            <p style='color:#888; font-size:12px; margin:0'>
                全链路阿里生态：Qoder开发 · 通义千问Qwen-Max推理 · 阿里云部署
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 核心指标卡片 ─────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class='stat-card' style='animation:pulse-glow 3s ease-in-out infinite'>
            <p style='color:#888; font-size:12px; margin:0'>🏆 预测冠军</p>
            <div style='font-size:36px; margin:4px 0'>{champion['champion_flag']}</div>
            <h3 style='color:#FFD700; font-size:20px; margin:2px 0'>{champion['champion_name']}</h3>
            <p style='color:#FFA500; font-size:16px; font-weight:bold; margin:2px 0'>{champion['champion_prob']:.1f}%</p>
            <p style='color:#666; font-size:11px; margin:0'>95%CI: [{champion['ci_lower']:.1f}%, {champion['ci_upper']:.1f}%]</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class='stat-card'>
            <p style='color:#888; font-size:12px; margin:0'>🌍 参赛规模</p>
            <h2 style='color:#FFD700; font-size:36px; margin:8px 0'>48</h2>
            <p style='color:#aaa; font-size:13px; margin:0'>支球队 · 12个小组</p>
            <p style='color:#666; font-size:11px; margin:2px 0'>美加墨三国联办</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='stat-card'>
            <p style='color:#888; font-size:12px; margin:0'>🎲 模拟规模</p>
            <h2 style='color:#FFD700; font-size:36px; margin:8px 0'>{n_sims/1000:g}K</h2>
            <p style='color:#aaa; font-size:13px; margin:0'>蒙特卡洛模拟</p>
            <p style='color:#666; font-size:11px; margin:2px 0'>Wilson 95%置信区间</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class='stat-card'>
            <p style='color:#888; font-size:12px; margin:0'>🧠 预测维度</p>
            <h2 style='color:#FFD700; font-size:36px; margin:8px 0'>5</h2>
            <p style='color:#aaa; font-size:13px; margin:0'>白盒可解释</p>
            <p style='color:#666; font-size:11px; margin:2px 0'>四层透明架构</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 夺冠概率TOP10图表 ──────────────────────────
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("### 🎯 夺冠概率 TOP 10")
        top10 = probs_df.head(10).copy()
        top10["display"] = top10["flag"] + " " + top10["name"]

        fig = go.Figure()
        colors = ["#FFD700" if i == 0 else "#FFA500" if i < 3 else "#4a6fa5"
                  for i in range(len(top10))]
        fig.add_trace(go.Bar(
            x=top10["champion_prob"],
            y=top10["display"],
            orientation="h",
            marker_color=colors,
            marker_line=dict(color="rgba(255,255,255,0.1)", width=0.5),
            text=[f"{p:.1f}%" for p in top10["champion_prob"]],
            textposition="outside",
            textfont=dict(color="#e0e0e0", size=12),
            error_x=dict(
                type="data",
                symmetric=False,
                array=(top10["ci_upper"] - top10["champion_prob"]).tolist(),
                arrayminus=(top10["champion_prob"] - top10["ci_lower"]).tolist(),
                color="rgba(255,255,255,0.3)",
                thickness=1.5,
            ),
            hovertemplate="<b>%{y}</b><br>夺冠概率: %{x:.1f}%<extra></extra>",
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            xaxis=dict(title="夺冠概率 (%)", gridcolor="#1a2040", color="#e0e0e0"),
            yaxis=dict(autorange="reversed", gridcolor="#1a2040", color="#e0e0e0"),
            height=400,
            margin=dict(l=10, r=60, t=10, b=30),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("### 🗺️ 夺冠路径")
        path_items = champion.get("path", [])
        if path_items:
            for i, p in enumerate(path_items):
                icon = "🏆" if p["round"] == "决赛" else "✅"
                is_final = p["round"] == "决赛"
                border = "#FFD700" if is_final else "#4a6fa5"
                bg = "rgba(255,215,0,0.08)" if is_final else "#1a2040"
                st.markdown(f"""
                <div class='timeline-item' style='border-left-color:{border}; background:{bg}'>
                    <span style='color:{border}; font-weight:bold; font-size:14px'>{icon} {p['round']}</span>
                    <span style='color:#e0e0e0; margin-left:8px'>击败 <b>{p['opponent']}</b></span>
                    <span style='color:#FFA500; float:right; font-size:20px; font-weight:bold'>{p['score']}</span><br>
                    <span style='color:#888; font-size:11px'>{p['decided_by']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("运行预测后显示路径")

    st.divider()

    # ── 赛程时间线 ────────────────────────────────
    st.markdown("### 📅 赛程时间线")
    _render_timeline()

    st.divider()

    # ── 架构说明 ───────────────────────────────────
    st.markdown("### ⚙️ 四层预测架构")
    a1, a2, a3, a4 = st.columns(4)
    arch_items = [
        ("Layer 0", "五维评分", "历史底蕴×20%\nFIFA排名×30%\n攻防效率×20%\n球员班底×15%\n近期状态×15%", "#FFD700", "📊"),
        ("Layer 1", "泊松预测", "λ=AVG×攻击力\n×防守力\n×东道主加成\n独立泊松分布\n联合概率计算", "#FFA500", "🎯"),
        ("Layer 2", "赛程推演", "小组赛积分榜\n32强淘汰赛\n90分钟/加时\n点球大战\n逐轮晋级", "#FF8C00", "🏟️"),
        ("Layer 3", "蒙特卡洛", f"N={n_sims:,}\n全赛程模拟\nWilson 95%CI\n种子42可复现\n概率聚合", "#FF6B00", "🎲"),
    ]
    for col, (layer, title, desc, color, icon) in zip([a1, a2, a3, a4], arch_items):
        with col:
            st.markdown(f"""
            <div class='stat-card' style='text-align:left; min-height:180px'>
                <div style='font-size:28px'>{icon}</div>
                <p style='color:{color}; font-weight:bold; margin:4px 0 0; font-size:13px'>{layer}</p>
                <h4 style='color:{color}; margin:2px 0 8px'>{title}</h4>
                <p style='color:#aaa; font-size:11px; margin:0; white-space:pre-line; line-height:1.6'>{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ── 各大洲球队分布 ──────────────────────────────
    st.markdown("### 🌍 参赛球队各大洲分布")
    conf_counts = scored["confederation"].value_counts().reset_index()
    conf_counts.columns = ["confederation", "count"]
    conf_map = {"UEFA": "欧洲UEFA", "CONMEBOL": "南美CONMEBOL", "CONCACAF": "北中美CONCACAF",
                "CAF": "非洲CAF", "AFC": "亚洲AFC", "OFC": "大洋洲OFC"}
    conf_counts["confederation_cn"] = conf_counts["confederation"].map(conf_map)

    fig2 = px.pie(
        conf_counts, values="count", names="confederation_cn",
        color_discrete_sequence=["#FFD700", "#FFA500", "#FF8C00", "#4a6fa5", "#2d8a6e", "#8a4a8a"],
        hole=0.45,
    )
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=300,
        margin=dict(l=0, r=0, t=10, b=10),
        legend=dict(font=dict(color="#e0e0e0")),
    )
    fig2.update_traces(textfont_color="#e0e0e0", textfont_size=13)
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("📚 数据来源与模型边界"):
        st.markdown(f"""
        - **参赛队与分组：** [FIFA World Cup 2026 官方球队页]({metadata['group_source']})，快照日期 {metadata['group_data_as_of']}。
        - **FIFA 实力：** [FIFA/Coca-Cola 男足世界排名]({metadata['ranking_source_url']})，官方排名日期 {metadata['ranking_as_of']}。
        - **可复现采集：** `python scripts/update_fifa_rankings.py` 可刷新官方排名快照；页面始终显示当前使用的快照日期。
        - **技术栈：** 全链路使用阿里生态——Qoder（AI开发工具）+ 通义千问 Qwen-Max（推理引擎）+ 阿里云（部署平台）。
        - **边界：** 攻防、球员班底与近期状态是项目内的透明代理评分，尚未接入即时伤停、首发与比赛事件，结果不代表确定赛果。
        """)


def _render_timeline():
    """赛程时间线可视化"""
    phases = [
        ("小组赛", "6.11 - 6.27", "48队12组，每组前2+8支最佳第三出线", "🏟️", "#4a6fa5", "72场"),
        ("32强淘汰赛", "6.28 - 7.1", "三阶段制胜：90分钟/加时/点球", "⚔️", "#5a8fc5", "16场"),
        ("16强", "7.2 - 7.5", "强强对话开始", "🔥", "#FF8C00", "8场"),
        ("八强", "7.6 - 7.7", "半决赛入场券", "🌟", "#FFA500", "4场"),
        ("半决赛", "7.11 - 7.12", "决赛前最后考验", "💫", "#FF6B00", "2场"),
        ("决赛", "7.19", "🏆 冠军诞生", "🏆", "#FFD700", "1场"),
    ]

    cols = st.columns(len(phases))
    for col, (name, dates, desc, icon, color, matches) in zip(cols, phases):
        with col:
            st.markdown(f"""
            <div style='text-align:center; padding:8px 4px; position:relative'>
                <div style='font-size:32px; margin-bottom:4px'>{icon}</div>
                <div style='color:{color}; font-weight:bold; font-size:13px'>{name}</div>
                <div style='color:#888; font-size:11px; margin:2px 0'>{dates}</div>
                <div style='color:#aaa; font-size:10px'>{desc}</div>
                <div style='color:{color}; font-size:12px; margin-top:4px; font-weight:bold'>{matches}</div>
            </div>
            """, unsafe_allow_html=True)
"""首页总览页面"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


def render_home(data: dict):
    champion = data["champion_pred"]
    mc = data["mc_results"]
    probs_df = mc["probs_df"]
    scored = data["scored"]
    n_sims = mc["n_sims"]
    metadata = data["metadata"]

    # ── 顶部英雄区 ─────────────────────────────────
    st.markdown(f"""
    <div class='champion-banner'>
        <h1 style='font-size:42px; margin:0; color:#FFD700'>⚽ 2026 FIFA 世界杯</h1>
        <p style='color:#aaa; font-size:16px; margin:8px 0'>美国 · 加拿大 · 墨西哥 | 2026.06.11 - 07.19</p>
        <p style='color:#FFD700; font-size:18px; margin:4px 0'>四层可解释预测 Agent | 蒙特卡洛 × {n_sims:,} 次模拟</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 冠军预测速览 ─────────────────────────────
    col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
    with col1:
        st.markdown(f"""
        <div class='champion-banner' style='padding:20px'>
            <p style='color:#aaa; font-size:14px; margin:0'>🏆 预测冠军</p>
            <h2 style='font-size:36px; margin:8px 0; color:#FFD700'>{champion['champion_flag']} {champion['champion_name']}</h2>
            <p style='color:#FFA500; font-size:20px; font-weight:bold'>{champion['champion_prob']:.1f}% 夺冠概率</p>
            <p style='color:#888; font-size:12px'>95% CI: [{champion['ci_lower']:.1f}%, {champion['ci_upper']:.1f}%]</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class='metric-card'>
            <p style='color:#888; font-size:13px; margin:0'>参赛球队</p>
            <h2 style='color:#FFD700; font-size:32px; margin:4px 0'>48</h2>
            <p style='color:#aaa; font-size:12px'>12个小组</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class='metric-card'>
            <p style='color:#888; font-size:13px; margin:0'>模拟次数</p>
            <h2 style='color:#FFD700; font-size:32px; margin:4px 0'>{n_sims/1000:g}K</h2>
            <p style='color:#aaa; font-size:12px'>蒙特卡洛</p>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class='metric-card'>
            <p style='color:#888; font-size:13px; margin:0'>预测维度</p>
            <h2 style='color:#FFD700; font-size:32px; margin:4px 0'>5</h2>
            <p style='color:#aaa; font-size:12px'>白盒可解释</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── 夺冠概率TOP10图表 ──────────────────────────
    col_left, col_right = st.columns([3, 2])

    with col_left:
        st.markdown("### 🎯 夺冠概率 TOP 10")
        top10 = probs_df.head(10).copy()
        top10["display"] = top10["flag"] + " " + top10["name"]

        fig = go.Figure()
        colors = ["#FFD700" if i == 0 else "#FFA500" if i < 3 else "#4a6fa5"
                  for i in range(len(top10))]
        fig.add_trace(go.Bar(
            x=top10["champion_prob"],
            y=top10["display"],
            orientation="h",
            marker_color=colors,
            text=[f"{p:.1f}%" for p in top10["champion_prob"]],
            textposition="outside",
            error_x=dict(
                type="data",
                symmetric=False,
                array=(top10["ci_upper"] - top10["champion_prob"]).tolist(),
                arrayminus=(top10["champion_prob"] - top10["ci_lower"]).tolist(),
                color="rgba(255,255,255,0.4)",
            )
        ))
        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#e0e0e0"),
            xaxis=dict(title="夺冠概率 (%)", gridcolor="#1a2040", color="#e0e0e0"),
            yaxis=dict(autorange="reversed", gridcolor="#1a2040", color="#e0e0e0"),
            height=380,
            margin=dict(l=10, r=60, t=10, b=30),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        st.markdown("### 🗺️ 赛事路线图")
        # 淘汰赛路径
        path_items = champion.get("path", [])
        if path_items:
            for i, p in enumerate(path_items):
                icon = "🏆" if p["round"] == "决赛" else "✅"
                st.markdown(f"""
                <div class='team-card'>
                    <span style='color:#FFD700'>{icon} {p['round']}</span><br>
                    <span style='color:#e0e0e0'>击败 <b>{p['opponent']}</b></span>
                    <span style='color:#FFA500; float:right; font-size:18px'>{p['score']}</span><br>
                    <span style='color:#888; font-size:12px'>{p['decided_by']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("运行预测后显示路径")

    st.divider()

    # ── 架构说明 ───────────────────────────────────
    st.markdown("### ⚙️ 预测模型架构")
    a1, a2, a3, a4 = st.columns(4)
    arch_items = [
        ("Layer 0", "五维评分", "历史底蕴×20% + FIFA排名×30% + 攻防效率×20% + 球员班底×15% + 近期状态×15%", "#FFD700"),
        ("Layer 1", "泊松预测", "λ=1.32×攻击力×防守力×东道主加成，独立泊松分布计算胜平负概率", "#FFA500"),
        ("Layer 2", "赛程推演", "小组赛积分榜→32强淘汰赛三阶段（90分钟/加时/点球）", "#FF8C00"),
        ("Layer 3", "蒙特卡洛", f"N={n_sims:,}次模拟聚合，Wilson 95%置信区间，随机种子42可复现", "#FF6B00"),
    ]
    for col, (layer, title, desc, color) in zip([a1, a2, a3, a4], arch_items):
        with col:
            st.markdown(f"""
            <div class='metric-card' style='text-align:left; min-height:140px'>
                <p style='color:{color}; font-weight:bold; margin:0'>{layer}</p>
                <h4 style='color:{color}; margin:4px 0'>{title}</h4>
                <p style='color:#aaa; font-size:12px; margin:0'>{desc}</p>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ── 各大洲球队分布 ──────────────────────────────
    st.markdown("### 🌍 参赛球队各大洲分布")
    conf_counts = scored["confederation"].value_counts().reset_index()
    conf_counts.columns = ["confederation", "count"]
    conf_map = {"UEFA": "欧洲UEFA", "CONMEBOL": "南美CONMEBOL", "CONCACAF": "北中美CONCACAF",
                "CAF": "非洲CAF", "AFC": "亚洲AFC", "OFC": "大洋洲OFC"}
    conf_counts["confederation_cn"] = conf_counts["confederation"].map(conf_map)

    fig2 = px.pie(
        conf_counts, values="count", names="confederation_cn",
        color_discrete_sequence=["#FFD700", "#FFA500", "#FF8C00", "#4a6fa5", "#2d8a6e", "#8a4a8a"],
        hole=0.4,
    )
    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e0e0e0"),
        height=280,
        margin=dict(l=0, r=0, t=10, b=10),
        legend=dict(font=dict(color="#e0e0e0")),
    )
    fig2.update_traces(textfont_color="#e0e0e0")
    st.plotly_chart(fig2, use_container_width=True)

    with st.expander("📚 数据来源与模型边界"):
        st.markdown(f"""
        - **参赛队与分组：** [FIFA World Cup 2026 官方球队页]({metadata['group_source']})，快照日期 {metadata['group_data_as_of']}。
        - **FIFA 实力：** [FIFA/Coca-Cola 男足世界排名]({metadata['ranking_source_url']})，官方排名日期 {metadata['ranking_as_of']}。
        - **可复现采集：** `python scripts/update_fifa_rankings.py` 可刷新官方排名快照；页面始终显示当前使用的快照日期。
        - **边界：** 攻防、球员班底与近期状态是项目内的透明代理评分，尚未接入即时伤停、首发与比赛事件，结果不代表确定赛果。
        """)
