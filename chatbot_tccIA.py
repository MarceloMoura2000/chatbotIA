import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import openai
import os

# Para proteger a chave da API, você pode configurar como variável de ambiente no seu sistema.
# Exemplo no Windows (PowerShell): setx OPENAI_API_KEY "sua_chave_aqui"
# Exemplo no Linux/macOS (bash): export OPENAI_API_KEY="sua_chave_aqui"
# Aqui o código tenta ler da variável de ambiente:
openai.api_key = os.getenv("OPENAI_API_KEY")

if not openai.api_key:
    messagebox.showerror("Erro", "Chave da API OpenAI não encontrada! Defina a variável de ambiente OPENAI_API_KEY.")
    exit(1)

class ChatbotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Assistente Virtual - Projeto TCC com IA")
        self.root.geometry("520x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#2c3e50")

        # Área de exibição do chat
        self.chat_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, font=("Helvetica", 12), bg="#34495e", fg="#ecf0f1", state=tk.DISABLED)
        self.chat_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Campo de entrada
        self.entry = tk.Entry(self.root, font=("Helvetica", 14))
        self.entry.pack(padx=10, pady=(0, 10), fill=tk.X)
        self.entry.bind("<Return>", self.enviar_mensagem)

        self.botao_enviar = tk.Button(self.root, text="Enviar", command=self.enviar_mensagem, bg="#2980b9", fg="white", font=("Helvetica", 12, "bold"))
        self.botao_enviar.pack(padx=10, pady=(0, 10))

        self.mostrar_mensagem("Chatbot", "Olá! Sou um assistente virtual com IA. Pergunte algo!")

    def mostrar_mensagem(self, remetente, mensagem):
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.insert(tk.END, f"{remetente}: {mensagem}\n")
        self.chat_area.config(state=tk.DISABLED)
        self.chat_area.see(tk.END)

    def enviar_mensagem(self, event=None):
        texto_usuario = self.entry.get().strip()
        if texto_usuario == "":
            return
        self.mostrar_mensagem("Você", texto_usuario)
        self.entry.delete(0, tk.END)
        self.botao_enviar.config(state=tk.DISABLED)
        self.mostrar_mensagem("Chatbot", "Carregando...")

        # Rodar a chamada da API em thread separada para não travar a interface
        threading.Thread(target=self.obter_resposta_gpt_thread, args=(texto_usuario,), daemon=True).start()

    def obter_resposta_gpt_thread(self, pergunta):
        resposta = self.obter_resposta_gpt(pergunta)
        # Remover mensagem "Carregando..."
        self.chat_area.config(state=tk.NORMAL)
        self.chat_area.delete("end-2l", "end-1l")  # remove a penúltima linha (Carregando...)
        self.chat_area.config(state=tk.DISABLED)
        self.mostrar_mensagem("Chatbot", resposta)
        self.botao_enviar.config(state=tk.NORMAL)

    def obter_resposta_gpt(self, pergunta):
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",  # você pode usar "gpt-4o" se sua conta permitir
                messages=[
                    {"role": "system", "content": "Você é um assistente virtual simpático e prestativo para um TCC de faculdade."},
                    {"role": "user", "content": pergunta}
                ],
                max_tokens=150,
                temperature=0.7
            )
            resposta = response['choices'][0]['message']['content'].strip()
            return resposta
        except Exception as e:
            return f"Erro ao obter resposta da IA: {e}"

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatbotApp(root)
    root.mainloop()
