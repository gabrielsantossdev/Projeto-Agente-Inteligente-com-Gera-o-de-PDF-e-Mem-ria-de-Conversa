"""
Chatbot para Gestão Empresarial
Um assistente simples em Python puro para tirar dúvidas sobre gestão empresarial
"""

import re
from typing import Dict, List, Tuple

class ChatbotGestao:
    """Chatbot especializado em Gestão Empresarial"""
    
    def __init__(self):
        """Inicializa o chatbot com base de conhecimento"""
        self.base_conhecimento = self._criar_base_conhecimento()
        self.historico = []
        
    def _criar_base_conhecimento(self) -> Dict[str, str]:
        """
        Cria a base de conhecimento sobre o assunto
        Estrutura: palavras-chave -> resposta
        """
        return {

            # Administração
            "administração": """Administração é o processo de planejar, organizar,
dirigir e controlar os recursos de uma empresa para atingir objetivos.

Funções principais:
- Planejamento
- Organização
- Direção
- Controle""",

            "empresa": """Uma empresa é uma organização criada para produzir bens
ou serviços visando lucro ou objetivos sociais.

Tipos de empresas:
- Pequena empresa
- Média empresa
- Grande empresa
- Microempreendedor Individual (MEI)""",

            "gestão": """Gestão empresarial envolve administrar recursos humanos,
financeiros, materiais e tecnológicos de uma organização.

Objetivos:
- Melhorar resultados
- Aumentar produtividade
- Reduzir custos
- Garantir crescimento""",

            # Planejamento
            "planejamento": """Planejamento é a definição de objetivos e estratégias.

Tipos:
- Estratégico: longo prazo
- Tático: médio prazo
- Operacional: curto prazo

Ajuda a empresa a alcançar metas organizacionais.""",

            "estratégia": """Estratégia empresarial é o conjunto de ações utilizadas
para alcançar vantagens competitivas.

Exemplos:
- Liderança em custos
- Diferenciação
- Foco em nichos de mercado""",

            # Recursos Humanos
            "rh": """RH (Recursos Humanos) é o setor responsável pela gestão de pessoas.

Funções:
- Recrutamento
- Seleção
- Treinamento
- Avaliação de desempenho
- Motivação dos colaboradores""",

            "liderança": """Liderança é a capacidade de influenciar pessoas para
atingir objetivos.

Características de um líder:
- Comunicação
- Motivação
- Tomada de decisão
- Trabalho em equipe""",

            "motivação": """Motivação é o estímulo que leva funcionários a produzir melhor.

Fatores motivacionais:
- Reconhecimento
- Salário
- Ambiente de trabalho
- Crescimento profissional""",

            # Financeiro
            "financeiro": """O setor financeiro controla recursos monetários da empresa.

Atividades:
- Controle de caixa
- Pagamentos
- Investimentos
- Fluxo de caixa
- Planejamento financeiro""",

            "fluxo": """Fluxo de caixa é o controle das entradas e saídas de dinheiro.

Importância:
- Evita prejuízos
- Ajuda no planejamento
- Controla despesas
- Avalia a saúde financeira""",

            "lucro": """Lucro é o ganho obtido após descontar os custos e despesas.

Fórmula:
LUCRO = RECEITAS - DESPESAS

Pode ser:
- Lucro bruto
- Lucro líquido""",

            "custos": """Custos são gastos relacionados à produção ou operação.

Tipos:
- Custos fixos
- Custos variáveis
- Custos diretos
- Custos indiretos""",

            # Marketing
            "marketing": """Marketing é o conjunto de estratégias para divulgar produtos
e conquistar clientes.

Objetivos:
- Aumentar vendas
- Fortalecer marca
- Atrair clientes
- Fidelizar consumidores""",

            "cliente": """O cliente é a pessoa ou empresa que compra produtos ou serviços.

Importância:
- Gera receita
- Ajuda no crescimento
- Influencia a reputação da empresa""",

            "vendas": """Vendas representam a comercialização de produtos ou serviços.

Boas práticas:
- Atendimento de qualidade
- Conhecimento do produto
- Comunicação eficiente""",

            # Produção
            "produção": """Produção é o processo de transformar recursos em produtos
ou serviços.

Objetivos:
- Eficiência
- Qualidade
- Redução de desperdícios""",

            "qualidade": """Qualidade é a capacidade de atender às expectativas do cliente.

Benefícios:
- Satisfação do cliente
- Redução de erros
- Maior competitividade""",

            "estoque": """Estoque é o conjunto de produtos armazenados pela empresa.

Funções:
- Garantir abastecimento
- Evitar faltas
- Controlar mercadorias""",

            # Empreendedorismo
            "empreendedorismo": """Empreendedorismo é a capacidade de criar e gerenciar negócios.

Características do empreendedor:
- Inovação
- Criatividade
- Planejamento
- Persistência""",

            "mei": """MEI significa Microempreendedor Individual.

Vantagens:
- Formalização simples
- Baixo custo
- Emissão de nota fiscal
- Benefícios previdenciários""",

            # Comandos
            "ajuda": """Comandos disponíveis:
- Digite perguntas naturais sobre gestão empresarial
- 'sair' ou 'quit' para finalizar
- 'tópicos' para ver temas disponíveis

Tópicos principais:
Administração, Gestão, Planejamento, Estratégia,
RH, Liderança, Motivação,
Financeiro, Fluxo de Caixa, Lucro, Custos,
Marketing, Cliente, Vendas,
Produção, Qualidade, Estoque,
Empreendedorismo, MEI
            """,
        }
    
    def _extrair_palavras_chave(self, texto: str) -> List[str]:
        """Extrai palavras-chave do texto do usuário"""
        texto_limpo = re.sub(r'[^\w\s]', '', texto.lower())
        return texto_limpo.split()
    
    def _buscar_resposta(self, pergunta: str) -> str:
        """Busca a melhor resposta para a pergunta"""
        palavras_chave = self._extrair_palavras_chave(pergunta)
        
        # Busca por correspondência exata
        for palavra in palavras_chave:
            if palavra in self.base_conhecimento:
                return self.base_conhecimento[palavra]
        
        # Busca por similaridade
        for palavra in palavras_chave:
            for chave, resposta in self.base_conhecimento.items():
                if palavra in chave or chave in palavra:
                    return resposta
        
        return self._resposta_padrao(palavras_chave)
    
    def _resposta_padrao(self, palavras_chave: List[str]) -> str:
        """Resposta padrão"""
        if not palavras_chave:
            return "Por favor, faça uma pergunta sobre Gestão Empresarial."
        
        palavra = palavras_chave[0]
        
        return f"""Desculpe, não tenho informações específicas sobre '{palavra}'.

Tópicos que posso ajudar:
- Administração e Gestão
- Planejamento e Estratégia
- RH e Liderança
- Financeiro e Lucro
- Marketing e Vendas
- Produção e Qualidade
- Empreendedorismo

Digite 'ajuda' para mais informações."""
    
    def responder(self, pergunta: str) -> str:
        """Responde à pergunta do usuário"""
        
        if not pergunta.strip():
            return "Por favor, faça uma pergunta."
        
        resposta = self._buscar_resposta(pergunta)
        
        self.historico.append({
            'pergunta': pergunta,
            'resposta': resposta
        })
        
        return resposta
    
    def listar_topicos(self) -> str:
        """Lista tópicos disponíveis"""
        topicos = sorted(self.base_conhecimento.keys())
        return "Tópicos disponíveis:\n" + "\n".join(f"- {t}" for t in topicos)
    
    def processar_comando(self, entrada: str) -> Tuple[str, bool]:
        """
        Processa comandos do usuário
        Retorna: (resposta, continuar)
        """
        
        entrada = entrada.strip()
        
        if entrada.lower() in ['sair', 'quit', 'exit']:
            return "Até logo! Bons estudos em Gestão Empresarial!", False
        
        if entrada.lower() in ['tópicos', 'topicos']:
            return self.listar_topicos(), True
        
        if entrada.lower() == 'ajuda':
            return self.base_conhecimento['ajuda'], True
        
        resposta = self.responder(entrada)
        return resposta, True


def main():
    """Função principal"""
    
    print("=" * 70)
    print("CHATBOT - GESTÃO EMPRESARIAL")
    print("=" * 70)

    print("\nOlá! Sou um assistente para tirar dúvidas sobre Gestão Empresarial.")
    print("Você pode fazer perguntas naturais sobre administração, marketing,")
    print("financeiro, RH, liderança e empreendedorismo.")

    print("\nDigite 'ajuda' para ver os comandos disponíveis")
    print("Digite 'sair' para finalizar a conversa\n")

    chatbot = ChatbotGestao()
    
    while True:
        try:
            pergunta = input("\nVocê: ").strip()
            
            if not pergunta:
                continue
            
            resposta, deve_continuar = chatbot.processar_comando(pergunta)
            
            print("\nChatbot:", resposta)
            
            if not deve_continuar:
                break
                
        except KeyboardInterrupt:
            print("\n\nConversa interrompida. Até logo!")
            break
            
        except Exception as e:
            print(f"Erro: {e}")
            continue


if __name__ == "__main__":
    main()
