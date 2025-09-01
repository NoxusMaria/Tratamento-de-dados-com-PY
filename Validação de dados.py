# TRABAJHO PY/Validação de dados.py
import json
import os
from datetime import datetime

class ValidadorDados:
    def __init__(self):
        self.erros_gerais = []
        self.erros_produtos = []

    def encontrar_arquivo_recente(self, prefixo="dados_enriquecidos"):
        """Encontra o arquivo JSON mais recente na pasta"""
        try:
            arquivos = [f for f in os.listdir() if f.startswith(prefixo) and f.endswith('.json')]
            if not arquivos:
                return None
            return max(arquivos)
        except Exception as e:
            self.erros_gerais.append(f"Erro ao buscar arquivos: {str(e)}")
            return None

    def carregar_dados(self):
        """Carrega o arquivo JSON com tratamento de erros"""
        arquivo = self.encontrar_arquivo_recente()
        
        if not arquivo:
            self.erros_gerais.append("Nenhum arquivo 'dados_enriquecidos_*.json' encontrado")
            print("\nSoluções possíveis:")
            print("1. Execute primeiro o script de enriquecimento")
            print("2. Verifique se os arquivos estão na pasta correta")
            print("3. Digite o caminho manualmente abaixo\n")
            
            arquivo = input("Digite o caminho completo do arquivo ou pressione Enter para cancelar: ")
            if not arquivo:
                return None

        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                dados = json.load(f)
            
            if not isinstance(dados, list):
                self.erros_gerais.append("O arquivo deve conter uma lista de produtos")
                return None
                
            print(f"✅ Arquivo carregado com sucesso: {arquivo}")
            return dados
        except Exception as e:
            self.erros_gerais.append(f"Falha ao carregar '{arquivo}': {str(e)}")
            return None

    def validar_produto(self, produto):
        """Executa todas as validações em um produto"""
        erros = []
        
        # Validação de campos obrigatórios
        campos_obrigatorios = ['Produto', 'Preço', 'Estoque', 'Classificação']
        for campo in campos_obrigatorios:
            if campo not in produto:
                erros.append(f"Campo obrigatório faltante: '{campo}'")
        
        # Validação de tipos de dados
        if 'Preço' in produto:
            if not isinstance(produto['Preço'], (int, float, str)):
                erros.append("Preço deve ser numérico ou string formatada")
            elif isinstance(produto['Preço'], str) and not produto['Preço'].startswith('R$ '):
                erros.append("Formato de preço inválido (use 'R$ XX.XX')")
        
        if 'Estoque' in produto:
            if not isinstance(produto['Estoque'], int):
                erros.append("Estoque deve ser um número inteiro")
            elif produto['Estoque'] < 0:
                erros.append("Estoque não pode ser negativo")
        
        # Validação de valores específicos
        if 'Classificação' in produto and produto['Classificação'] not in ['Econômico', 'Intermediário', 'Premium']:
            erros.append("Classificação inválida (valores permitidos: Econômico, Intermediário, Premium)")
        
        # Validação de fornecedor (se existir)
        if 'Fornecedor' in produto:
            if 'CNPJ' not in produto['Fornecedor']:
                erros.append("Fornecedor sem CNPJ")
            else:
                cnpj = produto['Fornecedor']['CNPJ']
                if not isinstance(cnpj, str) or len(cnpj) != 18 or not all(c.isdigit() or c in './-' for c in cnpj):
                    erros.append(f"Formato de CNPJ inválido: {cnpj}")
        
        return erros

    def gerar_relatorio(self, produtos, nome_arquivo):
        """Gera um relatório detalhado em Markdown"""
        try:
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                f.write("# Relatório de Validação de Dados\n\n")
                f.write(f"**Data**: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write(f"**Total de produtos**: {len(produtos)}\n")
                f.write(f"**Produtos com erro**: {len(self.erros_produtos)}\n\n")
                
                if self.erros_produtos:
                    f.write("## Erros por Produto\n")
                    for idx, (produto, erros) in enumerate(self.erros_produtos, 1):
                        f.write(f"### Produto {idx}\n")
                        f.write(f"**Nome**: {produto.get('Produto', 'Não especificado')}\n")
                        f.write(f"**ID**: {produto.get('id', 'N/A')}\n\n")
                        f.write("**Problemas encontrados**:\n")
                        for erro in erros:
                            f.write(f"- {erro}\n")
                        f.write("\n")
                else:
                    f.write("✅ Todos os produtos passaram na validação\n")
            
            print(f"✅ Relatório gerado: {nome_arquivo}")
        except Exception as e:
            self.erros_gerais.append(f"Falha ao gerar relatório: {str(e)}")

def main():
    print("\n=== VALIDAÇÃO DE DADOS ===\n")
    validador = ValidadorDados()
    
    # 1. Carregar dados
    produtos = validador.carregar_dados()
    if produtos is None:
        print("\n".join(validador.erros_gerais))
        return
    
    # 2. Validar cada produto
    for produto in produtos:
        erros = validador.validar_produto(produto)
        if erros:
            validador.erros_produtos.append((produto, erros))
    
    # 3. Gerar relatório
    nome_relatorio = f"relatorio_validacao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    validador.gerar_relatorio(produtos, nome_relatorio)
    
    # 4. Resumo final
    if validador.erros_produtos:
        print(f"\n⚠️ Foram encontrados erros em {len(validador.erros_produtos)} produtos")
        print(f"Consulte o relatório completo: {nome_relatorio}")
    else:
        print("\n✅ Todos os produtos passaram na validação")

if __name__ == "__main__":
    main()