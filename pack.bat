@echo off
chcp 65001 >nul
echo ========================================
echo   梦幻西游多开工具 - 打包脚本
echo ========================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.8+
    echo   下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

REM 创建虚拟环境（隔离干净的环境）
echo [1/4] 创建虚拟环境...
if exist venv (
    rmdir /s /q venv
)
python -m venv venv

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo [2/4] 安装依赖...
pip install --upgrade pip
pip install pywinauto pywin32 pyinstaller

REM 打包
echo [3/4] 打包中（这可能需要几分钟）...
pyinstaller --onefile --windowed --name "梦幻西游多开工具" --distpath dist mhxy_launcher.py

REM 完成
echo [4/4] 完成！
echo.
if exist dist\梦幻西游多开工具.exe (
    echo [成功] 独立exe已生成: dist\梦幻西游多开工具.exe
    echo.
    echo 文件约 50-100MB，包含完整Python环境
    echo 可直接复制到任何Windows电脑运行，无需安装Python
) else (
    echo [失败] 打包失败，请查看上方错误信息
)

echo.
pause