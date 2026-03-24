import tkinter as tk
from tkinter import messagebox
import sys
import os

def criar_interface():
    """Cria uma interface gráfica simples."""
    root = tk.Tk()
    root.title("🐍 Meu App Python Executável")
    root.geometry("400x300")
    
    # Label principal
    label = tk.Label(
        root, 
        text="🎉 App Python com PyInstaller!\nBuild executável criado com sucesso!",
        font=("Arial", 14),
        pady=50
    )
    label.pack()
    
    # Botão para mostrar info
    def mostrar_info():
        info = f"""
Sistema: {sys.platform}
Python: {sys.version}
Executable: {sys.executable}
CWD: {os.getcwd()}
        """
        messagebox.showinfo("Informações do Sistema", info)
    
    botao = tk.Button(
        root,
        text="Mostrar Informações",
        command=mostrar_info,
        font=("Arial", 12),
        padx=20,
        pady=10
    )
    botao.pack()
    
    # Botão sair
    botao_sair = tk.Button(
        root,
        text="Sair",
        command=root.quit,
        font=("Arial", 10),
        padx=20,
        pady=5
    )
    botao_sair.pack()
    
    root.mainloop()

def main():
    """Função principal."""
    print("🚀 Iniciando aplicação...")
    
    # Se não houver display (ambiente headless), usar modo console
    if sys.platform != "win32" and not os.environ.get('DISPLAY'):
        print("⚠️  Ambiente sem display detectado!")
        print("Executando em modo console...")
        print("🎉 Build executável criado com sucesso!")
        print(f"Sistema: {sys.platform}")
        print(f"Python: {sys.version}")
        input("\nPressione ENTER para sair...")
    else:
        try:
            criar_interface()
        except Exception as e:
            print(f"Erro ao criar interface: {e}")
            print("Executando em modo console...")
            print("🎉 Build executável criado com sucesso!")
            input("\nPressione ENTER para sair...")

if __name__ == "__main__":
    main()