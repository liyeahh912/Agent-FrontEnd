@echo off
chcp 65001 >nul
title PowerMind 300 - 一键启动器
color 0A

echo ========================================
echo    PowerMind 300 一键启动程序
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: Python未安装或未添加到PATH
    echo 请先安装Python并确保在PATH中
    pause
    exit /b 1
)

REM 检查项目目录
if not exist "session_rag_agent" (
    echo ❌ 错误: 找不到session_rag_agent目录
    pause
    exit /b 1
)

if not exist "vue-frontend" (
    echo ❌ 错误: 找不到vue-frontend目录
    pause
    exit /b 1
)

echo ✅ 检查通过: Python已安装，项目目录存在
echo.

REM 设置环境变量
set PROJECT_ROOT=%~dp0
echo 项目根目录: %PROJECT_ROOT%
echo.

echo ========================================
echo           停止现有服务
echo ========================================
echo.

REM 停止可能正在运行的服务
echo 停止可能正在运行的Python进程...
taskkill /f /im python.exe 2>nul
timeout /t 2 /nobreak >nul

echo ========================================
echo           启动服务
echo ========================================
echo.

REM 启动后端API服务器 (端口: 8003)
echo [1/2] 启动后端API服务器 (端口: 8003)...
start "PowerMind 300 - 后端API" cmd /k "cd /d "%PROJECT_ROOT%session_rag_agent" && python direct_api_server.py --port 8003"
echo ✅ 后端API服务器启动命令已发送
timeout /t 5 /nobreak >nul

REM 启动前端HTTP服务器 (端口: 8080)
echo [2/2] 启动前端HTTP服务器 (端口: 8080)...
start "PowerMind 300 - 前端HTTP" cmd /k "cd /d "%PROJECT_ROOT%vue-frontend" && python -m http.server 8080"
echo ✅ 前端HTTP服务器启动命令已发送
timeout /t 3 /nobreak >nul

echo ========================================
echo           等待服务启动
echo ========================================
echo.

echo 等待服务启动 (10秒)...
timeout /t 10 /nobreak >nul

echo ========================================
echo           服务状态检查
echo ========================================
echo.

REM 检查后端API服务器
echo 检查后端API服务器...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8003/api/health' -Method Get -UseBasicParsing -TimeoutSec 3; Write-Host '✅ 后端API服务器: 运行中 (http://localhost:8003)'; Write-Host '    API文档: http://localhost:8003/docs' } catch { Write-Host '❌ 后端API服务器: 启动失败' }"

REM 检查前端HTTP服务器
echo 检查前端HTTP服务器...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:8080' -Method Get -UseBasicParsing -TimeoutSec 3; Write-Host '✅ 前端HTTP服务器: 运行中 (http://localhost:8080)' } catch { Write-Host '❌ 前端HTTP服务器: 启动失败' }"

echo.
echo ========================================
echo           访问信息
echo ========================================
echo.
echo 🌐 前端界面: http://localhost:8080
echo 📚 API文档: http://localhost:8003/docs
echo.
echo 📋 可用API端点:
echo    - 聊天: http://localhost:8003/api/chat (POST)
echo    - 知识库: http://localhost:8003/api/knowledge-bases (GET)
echo    - 系统状态: http://localhost:8003/api/system-status (GET)
echo    - 价格趋势: http://localhost:8003/api/price-trend (GET)
echo    - 成交量趋势: http://localhost:8003/api/volume-trend (GET)
echo.
echo ⚠️  注意: 请勿关闭启动的CMD窗口，否则服务将停止
echo.

echo ========================================
echo           打开浏览器界面
echo ========================================
echo.
echo 正在打开浏览器...
start http://localhost:8080
echo ✅ 浏览器已打开
echo.

echo ========================================
echo           操作指南
echo ========================================
echo.
echo 1. 浏览器已自动打开前端界面
echo 2. 使用PowerMind 300进行对话和数据分析
echo 3. 查看API文档: http://localhost:8003/docs
echo 4. 按任意键查看演示...
echo.
pause

echo.
echo ========================================
echo           功能演示
echo ========================================
echo.
echo 正在测试聊天功能...
powershell -Command "$body = @{message='公司年假政策是什么？'; session_id='demo_session'} | ConvertTo-Json; try { $response = Invoke-WebRequest -Uri 'http://localhost:8003/api/chat' -Method Post -Body $body -ContentType 'application/json' -UseBasicParsing -TimeoutSec 5; $result = $response.Content | ConvertFrom-Json; Write-Host '✅ 聊天功能测试成功'; Write-Host '   问题: 公司年假政策是什么？'; Write-Host '   响应: ' -NoNewline; Write-Host $result.data.response.Substring(0, [Math]::Min(50, $result.data.response.Length))'...' } catch { Write-Host '❌ 聊天功能测试失败' }"

echo.
echo ========================================
echo           服务管理
echo ========================================
echo.
echo 要停止所有服务:
echo 1. 关闭所有打开的CMD窗口 (标题包含"PowerMind 300")
echo 2. 或按Ctrl+C在各自窗口中停止
echo.
echo 按任意键退出启动器...
pause
exit /b 0
