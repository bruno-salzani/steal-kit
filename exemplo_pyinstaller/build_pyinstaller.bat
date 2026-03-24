# Build com PyInstaller - Passo a Passo

echo "=== BUILD COM PYINSTALLER ==="
echo.

# 1. Instalar PyInstaller
echo "1. Instalando PyInstaller..."
pip install pyinstaller

echo.
echo "2. Criando executável simples..."
pyinstaller meu_app.py --onefile --windowed --name "MeuAppPython"

echo.
echo "3. Criando executável avançado (com ícone e versão)..."
pyinstaller meu_app.py `
    --onefile `
    --windowed `
    --name "MeuAppPythonPro" `
    --icon=icone.ico `
    --version-file=version.txt `
    --add-data "config.json;." `
    --hidden-import "tkinter" `
    --hidden-import "tkinter.messagebox" `
    --clean `
    --noconfirm

echo.
echo "4. Arquivos gerados:"
dir dist

echo.
echo "5. Testar o executável:"
echo "   dist\MeuAppPython.exe"

echo.
echo "=== OPÇÕES IMPORTANTES DO PYINSTALLER ==="
echo "   --onefile          # Criar um único arquivo executável"
echo "   --windowed         # Sem console (apenas GUI)"
echo "   --console          # Com console"
echo "   --icon=arquivo.ico # Ícone do executável"
echo "   --name nome        # Nome do executável"
echo "   --add-data         # Adicionar arquivos extras"
echo "   --hidden-import    # Importações ocultas"
echo "   --clean            # Limpar cache antes de build"
echo "   --noconfirm        # Não pedir confirmação"

echo.
echo "=== COMANDOS ÚTEIS ==="
echo "   pyinstaller --help                    # Ajuda completa"
echo "   pyinstaller --onedir script.py        # Criar pasta com arquivos"
echo "   pyinstaller --debug script.py         # Modo debug"
echo "   pyinstaller --strip script.py         # Remover símbolos"
echo "   pyinstaller --upx-dir caminho script.py # Comprimir com UPX"

echo.
echo "=== ARQUIVOS IMPORTANTES ==="
echo "   meu_app.spec         # Arquivo de configuração gerado"
echo "   build/               # Pasta temporária de build"
echo "   dist/                # Pasta com executável final"
echo "   warn-meu_app.txt     # Avisos de importação"

echo.
echo "=== DICAS PARA PROBLEMAS COMUNS ==="
echo "1. Módulos não encontrados: Use --hidden-import"
echo "2. Arquivos faltando: Use --add-data"
echo "3. Antivírus detectando: Use --upx-dir ou assine o executável"
echo "4. Tamanho grande: Use --strip e UPX"
echo "5. Importações dinâmicas: Crie hooks personalizados"

echo.
echo "=== BUILD CONCLUÍDO ==="
pause