#!/bin/bash
# 2026世界杯冠军预测Agent — 阿里云ECS一键部署脚本
# 使用方法：
#   1. 将本项目上传到ECS服务器
#   2. SSH登录ECS
#   3. cd 到项目目录
#   4. export DASHSCOPE_API_KEY=你的API密钥
#   5. bash deploy.sh
#
# 前提条件：ECS已安装Docker和Docker Compose

set -e

echo "================================================"
echo "  2026世界杯冠军预测Agent — 阿里云部署"
echo "  全链路阿里生态：Qoder开发 + Qwen推理 + 阿里云部署"
echo "================================================"
echo ""

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo "[1/4] 安装Docker..."
    curl -fsSL https://get.docker.com | sh
    systemctl start docker
    systemctl enable docker
    echo "  Docker安装完成"
else
    echo "[1/4] Docker已安装 ✓"
fi

# 检查Docker Compose
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "[2/4] 安装Docker Compose..."
    curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" \
        -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    echo "  Docker Compose安装完成"
else
    echo "[2/4] Docker Compose已安装 ✓"
fi

# 构建并启动
echo "[3/4] 构建Docker镜像..."
docker compose build --no-cache 2>/dev/null || docker-compose build --no-cache

echo "[4/4] 启动服务..."
docker compose up -d 2>/dev/null || docker-compose up -d

echo ""
echo "================================================"
echo "  部署完成！"
echo ""
echo "  访问地址: http://$(curl -s ifconfig.me 2>/dev/null || echo '你的ECS公网IP'):8501"
echo ""
echo "  常用命令："
echo "    查看日志: docker compose logs -f"
echo "    重启服务: docker compose restart"
echo "    停止服务: docker compose down"
echo ""
echo "  别忘了在阿里云安全组中开放8501端口！"
echo "================================================"
