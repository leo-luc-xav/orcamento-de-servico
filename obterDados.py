import tkinter as tk
from tkinter import filedialog, messagebox
import xml.etree.ElementTree as ET
from datetime import datetime
import re

def extrair_dados(xml_path):
    # O novo namespace do padrão nacional
    ns = {'ns': 'http://www.sped.fazenda.gov.br/nfse'}
    
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # Função auxiliar para buscar tags com segurança
    def find_text(path):
        el = root.find(path, ns)
        return el.text if el is not None else ""

    # 1. Numero da Nota (nNFSe)
    numero = find_text('.//ns:nNFSe')

    # 2. Data de Emissão (dhEmi) - Vem no formato 2026-04-30T...
    data_raw = find_text('.//ns:dhEmi')
    if data_raw:
        data_formatada = datetime.strptime(data_raw[:10], "%Y-%m-%d").strftime("%d/%m/%Y")
    else:
        data_formatada = ""

    # 3. Valor do Serviço (vServ)
    valor_servicos = find_text('.//ns:vServ')

    # 4. Discriminação / Descrição (xDescServ)
    discriminacao_raw = find_text('.//ns:xDescServ')

    # --- Lógica para extrair Escola e Endereço dos colchetes ---
    # No seu XML, os dados estão assim: [Escola. Endereço]
    colchetes = re.findall(r'\[(.*?)\]', discriminacao_raw, re.DOTALL)
    
    # Se houver algo entre colchetes
    if colchetes:
        conteudo_internos = colchetes[0].strip()
        # Divide no primeiro ponto encontrado
        partes = conteudo_internos.split('.', 1)
        escola = partes[0].strip()
        endereco = partes[1].strip() if len(partes) > 1 else ""
        # A descrição geral pode ser o que vem antes dos colchetes
        descricao = discriminacao_raw.split('[')[0].strip()
    else:
        escola = ""
        endereco = ""
        descricao = discriminacao_raw

    return data_formatada, valor_servicos, descricao, escola, endereco, numero

def selecionar_arquivo():
    caminho_arquivo = filedialog.askopenfilename(
        title="Selecione um arquivo XML",
        filetypes=[("XML files", "*.xml")]
    )
    if not caminho_arquivo:
        return

    try:
        data, valor, descricao, escola, endereco, numero = extrair_dados(caminho_arquivo)
        
        with open("predoc.txt", "w", encoding="utf-8") as f:
            f.write(f"Data: {data}\n")
            f.write(f"Valor: {valor}\n")
            f.write(f"Descrição: {descricao}\n")
            f.write(f"Nome Escola: {escola}\n")
            f.write(f"Endereço: {endereco}\n")
            f.write(f"Numero Nota: {numero}\n")
            
        messagebox.showinfo("Sucesso", "Arquivo predoc.txt criado com sucesso.")
    except Exception as e:
        messagebox.showerror("Erro", f"Ocorreu um erro ao processar: {str(e)}")

# Interface Gráfica
root = tk.Tk()
root.withdraw()
selecionar_arquivo()