# TRABAJHO PY/Transformação de dados.py
import json
import os
from datetime import datetime

def encontrar_arquivo_limpo():
    """Encontra o arquivo de dados limpos mais recente"""
    arquivos = [f for f in os.listdir() if f.startswith('dados_limpos_') and f.endswith('.json')]
    if not arquivos:
        return None
    # Retorna o arquivo mais recente (ordenado por data no nome)
    return max(arquivos)

def transformar_dados():
   
    # 1. Encontra automaticamente o arquivo limpo
    arquivo_entrada = encontrar_arquivo_limpo()
    if not arquivo_entrada:
        print("❌ Nenhum arquivo 'dados_limpos_*.json' encontrado")
        print("Execute primeiro o script de limpeza de dados")
        return
    
    # 2. Gera nome de saída com timestamp
    data_atual = datetime.now().strftime("%Y%m%d_%H%M%S")
    arquivo_saida = f"dados_apresentacao_{data_atual}.json"
    
    # 3. Processamento dos dados
    with open(arquivo_entrada, 'r', encoding='utf-8') as f:
        dados = json.load(f)
    
    produtos_transformados = []
    
    for produto in dados['produtos']:
        produto_transformado = {
            'Produto': produto['nome'].capitalize(),
            'Categoria': definir_categoria(produto['nome']),
            'Preço': f"R$ {produto['preco']:.2f}",
            'Estoque': produto['estoque'],
            'Status': 'Disponível' if produto['estoque'] > 0 else 'Esgotado',
            'Classificação': classificar_preco(produto['preco'])
        }
        produtos_transformados.append(produto_transformado)
    
    # 4. Salva os dados transformados
    with open(arquivo_saida, 'w', encoding='utf-8') as f:
        json.dump(produtos_transformados, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Arquivo gerado com sucesso: '{arquivo_saida}'")

def definir_categoria(nome_produto):
    """Define a categoria do produto"""
    nome = nome_produto.lower()
    if 'notebook' in nome:
        return "Informática"
    elif 'smartphone' in nome:
        return "Telefonia"
    elif 'tablet' in nome:
        return "Tablets"
    return "Outros"

def classificar_preco(preco):
    """Classifica o preço do produto"""
    if preco <= 1000:
        return "Econômico"
    elif preco <= 3000:
        return "Intermediário"
    return "Premium"

if __name__ == "__main__":
    print("\n=== TRANSFORMAÇÃO DE DADOS PARA APRESENTAÇÃO ===")
    transformar_dados()