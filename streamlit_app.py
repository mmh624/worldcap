"""
Streamlit 应用入口 - 2026世界杯冠军预测Agent
全链路阿里生态: Qoder开发 + 通义千问Qwen-Max推理 + 阿里云部署
"""
import streamlit as st
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config.settings import MONTE_CARLO_N

st.set_page_config(
    page_title="2026世界杯冠军预测 Agent",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 全局CSS样式
st.markdown("""
<style>
    .stApp { background-color: #0a0e1a; color: #e0e0e0; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1628 0%, #0a0e1a 100%);
        border-right: 1px solid #1a2040;
    }
    section[data-testid="stSidebar"] .stMarkdown { color: #b0b8d0; }
    h1, h2, h3 { color: #FFD700 !important; }
    h4, h5, h6 { color: #FFA500 !important; }
    .metric-card {
        background: linear-gradient(135deg, #1a2040, #0f1628);
        border: 1px solid #2a3560; border-radius: 12px; padding: 16px;
        text-align: center; transition: all 0.3s ease;
    }
    .metric-card:hover { border-color: #FFD700; box-shadow: 0 0 15px rgba(255,215,0,0.15); }
    .team-card {
        background: #1a2040; border-left: 4px solid #FFD700;
        border-radius: 8px; padding: 12px 16px; margin: 6px 0; transition: all 0.2s ease;
    }
    .team-card:hover { background: #1e2850; border-left-width: 6px; }
    .match-card {
        background: linear-gradient(90deg, #1a2040 0%, #0d1530 50%, #1a2040 100%);
        border: 1px solid #2a3560; border-radius: 10px; padding: 14px;
        margin: 8px 0; text-align: center; transition: all 0.2s ease;
    }
    .match-card:hover { border-color: #4a6fa5; box-shadow: 0 4px 12px rgba(74,111,165,0.2); }
    .champion-banner {
        background: linear-gradient(135deg, #1a1400, #3d2c00, #1a1400);
        border: 2px solid #FFD700; border-radius: 16px; padding: 24px;
        text-align: center; box-shadow: 0 0 30px rgba(255,215,0,0.3);
    }
    .stProgress > div > div > div { background-color: #FFD700; }
    .dataframe { background-color: #1a2040 !important; color: #e0e0e0 !important; }
    .stButton > button {
        background: linear-gradient(135deg, #FFD700, #FFA500);
        color: #0a0e1a; font-weight: bold; border: none; border-radius: 8px;
        transition: all 0.3s ease;
    }
    .stButton > button:hover { transform: translateY(-1px); box-shadow: 0 4px 15px rgba(255,215,0,0.3); }
    hr { border-color: #FFD700; opacity: 0.3; }
    .stSelectbox > div { background-color: #1a2040; }
    .streamlit-expanderHeader { color: #FFD700 !important; background-color: #1a2040; }
    .stTabs [data-baseweb="tab-list"] { gap: 4px; }
    .stTabs [data-baseweb="tab"] { background-color: #1a2040; border-radius: 8px 8px 0 0; color: #aaa; }
    .stTabs [aria-selected="true"] { background-color: #2a3560 !important; color: #FFD700 !important; }
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: #0a0e1a; }
    ::-webkit-scrollbar-thumb { background: #2a3560; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #FFD700; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner="正在初始化预测模型...(首次加载约30-60秒)")
def load_all_predictions():
    from utils.data_loader import load_teams, load_data_metadata
    from models.team_rating import compute_overall_scores
    from models.group_stage import simulate_all_groups, get_group_qualifiers
    from models.knockout import build_bracket_r32, simulate_full_knockout
    from models.champion import run_monte_carlo, get_champion_prediction
    teams = load_teams()
    metadata = load_data_metadata()
    scored = compute_overall_scores(teams)
    group_results = simulate_all_groups(scored, mode="deterministic")
    top2, best_thirds = get_group_qualifiers(group_results)
    bracket = build_bracket_r32(top2, best_thirds, scored)
    knockout = simulate_full_knockout(bracket, scored, mode="deterministic")
    mc_results = run_monte_carlo(scored, n_sims=MONTE_CARLO_N)
    champion_pred = get_champion_prediction(scored, mc_results)
    return {
        "teams": teams, "metadata": metadata, "scored": scored,
        "group_results": group_results, "top2": top2, "best_thirds": best_thirds,
        "bracket": bracket, "knockout": knockout,
        "mc_results": mc_results, "champion_pred": champion_pred,
    }

# 侧边栏
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding:12px 0'>
        <span style='font-size:52px'>&#9917;</span>
        <h2 style='color:#FFD700; margin:8px 0'>&#19990;&#30028;&#26479;&#39044;&#27979;</h2>
        <p style='color:#888; font-size:12px'>2026 FIFA World Cup</p>
        <p style='color:#888; font-size:12px'>&#32654;&#22269; &middot; &#21152;&#25343;&#22823; &middot; &#22822;&#35199;&#21733;</p>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "nav", ["home", "analysis", "groups", "bracket", "champion", "match", "scenario"],
        format_func=lambda x: {
            "home": "\U0001f3e0 \u9996\u9875\u603b\u89c8",
            "analysis": "\U0001f4ca \u7403\u961f\u5b9e\u529b\u699c",
            "groups": "\U0001f3df\ufe0f \u5c0f\u7ec4\u8d5b\u9884\u6d4b",
            "bracket": "\U0001f3c6 \u6dd8\u6c70\u8d5b\u5bf9\u9635",
            "champion": "\U0001f947 \u51a0\u519b\u9884\u6d4b",
            "match": "\U0001f50d \u5355\u573a\u9884\u6d4b",
            "scenario": "\U0001f52c \u60c5\u666f\u6a21\u62df\u5668",
        }.get(x, x),
        label_visibility="collapsed",
        key="nav_radio",
    )
    st.divider()
    st.markdown(
        f"<p style='color:#666; font-size:11px; text-align:center'>"
        f"\u56db\u5c42\u53ef\u89e3\u91ca\u9884\u6d4b\u67b6\u6784<br>"
        f"\u6cca\u677e + \u8499\u7279\u5361\u6d1b x {MONTE_CARLO_N:,}</p>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<p style='color:#555; font-size:10px; text-align:center'>"
        "\u5168\u94fe\u8def\u963f\u91cc\u751f\u6001<br>"
        "Qoder &middot; Qwen-Max &middot; \u963f\u91cc\u4e91</p>",
        unsafe_allow_html=True,
    )
    with st.expander("\u2699\ufe0f Qwen API\u8bbe\u7f6e"):
        _ak = st.text_input(
            "DashScope API Key", type="password",
            value=os.environ.get("DASHSCOPE_API_KEY", ""),
            key="sidebar_ak",
        )
        if _ak:
            os.environ["DASHSCOPE_API_KEY"] = _ak
            from config import settings
            settings.QWEN_API_KEY = _ak
            st.success("API Key\u5df2\u8bbe\u7f6e (Qwen-Max)")

data = load_all_predictions()

if page == "home":
    from app.home import render_home
    render_home(data)
elif page == "analysis":
    from app.analysis import render_analysis
    render_analysis(data)
elif page == "groups":
    from app.groups import render_groups
    render_groups(data)
elif page == "bracket":
    from app.bracket import render_bracket
    render_bracket(data)
elif page == "champion":
    from app.champion_page import render_champion
    render_champion(data)
elif page == "match":
    from app.match_detail import render_match_detail
    render_match_detail(data)
elif page == "scenario":
    from app.scenario import render_scenario
    render_scenario(data)
