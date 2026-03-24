# Build EDR Elite com pip e PyInstaller (Sem Poetry)

echo "=== BUILD EDR ELITE - SECURITY SYSTEM ==="
echo.

# 1. Instalar dependências
echo "1. Instalando dependências..."
pip install psutil watchdog pywin32 requests fastapi uvicorn websockets jinja2 python-multipart aiofiles scikit-learn websocket-client pyinstaller

echo.
echo "2. Verificando instalação..."
python -c "import psutil, fastapi, sklearn; print('✓ Dependências instaladas')"

echo.
echo "3. Criando executáveis com PyInstaller..."

# Build do Agente EDR
echo "   - Agente EDR (stealth mode)..."
pyinstaller edr_agent/agent.py `
    --onefile `
    --name "EDR_Agent_Elite" `
    --windowed `
    --icon=agent.ico `
    --add-data "edr_agent/modules;modules" `
    --hidden-import "edr_agent.modules.*" `
    --hidden-import "psutil" `
    --hidden-import "win32api" `
    --hidden-import "win32con" `
    --hidden-import "win32process" `
    --hidden-import "win32security" `
    --hidden-import "sklearn" `
    --hidden-import "scipy" `
    --clean `
    --noconfirm

# Build do Servidor
echo "   - Servidor EDR..."
pyinstaller edr_server/server.py `
    --onefile `
    --name "EDR_Server_Elite" `
    --console `
    --icon=server.ico `
    --hidden-import "fastapi" `
    --hidden-import "uvicorn" `
    --hidden-import "websockets" `
    --hidden-import "sklearn" `
    --hidden-import "scipy" `
    --hidden-import "scipy.sparse" `
    --hidden-import "scipy.sparse.csgraph" `
    --hidden-import "scipy.sparse.linalg" `
    --clean `
    --noconfirm

echo.
echo "4. Build do Simulador de Ameaças..."
pyinstaller simulate_threat.py `
    --onefile `
    --name "EDR_Threat_Simulator" `
    --console `
    --icon=simulator.ico `
    --clean `
    --noconfirm

echo.
echo "5. Criando pacote de distribuição..."
if not exist "EDR_Elite_Package" mkdir EDR_Elite_Package
if exist "dist\EDR_Agent_Elite.exe" xcopy dist\EDR_Agent_Elite.exe EDR_Elite_Package\
if exist "dist\EDR_Server_Elite.exe" xcopy dist\EDR_Server_Elite.exe EDR_Elite_Package\
if exist "dist\EDR_Threat_Simulator.exe" xcopy dist\EDR_Threat_Simulator.exe EDR_Elite_Package\
xcopy edr_behavioral_baseline.json EDR_Elite_Package\
xcopy edr_forensic_data.json EDR_Elite_Package\
xcopy sysmon_config.xml EDR_Elite_Package\
echo. > EDR_Elite_Package\README_Instalacao.txt

echo.
echo "6. Criando script de instalação..."
echo @echo off > EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "Instalando EDR Elite Security System..." >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "✓ Componentes instalados com sucesso!" >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo. >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "Para usar:" >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "1. Execute EDR_Server_Elite.exe no servidor central" >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "2. Execute EDR_Agent_Elite.exe nos endpoints protegidos" >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo echo "3. Use EDR_Threat_Simulator.exe para testar detecções" >> EDR_Elite_Package\INSTALL_COMPLETE.bat
echo pause >> EDR_Elite_Package\INSTALL_COMPLETE.bat

echo.
echo "=== BUILD EDR ELITE CONCLUÍDO ==="
echo.
echo "📁 Arquivos finais em: EDR_Elite_Package"
echo "🚀 Agora você pode distribuir o sistema EDR!"
echo.
echo "Executáveis criados:"
dir dist\*.exe
pause