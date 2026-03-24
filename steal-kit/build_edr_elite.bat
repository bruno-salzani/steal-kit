# Build EDR Elite com Poetry e PyInstaller

echo "=== BUILD EDR ELITE - SECURITY SYSTEM ==="
echo.

# 1. Instalar Poetry (se necessário)
echo "1. Verificando Poetry..."
poetry --version
if %errorlevel% neq 0 (
    echo "Instalando Poetry..."
    pip install poetry
)

echo.
echo "2. Instalando dependências do projeto..."
poetry install

echo.
echo "3. Criando builds com Poetry..."
poetry build

echo.
echo "4. Arquivos Python Wheel gerados:"
dir dist\*.whl

echo.
echo "5. Criando executáveis com PyInstaller..."

# Build do Agente EDR
echo "   - Agente EDR (stealth mode)..."
poetry run pyinstaller edr_agent/agent.py `
    --onefile `
    --name "EDR_Agent_Elite" `
    --windowed `
    --icon=edr_agent.ico `
    --add-data "edr_agent/modules;modules" `
    --hidden-import "edr_agent.modules.*" `
    --hidden-import "psutil" `
    --hidden-import "win32api" `
    --hidden-import "win32con" `
    --hidden-import "win32process" `
    --hidden-import "win32security" `
    --clean `
    --noconfirm

# Build do Servidor
echo "   - Servidor EDR..."
poetry run pyinstaller edr_server/server.py `
    --onefile `
    --name "EDR_Server_Elite" `
    --console `
    --icon=edr_server.ico `
    --hidden-import "fastapi" `
    --hidden-import "uvicorn" `
    --hidden-import "websockets" `
    --hidden-import "sklearn" `
    --clean `
    --noconfirm

echo.
echo "6. Build do Simulador de Ameaças..."
poetry run pyinstaller simulate_threat.py `
    --onefile `
    --name "EDR_Threat_Simulator" `
    --console `
    --icon=simulator.ico `
    --clean `
    --noconfirm

echo.
echo "7. Arquivos executáveis gerados:"
dir dist\*.exe

echo.
echo "8. Criando pacote de distribuição..."
mkdir EDR_Elite_Package
xcopy dist\*.exe EDR_Elite_Package\
xcopy edr_behavioral_baseline.json EDR_Elite_Package\
xcopy edr_forensic_data.json EDR_Elite_Package\
xcopy sysmon_config.xml EDR_Elite_Package\
echo. > EDR_Elite_Package\README_Instalacao.txt

echo.
echo "=== BUILD EDR ELITE CONCLUÍDO ==="
echo.
echo "📁 Arquivos finais em: EDR_Elite_Package"
echo "🚀 Agora você pode distribuir o sistema EDR!"
echo.
echo "Para instalar:"
echo "1. Execute EDR_Server_Elite.exe no servidor central"
echo "2. Execute EDR_Agent_Elite.exe nos endpoints protegidos"
echo "3. Use EDR_Threat_Simulator.exe para testar detecções"
pause