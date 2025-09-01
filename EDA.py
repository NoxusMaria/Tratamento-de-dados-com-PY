# TRABAJHO PY/EDA_formatado.py
import pandas as pd
import json
import os
import numpy as np
from datetime import datetime
from textwrap import dedent

class AnaliseExploratoria:
    def __init__(self):
        self.dados = None
        self.relatorio = {
            'metadata': {
                'data_analise': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'versao': '1.3 -'
            }
        }

    def converter_preco(self, valor):
        """Converte 'R$ 3.500,00' para 3500.00"""
        if isinstance(valor, str):
            return float(valor.replace('R$ ', '').replace('.', '').replace(',', '.'))
        return float(valor)

    def formatar_moeda(self, valor):
        """Formata 3500.0 para 'R$ 3.500,00'"""
        return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

    def carregar_dados(self):
        """Carrega o arquivo JSON mais recente"""
        arquivos = [f for f in os.listdir() if f.startswith('dados_enriquecidos_') and f.endswith('.json')]
        if not arquivos:
            print("❌ Nenhum arquivo 'dados_enriquecidos_*.json' encontrado")
            return False
        
        try:
            with open(max(arquivos), 'r', encoding='utf-8') as f:
                dados = pd.DataFrame(json.load(f))
            
            dados['Preço_num'] = dados['Preço'].apply(self.converter_preco)
            self.dados = dados
            print("✅ Dados carregados com sucesso")
            return True
        except Exception as e:
            print(f"❌ Erro: {str(e)}")
            return False

    def gerar_relatorio(self):
        """Gera relatório completo formatado"""
        if self.dados is None:
            return

        # Cálculos
        stats = {
            'total_produtos': len(self.dados),
            'preco_medio': self.dados['Preço_num'].mean(),
            'preco_min': self.dados['Preço_num'].min(),
            'preco_max': self.dados['Preço_num'].max(),
            'estoque_total': self.dados['Estoque'].sum(),
            'categorias': self.dados['Categoria'].value_counts().to_dict(),
            'correlacao': self.dados[['Preço_num', 'Estoque']].corr().iloc[0,1]
        }

        # Formatação
        self.relatorio['resultados'] = {
            'resumo': {
                'Total de Produtos': stats['total_produtos'],
                'Preço Médio': self.formatar_moeda(stats['preco_medio']),
                'Faixa de Preços': f"{self.formatar_moeda(stats['preco_min'])} - {self.formatar_moeda(stats['preco_max'])}",
                'Estoque Total': f"{stats['estoque_total']} unidades"
            },
            'distribuicao_categorias': stats['categorias'],
            'relacao_preco_estoque': {
                'correlacao': round(stats['correlacao'], 2),
                'interpretacao': "Forte correlação negativa" if stats['correlacao'] < -0.5 else 
                                "Forte correlação positiva" if stats['correlacao'] > 0.5 else 
                                "Pouca correlação"
            },
            'top_produtos': json.loads(
                self.dados.nlargest(3, 'Preço_num')[['Produto', 'Preço', 'Estoque']]
                .to_json(orient='records')
            )
        }

        # Salvar relatório
        nome_arquivo = f"relatorio_apresentacao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(nome_arquivo, 'w', encoding='utf-8') as f:
            json.dump(self.relatorio, f, indent=2, ensure_ascii=False)
        
        self.gerar_relatorio_textual()
        print(f"\n✅ Relatório salvo em: {nome_arquivo}")

    def gerar_relatorio_textual(self):
        """Gera versão formatada para console"""
        resumo = self.relatorio['resultados']['resumo']
        correlacao = self.relatorio['resultados']['relacao_preco_estoque']
        categorias = self.relatorio['resultados']['distribuicao_categorias']
        top_produtos = self.relatorio['resultados']['top_produtos']

        report = f"""
        {'='*50}
        📊 RELATÓRIO PARA APRESENTAÇÃO
        {'='*50}
        
        📌 RESUMO GERAL:
        • Produtos analisados: {resumo['Total de Produtos']}
        • Preço médio: {resumo['Preço Médio']}
        • Faixa de preços: {resumo['Faixa de Preços']}
        • Estoque total: {resumo['Estoque Total']}
        
        🏷️ DISTRIBUIÇÃO POR CATEGORIA:
        {chr(10).join(f'• {k}: {v} produtos' for k, v in categorias.items())}
        
        🔗 RELAÇÃO PREÇO-ESTOQUE:
        • Correlação: {correlacao['correlacao']} ({correlacao['interpretacao']})
        
        🏆 TOP 3 PRODUTOS (MAIOR PREÇO):
        {chr(10).join(f"• {p['Produto']} - {p['Preço']} (Estoque: {p['Estoque']})" for p in top_produtos)}
        
        {'='*50}
        ℹ️ Metadata: {self.relatorio['metadata']['data_analise']}
        {'='*50}
        """
        print(dedent(report))

def main():
    print("\n=== ANÁLISE EXPLORATÓRIA ===")
    analise = AnaliseExploratoria()
    
    if analise.carregar_dados():
        analise.gerar_relatorio()

if __name__ == "__main__":
    main()