# 🐍 GUIA COMPLETO: Como Gerar Build de Projetos Python

## 📋 RESUMO DAS 3 FORMAS PRINCIPAIS

### 1️⃣ **Setuptools** (Tradicional)
- ✅ Maior compatibilidade
- ✅ Bem documentado
- ❌ Mais verboso
- 📦 Gera: `.whl` e `.tar.gz`

### 2️⃣ **Poetry** (Moderno e Recomendado)
- ✅ Muito fácil de usar
- ✅ Gerenciamento de dependências excelente
- ✅ Ambientes virtuais automáticos
- 📦 Gera: `.whl` e `.tar.gz`

### 3️⃣ **PyInstaller** (Executável Único)
- ✅ Não requer Python instalado
- ✅ Um único arquivo .exe
- ❌ Arquivos maiores
- 📦 Gera: `.exe` standalone

---

## 🚀 COMANDOS RÁPIDOS POR MÉTODO

### Setuptools
```bash
# Instalar dependências
pip install --upgrade pip setuptools wheel build

# Gerar build
python -m build

# Instalar localmente
pip install dist/meu_projeto-1.0.0-py3-none-any.whl
```

### Poetry
```bash
# Instalar Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Criar novo projeto
poetry new meu-projeto

# Instalar dependências
poetry install

# Build
poetry build

# Publicar
poetry publish
```

### PyInstaller
```bash
# Instalar
pip install pyinstaller

# Build simples
pyinstaller meu_script.py --onefile

# Build avançado
pyinstaller meu_script.py --onefile --windowed --icon=icone.ico
```

---

## 📁 ESTRUTURA DE PROJETO RECOMENDADA

```
meu_projeto/
├── src/
│   └── meu_pacote/
│       ├── __init__.py
│       ├── main.py
│       └── utils.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── docs/
├── .gitignore
├── README.md
├── LICENSE
├── requirements.txt      # Para setuptools
├── setup.py            # Para setuptools
├── pyproject.toml       # Para poetry ou setuptools moderno
└── MANIFEST.in         # Para setuptools
```

---

## ⚙️ CONFIGURAÇÕES AVANÇADAS

### Setuptools (setup.py)
```python
from setuptools import setup, find_packages

setup(
    name="meu-projeto",
    version="1.0.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "requests>=2.25.0",
        "click>=7.0",
    ],
    extras_require={
        "dev": ["pytest>=6.0", "black>=21.0"],
    },
    entry_points={
        "console_scripts": [
            "meu-comando=meu_pacote.main:main",
        ],
    },
    python_requires=">=3.8",
)
```

### Poetry (pyproject.toml)
```toml
[tool.poetry]
name = "meu-projeto"
version = "1.0.0"
description = "Descrição do projeto"
authors = ["Seu Nome <email@example.com>"]

[tool.poetry.dependencies]
python = "^3.8"
requests = "^2.25.0"

[tool.poetry.group.dev.dependencies]
pytest = "^6.0"

[tool.poetry.scripts]
meu-comando = "meu_pacote.main:main"

[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

### PyInstaller (.spec file)
```python
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['meu_script.py'],
    pathex=[],
    binaries=[],
    datas=[('data/*.json', 'data')],
    hiddenimports=['modulo_oculto'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='MeuApp',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icone.ico',
)
```

---

## 🔧 DICAS E TRUQUES

### ✅ BOAS PRÁTICAS
1. **Sempre use ambientes virtuais**
2. **Versione seu projeto (semver)**
3. **Teste antes de buildar**
4. **Documente seu projeto**
5. **Use .gitignore adequado**

### 🚨 PROBLEMAS COMUNS E SOLUÇÕES

#### PyInstaller - Módulos não encontrados
```bash
pyinstaller script.py --hidden-import=modulo_faltante
```

#### PyInstaller - Arquivos faltando
```bash
pyinstaller script.py --add-data="arquivo.txt;."
```

#### Poetry - Conflitos de dependências
```bash
poetry lock --no-update
poetry install
```

#### Setuptools - Arquivos não incluídos
```ini
# MANIFEST.in
include README.md
include LICENSE
recursive-include pacote/data *.txt
```

---

## 📦 PUBLICAÇÃO NO PYPI

### Test PyPI (Recomendado primeiro)
```bash
# Setuptools
pip install twine
python -m build
twine upload --repository testpypi dist/*

# Poetry
poetry config repositories.test-pypi https://test.pypi.org/legacy/
poetry publish --repository test-pypi
```

### PyPI Produção
```bash
# Setuptools
twine upload dist/*

# Poetry
poetry publish
```

---

## 🎯 QUAL ESCOLHER?

| Caso de Uso | Método Recomendado | Porquê? |
|-------------|-------------------|---------|
| **Biblioteca Python** | Poetry | Gerenciamento fácil, moderno |
| **Projeto legado** | Setuptools | Compatibilidade máxima |
| **App Desktop** | PyInstaller | Executável único |
| **CLI Tool** | Poetry + Setuptools | Distribuição fácil |
| **Embarcado** | PyInstaller | Sem dependências |

---

## 📚 COMANDOS ÚTEIS EXTRAS

### Verificar pacote
```bash
# Ver metadados
pip show meu-pacote

# Verificar wheels
wheel unpack meu_pacote-1.0.0-py3-none-any.whl

# Testar instalação
pip install --no-index --find-links dist meu-pacote
```

### Debug de builds
```bash
# PyInstaller modo debug
pyinstaller script.py --debug=all

# Poetry modo verbose
poetry build -vvv

# Setuptools modo debug
python setup.py --verbose build
```

---

## 🎉 PARABÉNS!

Você agora sabe como criar builds profissionais de projetos Python! 🚀

**Próximos passos:**
1. Escolha o método adequado para seu projeto
2. Pratique com os exemplos fornecidos
3. Teste sempre antes de publicar
4. Considere CI/CD para automatizar builds

**Lembre-se:** A qualidade do build reflete na qualidade do projeto!