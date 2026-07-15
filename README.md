# ⚽ 2026世界杯冠军预测 Agent

> **全链路阿里生态** | Qoder AI开发 · 通义千问 Qwen-Max 推理 · 阿里云部署

## 🏆 项目简介

基于四层可解释预测架构的2026年FIFA世界杯冠军预测Agent。系统对48支参赛球队进行五维评分、泊松分布比分预测、三阶段淘汰赛模拟（90分钟/加时赛/点球大战），通过10,000次蒙特卡洛模拟聚合夺冠概率，并由通义千问Qwen-Max生成专业分析报告。

**预测冠军：🇦🇷 阿根廷**（确定性决赛对阵：🇫🇷 法国 vs 🇦🇷 阿根廷，夺冠概率 12.3%）

**在线体验：** http://39.96.196.246:8501

## 🌟 核心亮点

- **四层白盒架构**：五维评分 → 泊松预测 → 淘汰赛推演 → 蒙特卡洛聚合，每层可解释
- **7大功能页面**：首页总览、球队实力榜、小组赛预测、淘汰赛对阵树、冠军预测、单场分析、情景模拟器
- **AI对话式分析**：通义千问Qwen-Max实时回答用户自定义问题
- **情景模拟器**："如果...会怎样"假设分析，拖动滑块实时观察预测变化
- **深色世界杯主题**：金色(#FFD700)主色调，交互式图表，CSS动画特效
- **全链路阿里生态**：Qoder开发 + Qwen-Max推理 + 阿里云ECS部署

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit 前端 (8501)                     │
│  首页 │ 实力榜 │ 小组赛 │ 淘汰赛 │ 冠军 │ 单场 │ 情景模拟    │
├─────────────────────────────────────────────────────────────┤
│                    四层预测引擎                               │
│  Layer 0: 五维评分 (team_rating.py)                          │
│  Layer 1: 泊松单场 (group_stage.py)                          │
│  Layer 2: 淘汰赛推演 (knockout.py)                           │
│  Layer 3: 蒙特卡洛 (champion.py)                             │
├─────────────────────────────────────────────────────────────┤
│  数据层: teams_2026.json + fifa_rankings.json                │
│  AI层:   通义千问 Qwen-Max (dashscope SDK)                   │
│  配置层: config/settings.py (全局单源参数)                    │
│  部署层: 阿里云 ECS + systemd 服务                           │
└─────────────────────────────────────────────────────────────┘
```

## 📊 预测模型

| 层级 | 模块 | 方法 | 说明 |
|------|------|------|------|
| Layer 0 | 五维评分 | 加权归一化 | 历史底蕴20% + FIFA排名30% + 攻防效率20% + 球员班底15% + 近期状态15% |
| Layer 1 | 泊松预测 | 独立泊松分布 | λ=1.32×攻击力×(1/防守力)×东道主加成，计算胜平负概率和最优比分 |
| Layer 2 | 赛程推演 | 三阶段制胜 | 90分钟→加时赛(λ×0.33)→点球大战(55%基础胜率+实力微调) |
| Layer 3 | 蒙特卡洛 | N=10,000次 | 全赛程独立模拟，Wilson 95%置信区间，种子42可复现 |

## 🚀 快速启动

### 环境要求
- Python 3.10+

### 安装与运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 快速验证
python verify_quick.py

# 3. 启动Streamlit前端
streamlit run streamlit_app.py

# 4. (可选) 启动FastAPI后端
python -m backend.main
```

## ☁️ 阿里云部署

本项目部署在阿里云ECS，通过 systemd 服务管理，支持开机自启和崩溃自动恢复。

```bash
# 1. SSH登录服务器
ssh root@ECS公网IP

# 2. 克隆代码
cd /opt && git clone https://gitee.com/mei-minghao/worldcup.git worldcap

# 3. 安装依赖
cd /opt/worldcap
python3 -m venv venv
source venv/bin/activate
pip install -i https://mirrors.aliyun.com/pypi/simple/ -r requirements.txt

# 4. 创建systemd服务
cat > /etc/systemd/system/worldcup.service << 'EOF'
[Unit]
Description=WorldCup2026 Streamlit App
After=network.target

[Service]
WorkingDirectory=/opt/worldcap
ExecStart=/opt/worldcap/venv/bin/streamlit run streamlit_app.py --server.port=8501 --server.address=0.0.0.0
Environment=DASHSCOPE_API_KEY=你的API密钥
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# 5. 启动服务
systemctl daemon-reload && systemctl enable worldcup && systemctl start worldcup
```

部署完成后访问：`http://ECS公网IP:8501`

> 需在阿里云安全组中开放TCP 8501端口

## 📁 项目结构

```
worldcup2026/
├── app/                    # Streamlit前端页面
│   ├── home.py            # 首页总览
│   ├── analysis.py        # 球队实力分析
│   ├── groups.py          # 小组赛预测
│   ├── bracket.py         # 淘汰赛对阵树
│   ├── champion_page.py   # 冠军预测+AI对话
│   ├── match_detail.py    # 单场预测分析
│   └── scenario.py        # 情景模拟器（创新功能）
├── backend/               # FastAPI后端
│   ├── main.py            # API服务
│   └── services/
│       └── qwen_service.py # 通义千问Qwen推理引擎
├── models/                # 四层预测模型
│   ├── team_rating.py     # Layer 0: 五维评分
│   ├── group_stage.py     # Layer 1: 泊松+小组赛
│   ├── knockout.py        # Layer 2: 淘汰赛推演
│   └── champion.py        # Layer 3: 蒙特卡洛
├── config/
│   └── settings.py        # 全局配置
├── data/
│   ├── teams_2026.json    # 48支球队数据
│   └── fifa_rankings_*.json # FIFA排名快照
├── utils/
│   └── data_loader.py     # 数据加载与验证
├── scripts/
│   └── update_fifa_rankings.py # FIFA排名更新脚本
├── Dockerfile             # Docker容器配置
├── docker-compose.yml     # 服务编排
├── streamlit_app.py       # Streamlit应用入口
├── tests/
│   └── test_models.py     # 模型单元测试
├── verify.py              # 完整验证脚本
├── verify_quick.py        # 快速验证脚本
└── requirements.txt       # Python依赖
```

## 🔧 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 开发工具 | **Qoder** | AI编程助手，全链路代码生成与调试 |
| AI推理 | **通义千问 Qwen-Max** | 对话分析、推理报告、问答交互 |
| 前端框架 | Streamlit | 可视化交互界面 |
| 后端服务 | FastAPI + Uvicorn | REST API服务 |
| 数据处理 | Pandas + NumPy | 数据处理与计算 |
| 可视化 | Plotly + Matplotlib | 交互式图表 |
| 统计计算 | Scipy | 泊松分布、蒙特卡洛 |
| 云服务 | **阿里云 ECS** | systemd服务部署 |
| AI SDK | dashscope | 通义千问官方SDK |

## 📊 数据来源

- **参赛队与分组**：[FIFA World Cup 2026 官方球队页](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/teams/)
- **FIFA排名**：[FIFA/Coca-Cola 男足世界排名](https://inside.fifa.com/fifa-world-ranking/men)
- **排名刷新脚本**：`python scripts/update_fifa_rankings.py`

## 🔍 API 接口

```
GET /api/teams              # 48支球队信息
GET /api/groups             # 12组小组赛积分榜
GET /api/knockout           # 淘汰赛各轮对阵结果
GET /api/champion           # 冠军预测 + 推理路径
GET /api/probs?top=20       # 夺冠概率排行榜
GET /api/match?team_a=ARG&team_b=FRA  # 单场预测
GET /api/reasoning/ARG      # 冠军推理报告
```

## 📝 许可

本项目为 Qoder码力星期四·世界杯挑战赛 参赛作品。

---

*本项目全链路使用阿里生态开发：Qoder（AI编程工具）+ 通义千问 Qwen-Max（推理引擎）+ 阿里云（云部署平台）*
# ⚽ 2026世界杯冠军预测 Agent

> **全链路阿里生态** | Qoder AI开发 · 通义千问 Qwen-Max 推理 · 阿里云部署

## 🏆 项目简介

基于四层可解释预测架构的2026年FIFA世界杯冠军预测Agent。系统对48支参赛球队进行五维评分、泊松分布比分预测、三阶段淘汰赛模拟（90分钟/加时赛/点球大战），通过10,000次蒙特卡洛模拟聚合夺冠概率，并由通义千问Qwen-Max生成专业分析报告。

**预测冠军：🇦🇷 阿根廷**

## 🌟 核心亮点

- **四层白盒架构**：五维评分 → 泊松预测 → 淘汰赛推演 → 蒙特卡洛聚合，每层可解释
- **7大功能页面**：首页总览、球队实力榜、小组赛预测、淘汰赛对阵树、冠军预测、单场分析、情景模拟器
- **AI对话式分析**：通义千问Qwen-Max实时回答用户自定义问题
- **情景模拟器**："如果...会怎样"假设分析，拖动滑块实时观察预测变化
- **深色世界杯主题**：金色(#FFD700)主色调，交互式图表，CSS动画特效
- **全链路阿里生态**：Qoder开发 + Qwen-Max推理 + 阿里云ECS部署

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit 前端 (8501)                     │
│  首页 │ 实力榜 │ 小组赛 │ 淘汰赛 │ 冠军 │ 单场 │ 情景模拟    │
├─────────────────────────────────────────────────────────────┤
│                    FastAPI 后端 (8000)                       │
│  /api/teams │ /api/groups │ /api/knockout │ /api/champion   │
├─────────────────────────────────────────────────────────────┤
│                    四层预测引擎                               │
│  Layer 0: 五维评分 (team_rating.py)                          │
│  Layer 1: 泊松单场 (group_stage.py)                          │
│  Layer 2: 淘汰赛推演 (knockout.py)                           │
│  Layer 3: 蒙特卡洛 (champion.py)                             │
├─────────────────────────────────────────────────────────────┤
│  数据层: teams_2026.json + fifa_rankings.json                │
│  AI层:   通义千问 Qwen-Max (dashscope SDK)                   │
│  配置层: config/settings.py (全局单源参数)                    │
└─────────────────────────────────────────────────────────────┘
```

## 📊 预测模型

| 层级 | 模块 | 方法 | 说明 |
|------|------|------|------|
| Layer 0 | 五维评分 | 加权归一化 | 历史底蕴20% + FIFA排名30% + 攻防效率20% + 球员班底15% + 近期状态15% |
| Layer 1 | 泊松预测 | 独立泊松分布 | λ=1.32×攻击力×(1/防守力)×东道主加成，计算胜平负概率和最优比分 |
| Layer 2 | 赛程推演 | 三阶段制胜 | 90分钟→加时赛(λ×0.33)→点球大战(55%基础胜率+实力微调) |
| Layer 3 | 蒙特卡洛 | N=10,000次 | 全赛程独立模拟，Wilson 95%置信区间，种子42可复现 |

## 🚀 快速启动

### 环境要求
- Python 3.10+
- pip

### 安装与运行

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 快速验证
python verify_quick.py

# 3. 启动Streamlit前端
streamlit run streamlit_app.py

# 4. (可选) 启动FastAPI后端
python -m backend.main
```

### 配置Qwen AI推理（可选但推荐）

```bash
# 设置DashScope API Key环境变量
export DASHSCOPE_API_KEY=你的API密钥
```

或在Streamlit侧边栏的「Qwen API设置」中输入。

## ☁️ 阿里云部署

### 一键Docker部署

```bash
# 1. SSH登录阿里云ECS
ssh root@你的ECS公网IP

# 2. 上传项目（或用git clone）
scp -r ./worldcup2026 root@你的ECS公网IP:/opt/

# 3. 设置API Key并执行部署
cd /opt/worldcup2026
export DASHSCOPE_API_KEY=你的API密钥
bash deploy.sh
```

部署完成后访问：`http://ECS公网IP:8501`

> 别忘了在阿里云安全组中开放8501端口！

## 📁 项目结构

```
worldcup2026/
├── app/                    # Streamlit前端页面
│   ├── home.py            # 首页总览
│   ├── analysis.py        # 球队实力分析
│   ├── groups.py          # 小组赛预测
│   ├── bracket.py         # 淘汰赛对阵树
│   ├── champion_page.py   # 冠军预测+AI对话
│   ├── match_detail.py    # 单场预测分析
│   └── scenario.py        # 情景模拟器（创新功能）
├── backend/               # FastAPI后端
│   ├── main.py            # API服务
│   └── services/
│       └── qwen_service.py # 通义千问Qwen推理引擎
├── models/                # 四层预测模型
│   ├── team_rating.py     # Layer 0: 五维评分
│   ├── group_stage.py     # Layer 1: 泊松+小组赛
│   ├── knockout.py        # Layer 2: 淘汰赛推演
│   └── champion.py        # Layer 3: 蒙特卡洛
├── config/
│   └── settings.py        # 全局配置
├── data/
│   ├── teams_2026.json    # 48支球队数据
│   └── fifa_rankings_*.json # FIFA排名快照
├── utils/
│   └── data_loader.py     # 数据加载与验证
├── Dockerfile             # Docker容器配置
├── docker-compose.yml     # 服务编排
├── deploy.sh              # 阿里云一键部署脚本
├── streamlit_app.py       # Streamlit应用入口
└── requirements.txt       # Python依赖
```

## 🔧 技术栈

| 组件 | 技术 | 说明 |
|------|------|------|
| 开发工具 | **Qoder** | 阿里云AI编程助手，全链路代码生成与调试 |
| AI推理 | **通义千问 Qwen-Max** | 对话分析、推理报告、问答交互 |
| 前端框架 | Streamlit | 可视化交互界面 |
| 后端服务 | FastAPI + Uvicorn | REST API服务 |
| 数据处理 | Pandas + NumPy | 数据处理与计算 |
| 可视化 | Plotly + Matplotlib | 交互式图表 |
| 统计计算 | Scipy | 泊松分布、蒙特卡洛 |
| 云服务 | **阿里云 ECS** | Docker容器化部署 |
| AI SDK | dashscope | 通义千问官方SDK |

## 📊 数据来源

- **参赛队与分组**：[FIFA World Cup 2026 官方球队页](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/teams/)
- **FIFA排名**：[FIFA/Coca-Cola 男足世界排名](https://inside.fifa.com/fifa-world-ranking/men)
- **排名刷新脚本**：`python scripts/update_fifa_rankings.py`

## 📝 许可

本项目为 Qoder码力星期四·世界杯挑战赛 参赛作品。

---

*本项目全链路使用阿里生态开发：Qoder（AI编程工具）+ 通义千问 Qwen-Max（推理引擎）+ 阿里云（云部署平台）*
# ⚽ 2026世界杯冠军预测 Agent

基于四层可解释预测架构的2026年美加墨世界杯冠军预测系统。

## 预测结果

**预测冠军：🇦🇷 阿根廷**<br>
确定性决赛对阵：🇫🇷 法国 vs 🇦🇷 阿根廷<br>
夺冠概率：12.3%（固定随机种子 42，蒙特卡洛 10,000 次）

---

## 快速启动

### 1. 安装依赖

```bash
cd worldcup2026
pip install -r requirements.txt
```

### 2. 启动可视化界面

```bash
python -m streamlit run streamlit_app.py
```

浏览器打开 `http://localhost:8501`

### 3. 启动 API 服务（可选）

```bash
python backend/main.py
```

API 文档：`http://localhost:8000/docs`

---

## 配置 Qwen API（可选）

设置环境变量后，推理分析将由通义千问生成（否则自动使用规则模板）：

```bash
# Windows
set DASHSCOPE_API_KEY=你的API_KEY

# 或在应用侧边栏 ⚙️ 设置中直接填入
```

API Key 申请：https://dashscope.aliyuncs.com

---

## 功能页面

| 页面 | 内容 |
|------|------|
| 🏠 首页总览 | 冠军预测速览、夺冠概率TOP10、架构说明 |
| 📊 球队实力榜 | 五维雷达图、攻防气泡图、48队完整评分表 |
| 🏟️ 小组赛预测 | 12组积分表、72场比分预测、胜平负概率 |
| 🏆 淘汰赛对阵 | Plotly赛程树、32强到决赛逐轮对阵 |
| 🥇 冠军预测 | 蒙特卡洛概率、仪表盘、Qwen推理报告下载 |
| 🔍 单场预测 | 任意两队对战预测、比分热力图、实时Qwen分析 |

---

## 预测模型架构

```
Layer 0: 五维度球队评分
  历史底蕴(20%) + FIFA排名(30%) + 攻防效率(20%) + 球员班底(15%) + 近期状态(15%)
        ↓
Layer 1: 泊松单场预测
  λ = 1.32 × 攻击力 × (1/防守力) × 东道主加成
  → 独立泊松分布计算胜平负概率 + 最优比分
        ↓
Layer 2: 赛程推演
  小组赛(12组×6场) → 积分榜 → 32强出线
  淘汰赛: 90分钟 → 加时赛(λ×0.33) → 点球(55%)
        ↓
Layer 3: 蒙特卡洛聚合
  N=10,000次模拟 → 夺冠概率 + Wilson 95% CI
  固定随机种子 42 保证结果可复现
```

---

## 数据来源与更新

- 48 队与 A-L 组分组：[FIFA 2026 世界杯最终抽签结果](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/final-draw-results)
- FIFA 实力因子：[FIFA/Coca-Cola 男足世界排名](https://inside.fifa.com/fifa-world-ranking/men)，当前快照日期为 `2026-06-11`
- 32 强种子位与晋级路径：[FIFA 2026 世界杯官方赛程](https://www.fifa.com/en/tournaments/mens/worldcup/canadamexicousa2026/articles/match-schedule-fixtures-results-teams-stadiums)

更新官方排名快照：

```bash
python scripts/update_fifa_rankings.py
```

数据加载时会检查 48 队、12 组各 4 队、球队 ID 唯一性及排名覆盖完整性，校验失败会直接报错。

---

## 验证

```bash
python -m unittest discover -s tests -v
python verify_quick.py
python verify.py
```

浏览器端验证截图位于 [`output/playwright/`](output/playwright/)。

---

## API 接口

```
GET /api/teams              # 48支球队信息
GET /api/groups             # 12组小组赛积分榜
GET /api/knockout           # 淘汰赛各轮对阵结果
GET /api/champion           # 冠军预测 + 推理路径
GET /api/probs?top=20       # 夺冠概率排行榜
GET /api/match?team_a=ARG&team_b=FRA  # 单场预测
GET /api/reasoning/ARG      # 冠军推理报告
```

---

## 项目结构

```
worldcup2026/
├── streamlit_app.py        # Streamlit 主入口
├── requirements.txt        # 依赖清单
├── verify_quick.py         # 快速验证（无蒙特卡洛）
├── verify.py               # 完整验证（含蒙特卡洛）
├── config/
│   └── settings.py         # 全局配置（权重、API Key等）
├── data/
│   ├── teams_2026.json     # 2026世界杯官方分组数据（48队12组）
│   └── fifa_rankings_2026-06-11.json # FIFA官方排名快照
├── scripts/
│   └── update_fifa_rankings.py # 官方排名更新脚本
├── tests/
│   └── test_models.py      # 数据、赛制与可复现性测试
├── utils/
│   └── data_loader.py      # 数据加载工具
├── models/
│   ├── team_rating.py      # Layer 0: 五维度评分
│   ├── group_stage.py      # Layer 1+2: 泊松预测+小组赛
│   ├── knockout.py         # Layer 2: 淘汰赛三阶段
│   └── champion.py         # Layer 3: 蒙特卡洛聚合
├── backend/
│   ├── main.py             # FastAPI 服务
│   └── services/
│       └── qwen_service.py # Qwen API 推理（支持降级模板）
└── app/
    ├── home.py             # 首页
    ├── analysis.py         # 球队实力分析
    ├── groups.py           # 小组赛
    ├── bracket.py          # 淘汰赛对阵树
    ├── champion_page.py    # 冠军预测
    └── match_detail.py     # 单场预测
```

---

## 球队ID参考（常用）

| ID | 球队 | 小组 |
|----|------|------|
| ARG | 🇦🇷 阿根廷 | J |
| FRA | 🇫🇷 法国 | I |
| BRA | 🇧🇷 巴西 | C |
| ESP | 🇪🇸 西班牙 | H |
| ENG | 🏴󠁧󠁢󠁥󠁮󠁧󠁿 英格兰 | L |
| GER | 🇩🇪 德国 | E |
| POR | 🇵🇹 葡萄牙 | K |
| NED | 🇳🇱 荷兰 | F |
| BEL | 🇧🇪 比利时 | G |
| BIH | 🇧🇦 波黑 | B |

---

## 技术栈

- **Python 3.10+** | Streamlit | FastAPI | Pandas | NumPy | Plotly | Matplotlib
- **AI推理**：通义千问 Qwen API（dashscope）
- **算法**：泊松分布 · 蒙特卡洛模拟 · Wilson置信区间
