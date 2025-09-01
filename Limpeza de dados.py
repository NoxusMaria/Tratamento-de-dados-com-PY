
import json
from datetime import datetime
import unicodedata

class LimpezaDados:
    def __init__(self):
        self.dados_originais = None
        self.dados_limpos = None
    
    def carregar_dados(self, arquivo):
        """Carrega os dados do arquivo JSON"""
        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                self.dados_originais = json.load(f)
            print("✅ Dados carregados com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar arquivo: {str(e)}")
            return False
    
    def limpar_texto(self, texto):
        """Remove acentos, espaços extras e padroniza para minúsculas"""
        if not texto or not isinstance(texto, str):
            return None
        
        # Remove acentos
        texto = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('ASCII')
        
        # Padronização
        texto = texto.strip().lower()
        return texto if texto else None
    
    def tratar_preco(self, valor):
        """Valida e formata valores monetários"""
        try:
            valor = float(valor)
            return round(valor, 2) if valor > 0 else None
        except (ValueError, TypeError):
            return None
    
    def limpar_produtos(self):
        """Aplica todas as etapas de limpeza nos produtos"""
        if not self.dados_originais or 'produtos' not in self.dados_originais:
            print("❌ Dados de produtos não encontrados")
            return False
        
        CATEGORIAS_VALIDAS = {'eletronicos', 'informatica', 'moveis', 'outros'}
        produtos_limpos = []
        
        for produto in self.dados_originais['produtos']:
            # Limpeza básica
            produto_limpo = {
                'id': int(produto.get('id', 0)) or None,
                'nome': self.limpar_texto(produto.get('nome')),
                'preco': self.tratar_preco(produto.get('preco')),
                'estoque': int(produto.get('estoque', 0)) if produto.get('estoque', 0) > 0 else None,
                'data_processamento': datetime.now().isoformat()
            }
            
            # Validação de categoria
            categoria = self.limpar_texto(produto.get('categoria'))
            produto_limpo['categoria'] = categoria if categoria in CATEGORIAS_VALIDAS else 'outros'
            
            # Nome padrão para produtos sem nome
            if not produto_limpo['nome']:
                produto_limpo['nome'] = f"produto_sem_nome_{produto_limpo['id']}"
            
            produtos_limpos.append(produto_limpo)
        
        # Construir estrutura final
        self.dados_limpos = {
            'metadata': {
                'sistema': 'Limpeza de Dados v2.0',
                'data_processamento': datetime.now().isoformat(),
                'total_produtos': len(produtos_limpos),
                'produtos_validos': sum(1 for p in produtos_limpos if p['preco'] is not None)
            },
            'produtos': produtos_limpos,
            'status': self.dados_originais.get('api', {}).get('status', 'indisponível').lower()
        }
        
        return True
    
    def salvar_json(self, prefixo='dados_limpos'):
        """Salva os dados limpos em um novo arquivo JSON"""
        if not self.dados_limpos:
            print("❌ Nenhum dado limpo para salvar")
            return False
        
        nome_arquivo = f"{prefixo}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        try:
            with open(nome_arquivo, 'w', encoding='utf-8') as f:
                json.dump(self.dados_limpos, f, indent=2, ensure_ascii=False)
            print(f"✅ Dados limpos salvos em '{nome_arquivo}'")
            return True
        except Exception as e:
            print(f"❌ Erro ao salvar arquivo: {str(e)}")
            return False

# Execução principal
if __name__ == "__main__":
    print("\n=== SISTEMA DE LIMPEZA DE DADOS ===")
    
    processador = LimpezaDados()
    
    if processador.carregar_dados('dados_offline.json'):
        if processador.limpar_produtos():
            processador.salvar_json()
    
    print("\nProcesso concluído!")