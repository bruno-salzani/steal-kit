# Build com Setuptools - Passo a Passo

echo "=== BUILD COM SETUPTOOLS ==="
echo.

# 1. Criar ambiente virtual (recomendado)
echo "1. Criando ambiente virtual..."
python -m venv venv
# No Windows:
call venv\Scripts\activate.bat
# No Linux/Mac:
# source venv/bin/activate

echo.
echo "2. Instalando dependências de build..."
pip install --upgrade pip setuptools wheel build

echo.
echo "3. Gerando distribuição (wheel)..."
python -m build

echo.
echo "4. Arquivos gerados:"
dir /s dist

echo.
echo "5. Para instalar localmente:"
echo "   pip install dist\meu_projeto_python-1.0.0-py3-none-any.whl"

echo.
echo "6. Para publicar no PyPI (teste):"
echo "   pip install twine"
echo "   twine upload --repository testpypi dist/*"

echo.
echo "=== BUILD CONCLUÍDO ==="
pause