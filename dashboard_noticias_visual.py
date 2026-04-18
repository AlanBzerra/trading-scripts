import time
import requests
import tkinter as tk
from tkinter import ttk, font
import datetime

# ==============================================================================
# CONFIGURAÇÃO
# ==============================================================================
URL_CALENDARIO = "https://sslecal2.forexprostools.com/?columns=exc_flags,exc_currency,exc_importance,exc_actual,exc_forecast,exc_previous&features=datepicker,timezone&countries=5&calType=day&timeZone=12&lang=12"

# Cores Dark Mode
COR_FUNDO = "#1e1e1e"
COR_TEXTO = "#e0e0e0"
COR_ALTA = "#ff4b4b"   # Vermelho para Alta Importância
COR_MED = "#ffa500"    # Laranja para Média
COR_BAIXA = "#00d4ff"  # Azul para Baixa

def buscar_noticias():
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(URL_CALENDARIO, headers=headers)
        
        # O Investing retorna HTML, vamos fazer um parse simples manual para não precisar de bibliotecas pesadas
        texto = resp.text
        linhas_tabela = texto.split('<tr')
        
        eventos = []
        
        for linha in linhas_tabela:
            if "USD" in linha: # Filtra só Dólar
                # Limpeza bruta do HTML para achar Hora e Evento
                if "High" in linha or "Bull3" in linha: impacto = "ALTA 🔴"
                elif "Moderate" in linha or "Bull2" in linha: impacto = "MÉDIA 🟠"
                else: impacto = "BAIXA 🔵"
                
                # Extração simples de texto
                partes = linha.split('</td>')
                hora = ""
                evento = ""
                
                for p in partes:
                    if "time" in p: 
                        hora = p.split('>')[1].replace('</td', '')
                    if "event" in p:
                        evento = p.split('>')[1].replace('</a', '').strip()
                        if "<a" in evento: evento = evento.split('<a')[0] # Limpa links
                
                if hora and evento:
                    eventos.append((hora, impacto, evento))
        
        return eventos
    except:
        return [("Erro", "---", "Falha ao conectar no Calendário")]

def atualizar_tela():
    # Limpa a lista atual
    for item in tree.get_children():
        tree.delete(item)
    
    status_label.config(text="🔄 Atualizando...", fg="yellow")
    root.update()
    
    noticias = buscar_noticias()
    
    if not noticias:
        tree.insert("", "end", values=("---", "---", "Nenhuma notícia relevante de USD hoje."))
    else:
        for hora, impacto, evento in noticias:
            tag_cor = "normal"
            if "ALTA" in impacto: tag_cor = "alta"
            elif "MÉDIA" in impacto: tag_cor = "media"
            
            tree.insert("", "end", values=(hora, impacto, evento), tags=(tag_cor,))
            
    status_label.config(text=f"✅ Atualizado: {datetime.datetime.now().strftime('%H:%M:%S')}", fg="#00ff00")
    
    # Re-agenda atualização para daqui 5 minutos (300000 ms)
    root.after(300000, atualizar_tela)

# ==============================================================================
# INTERFACE GRÁFICA (TKINTER)
# ==============================================================================
root = tk.Tk()
root.title("📅 CALENDÁRIO ECONÔMICO (USD)")
root.geometry("600x400")
root.configure(bg=COR_FUNDO)
root.attributes("-topmost", True) # Fica sempre por cima

# Estilos
style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", 
                background=COR_FUNDO, 
                foreground=COR_TEXTO, 
                fieldbackground=COR_FUNDO,
                rowheight=25,
                font=("Arial", 10))
style.configure("Treeview.Heading", background="#333", foreground="white", font=("Arial", 10, "bold"))
style.map("Treeview", background=[('selected', '#444')])

# Título
lbl_titulo = tk.Label(root, text="🇺🇸 AGENDA MACRO HOJE", font=("Arial", 14, "bold"), bg=COR_FUNDO, fg="white", pady=10)
lbl_titulo.pack()

# Tabela
colunas = ("Hora", "Impacto", "Evento")
tree = ttk.Treeview(root, columns=colunas, show="headings", height=10)

tree.heading("Hora", text="Hora")
tree.heading("Impacto", text="Impacto")
tree.heading("Evento", text="Evento")

tree.column("Hora", width=80, anchor="center")
tree.column("Impacto", width=100, anchor="center")
tree.column("Evento", width=400, anchor="w")

# Cores das linhas
tree.tag_configure("alta", foreground=COR_ALTA)
tree.tag_configure("media", foreground=COR_MED)
tree.tag_configure("normal", foreground=COR_BAIXA)

tree.pack(fill="both", expand=True, padx=10, pady=5)

# Status
status_label = tk.Label(root, text="Iniciando...", font=("Arial", 8), bg=COR_FUNDO, fg="#888")
status_label.pack(side="bottom", pady=5)

# Botão Atualizar
btn_att = tk.Button(root, text="Forçar Atualização", command=atualizar_tela, bg="#333", fg="white", relief="flat")
btn_att.pack(side="bottom", pady=5)

# Início
atualizar_tela()
root.mainloop()

    # comando para executar o arquivo dashboard_noticias_visual.py = python dashboard_noticias_visual.py