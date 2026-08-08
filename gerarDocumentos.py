import os
import re
import random
from datetime import datetime, timedelta
from docx import Document
from docx2pdf import convert

# Função para preencher os campos do template
def preencher_template(caminho_template, substituicoes, caminho_saida):
    doc = Document(caminho_template)

    # Função auxiliar para substituir em parágrafos
    def substituir_em_paragrafos(paragrafos):
        for p in paragrafos:
            for chave, valor in substituicoes.items():
                if f"{{{{ {chave} }}}}" in p.text:
                    p.text = p.text.replace(f"{{{{ {chave} }}}}", valor)

    # Substituir em parágrafos fora das tabelas
    substituir_em_paragrafos(doc.paragraphs)

    # Substituir em parágrafos dentro das tabelas
    for tabela in doc.tables:
        for linha in tabela.rows:
            for celula in linha.cells:
                substituir_em_paragrafos(celula.paragraphs)

    doc.save(caminho_saida)

# Função para ler o arquivo predoc.txt
def ler_predoc(caminho):
    with open(caminho, encoding="utf-8") as f:
        conteudo = f.read()

    dados = {
        "data": re.search(r"Data:\s*(.*)", conteudo).group(1).strip(),
        "valor": float(re.search(r"Valor:\s*(.*)", conteudo).group(1).strip()),
        "descricao": re.search(r"Descrição:\s*(.*?)(?=\n\S|$)", conteudo, re.DOTALL).group(1).strip(),
        "nome": re.search(r"Nome Escola:\s*(.*)", conteudo).group(1).strip(),
        "endereco": re.search(r"Endereço:\s*(.*)", conteudo).group(1).strip(),
        "numero": re.search(r"Numero Nota:\s*(.*)", conteudo).group(1).strip()
    }

    return dados

# Função para converter data string para datetime (formato: dd/mm/yyyy)
def parse_data(data_str):
    return datetime.strptime(data_str, "%d/%m/%Y")

# Função principal
def gerar_documentos():
    dados = ler_predoc("predoc.txt")
    data_original = parse_data(dados["data"])

    # Estrutura de diretórios
    pasta_base = os.path.join("Servicos", dados["nome"], f"Nota {dados['numero']}")
    os.makedirs(pasta_base, exist_ok=True)

    nomeEsc = dados['nome']
    nota = dados['numero']

    templates = {
        "JCX": ("Templates/JCX.docx", dados["valor"]),
        "JULEVI": ("Templates/JULEVI.docx", dados["valor"] * 1.2),
        "MAD": ("Templates/MAD.docx", dados["valor"] * 1.25)
    }

    for nome, (template_path, valor_ajustado) in templates.items():
        dias_subtrair = random.randint(6, 10)
        data_ajustada = (data_original - timedelta(days=dias_subtrair)).strftime("%d/%m/%Y")

        substituicoes = {
            "nome": dados["nome"],
            "endereco": dados["endereco"],
            "valor": f"R$ {valor_ajustado:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."),
            "data": data_ajustada,
            "descricao": dados["descricao"]
        }

        caminho_saida = os.path.join(pasta_base, f"{nome}_{nomeEsc}_{nota}.docx")
        preencher_template(template_path, substituicoes, caminho_saida)

        # Converter para PDF após gerar o .docx
        caminho_pdf = os.path.join(pasta_base, f"{nome}_{nomeEsc}_{nota}.pdf")
        convert(caminho_saida, caminho_pdf)

    print("Documentos gerados e convertidos para PDF com sucesso.")

# Executar
if __name__ == "__main__":
    gerar_documentos()
