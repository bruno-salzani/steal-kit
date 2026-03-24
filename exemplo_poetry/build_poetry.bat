# Build com Poetry - Passo a Passo

echo "=== BUILD COM POETRY ==="
echo.

# 1. Instalar Poetry (se ainda não tiver)
echo "1. Instalando Poetry..."
# No Windows (PowerShell):
# (Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
# No Linux/Mac:
# curl -sSL https://install.python-poetry.org | python3 -

echo.
echo "2. Configurar Poetry (opcional)..."
echo "   poetry config virtualenvs.in-project true"
echo "   poetry config virtualenvs.create true"

echo.
echo "3. Instalar dependências..."
poetry install

echo.
echo "4. Ativar ambiente virtual..."
poetry shell

echo.
echo "5. Testar o projeto..."
poetry run python -m meu_projeto_poetry.main

echo.
echo "6. Build do pacote..."
poetry build

echo.
echo "7. Arquivos gerados:"
dir dist

echo.
echo "8. Publicar no PyPI (teste):"
echo "   poetry config repositories.test-pypi https://test.pypi.org/legacy/"
echo "   poetry publish --repository test-pypi"

echo.
echo "9. Publicar no PyPI (produção):"
echo "   poetry publish"

echo.
echo "=== COMANDOS ÚTEIS DO POETRY ==="
echo "   poetry add requests          # Adicionar dependência"
echo "   poetry add --dev pytest      # Adicionar dependência de dev"
echo "   poetry remove requests       # Remover dependência"
echo "   poetry update                # Atualizar todas as dependências"
echo "   poetry show                  # Mostrar dependências instaladas"
echo "   poetry export -f requirements.txt --output requirements.txt"
echo "   poetry lock                  # Atualizar poetry.lock"

echo.
echo "=== BUILD CONCLUÍDO ==="
pause