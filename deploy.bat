@echo off
chcp 65001 >nul
echo ==========================================
echo 软件账号共享管理系统 - Docker 部署
echo ==========================================

REM 创建数据目录
if not exist data mkdir data

REM 构建并启动
docker-compose up -d --build

echo.
echo ==========================================
echo 部署完成！
echo ==========================================
echo 访问地址: http://localhost
echo.
echo 常用命令:
echo   查看日志: docker-compose logs -f
echo   停止服务: docker-compose down
echo   重启服务: docker-compose restart
echo ==========================================
pause
