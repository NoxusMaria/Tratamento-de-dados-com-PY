# TRABAJHO PY/Enriquecimento de dados.py
import json
import os
from datetime import datetime

def encontrar_arquivo_transformado():
    """Encontra o arquivo transformado mais recente"""
    arquivos = [f for f in os.listdir() if f.startswith('dados_apresentacao_') and f.endswith('.json')]
    return max(arquivos) if arquivos else None

def enriquecer_dados():
    # 1. Configurações iniciais
    print("\n=== ENRIQUECIMENTO DE DADOS ===")
    
    # 2. Encontra o arquivo transformado
    arquivo_entrada = encontrar_arquivo_transformado()
    if not arquivo_entrada:
        print("❌ Nenhum arquivo 'dados_apresentacao_*.json' encontrado")
        print("Execute primeiro os scripts de limpeza e transformação")
        return
    
    # 3. Gera nome de saída
    data_atual = datetime.now().strftime("%Y%m%d_%H%M%S")
    arquivo_saida = f"dados_enriquecidos_{data_atual}.json"
    
    # 4. Dados fictícios controlados para seminário
    FORNECEDORES = {
        "notebook": {
            "Nome": "TECHNOW Ltda",
            "CNPJ": "11.222.333/0001-44",
            "Localizacao": {"cidade": "São Paulo", "uf": "SP"},
            "Contato": "contato@technow.com.br"
        },
        "smartphone": {
            "Nome": "Mobile Devices S.A.",
            "CNPJ": "55.666.777/0001-88",
            "Localizacao": {"cidade": "Campinas", "uf": "SP"},
            "Contato": "vendas@mobiledevices.com.br"
        },
        "tablet": {
            "Nome": "Digital Tab Ltda",
            "CNPJ": "99.000.111/0001-22",
            "Localizacao": {"cidade": "Curitiba", "uf": "PR"},
            "Contato": "suporte@digitaltab.com.br"
        }
    }

    # 5. Carrega e processa os dados
    with open(arquivo_entrada, 'r', encoding='utf-8') as f:
        produtos = json.load(f)
    
    for produto in produtos:
        # Padroniza o nome para chave de busca
        nome_chave = produto['Produto'].lower()
        
        # Adiciona dados do fornecedor fictício
        produto['Fornecedor'] = FORNECEDORES.get(nome_chave, {
            "Nome": "Fornecedor Genérico",
            "CNPJ": "00.000.000/0001-91",
            "Localizacao": {"cidade": "São Paulo", "uf": "SP"},
            "Contato": "contato@fornecedor.com.br"
        })
        
        # Adiciona indicadores de desempenho
        produto['Desempenho'] = {
            'Avaliacao_media': 4.3 if nome_chave == "notebook" else 4.0,
            'Tempo_entrega': "48h" if produto['Classificação'] == "Premium" else "72h"
        }
        
        # Adiciona garantia
        produto['Garantia'] = {
            'Padrao': "12 meses",
            'Estendida': "24 meses (para Premium)" if produto['Classificação'] == "Premium" else "Não disponível"
        }
    
    # 6. Salva os dados enriquecidos
    with open(arquivo_saida, 'w', encoding='utf-8') as f:
        json.dump(produtos, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Arquivo gerado: '{arquivo_saida}'")
    print("""
Dados enriquecidos com:
- Fornecedores fictícios (controlados para seminário)
- Indicadores de desempenho
- Informações de garantia
""")

if __name__ == "__main__":
    enriquecer_dados()