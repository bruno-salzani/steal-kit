# Exemplo de arquivo de versão para PyInstaller
# Salvar como version.txt e usar com --version-file

VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1, 0, 0, 0),
    prodvers=(1, 0, 0, 0),
    mask=0x3f,
    flags=0x0,
    OS=0x4,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        '040904B0',
        [StringStruct('CompanyName', 'Minha Empresa'),
        StringStruct('FileDescription', 'Meu App Python Executável'),
        StringStruct('FileVersion', '1.0.0.0'),
        StringStruct('InternalName', 'MeuAppPython'),
        StringStruct('LegalCopyright', 'Copyright © 2024 Minha Empresa'),
        StringStruct('OriginalFilename', 'MeuAppPython.exe'),
        StringStruct('ProductName', 'Meu App Python'),
        StringStruct('ProductVersion', '1.0.0.0')])
      ]), 
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)