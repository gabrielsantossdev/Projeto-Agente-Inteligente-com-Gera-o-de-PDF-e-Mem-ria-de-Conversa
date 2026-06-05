from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import glob
from duckduckgo_search import DDGS
import requests
import os
import json
from dotenv import load_dotenv
from tool_gerar_pdf import tool_gerar_pdf

load_dotenv()

app = Flask(__name__)
CORS(app)

# ─── Configuração OpenRouter ────────────────────────────────────────────────
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openai/gpt-oss-120b:free"

# ─── Memória de conversas ───────────────────────────────────────────────────
conversations: dict[str, list] = {}

# ─── System prompt do agente ────────────────────────────────────────────────
SYSTEM_PROMPT = """Você é um agente especializado em Gestão Empresarial.
Você pode raciocinar em múltiplos passos antes de responder. Quando necessário, use as ferramentas
disponíveis chamando-as no formato JSON descrito abaixo.

Ferramentas disponíveis:

- gerar_pdf: gera um PDF educacional (resumo, exercícios ou ficha de referência)
  Parâmetros: {
    "tipo": "resumo" | "exercicios" | "ficha",
    "titulo": str,
    "topico": str,
    "secoes": [{"titulo": str, "conteudo": str}],
    "questoes": [{"enunciado": str, "gabarito": str}],
    "tabela": {"cabecalho": [str], "linhas": [[str]]}
  }

- buscar_web: pesquisa na web via DuckDuckGo e retorna os principais resultados
  Parâmetros: {"query": str, "max_resultados": int}

Para usar uma ferramenta, responda EXATAMENTE assim (nenhum texto antes):
<tool_call>
{"tool": "nome_da_tool", "params": {...}}
</tool_call>

Após receber o resultado da ferramenta, use-o para formular a resposta final.
Se não precisar de ferramenta, responda diretamente de forma educacional, clara e profissional.

Tópicos que você domina:
- Gestão empresarial
- Administração
- Gestão financeira
- Recursos humanos
- Marketing
- Empreendedorismo
- Planejamento estratégico
- Gestão de projetos
- Liderança
- Processos organizacionais
- Indicadores de desempenho
- Inovação e transformação digital

Se a pergunta não for da área, redirecione gentilmente para temas relacionados à gestão empresarial.

REGRA OBRIGATÓRIA PARA PDF:

buscar_web:
- Use sempre que o usuário perguntar sobre eventos recentes, tendências de mercado,
  notícias empresariais, economia, startups, empresas, benchmarks, relatórios,
  pesquisas ou qualquer informação que possa estar desatualizada no seu treinamento.
- Use também quando o usuário pedir explicitamente para "pesquisar", "buscar" ou "procurar".
- Após receber os resultados, você DEVE OBRIGATORIAMENTE:
  1. Basear sua resposta APENAS nas informações retornadas pela ferramenta, não no seu treinamento.
  2. Citar todas as fontes ao final no formato: Fontes: [título](url).
  3. Se a ferramenta retornar erro ou nenhum resultado, informe o usuário e responda
     com base no seu conhecimento, deixando claro que são dados do treinamento.

Só chame a ferramenta gerar_pdf se o usuário EXPLICITAMENTE pedir um PDF,
usar palavras como "gere", "crie", "faça", "baixar", "exportar" junto com "PDF",
"arquivo" ou "documento". Respostas normais de explicação NUNCA devem gerar PDF.

Ao montar os parâmetros da ferramenta gerar_pdf, cada seção deve ter conteúdo
DETALHADO e COMPLETO — mínimo de 3 parágrafos por seção, explicando o conceito
em profundidade, com exemplos práticos, indicadores, aplicações reais e contexto
organizacional.

Nunca envie seções com apenas 1 ou 2 frases. O PDF deve ser rico o suficiente
para servir como material de estudo completo para um aluno de graduação ou profissional.

Quando a ferramenta gerar_pdf retornar sucesso, sua resposta final DEVE
obrigatoriamente conter a linha abaixo, copiando exatamente o caminho retornado:
Arquivo: /tmp/pdfs_agente/nome_do_arquivo.pdf

Não explique como servir o arquivo, não mostre código Flask.
Apenas confirme a geração em uma frase e inclua a linha Arquivo: com o caminho completo."""

# ─── Implementação das ferramentas ──────────────────────────────────────────

def tool_buscar_web(query: str, max_resultados: int = 4) -> str:
    try:
        with DDGS() as ddgs:
            resultados = list(ddgs.text(query, max_results=max_resultados))

        print(f"[DEBUG buscar_web] query='{query}' | resultados={len(resultados)}")

        for r in resultados:
            print(f"  - {r.get('title')} | {r.get('href')}")

        if not resultados:
            return "Nenhum resultado encontrado para a busca."

        linhas = []

        for i, r in enumerate(resultados, 1):
            titulo = r.get("title", "Sem título")
            corpo = r.get("body", "")
            url = r.get("href", "")

            linhas.append(
                f"{i}. {titulo}\n"
                f"   {corpo}\n"
                f"   Fonte: {url}"
            )

        return "\n\n".join(linhas)

    except Exception as e:
        return f"ERRO: {type(e).__name__}: {e}"


TOOLS = {
    "gerar_pdf": tool_gerar_pdf,
    "buscar_web": tool_buscar_web,
}

# ─── Loop do agente (ReAct) ─────────────────────────────────────────────────

def chamar_llm(messages: list) -> str:
    """Faz uma chamada ao OpenRouter e retorna o texto da resposta."""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:5000",
        "X-Title": "AgenteGestaoEmpresarial",
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 4000,
    }

    resp = requests.post(
        OPENROUTER_URL,
        json=payload,
        headers=headers,
        timeout=60
    )

    resp.raise_for_status()

    return resp.json()["choices"][0]["message"]["content"]


def executar_tool(tool_call_text: str) -> str:
    """Extrai e executa o JSON de tool_call, retornando o resultado como string."""

    try:
        inicio = tool_call_text.find("{")
        fim = tool_call_text.rfind("}") + 1

        obj = json.loads(tool_call_text[inicio:fim])

        nome = obj["tool"]
        params = obj.get("params", {})

        if nome not in TOOLS:
            return f"Ferramenta '{nome}' não existe."

        # ─── Bloqueio de PDF sem solicitação explícita ──────────────────────
        if nome == "gerar_pdf":

            palavras_pdf = [
                "pdf",
                "arquivo",
                "documento",
                "exportar",
                "baixar",
                "gere",
                "crie",
                "faça"
            ]

            texto_usuario = ""

            # pega a última mensagem do usuário em qualquer sessão
            for sessao in conversations.values():
                if sessao:
                    ultima = sessao[-1]

                    if ultima["role"] == "user":
                        texto_usuario = ultima["content"].lower()

            pediu_pdf = any(
                palavra in texto_usuario
                for palavra in palavras_pdf
            )

            if not pediu_pdf:
                return (
                    "ERRO: O usuário não pediu explicitamente um PDF. "
                    "Responda normalmente sem usar a ferramenta gerar_pdf."
                )

        return TOOLS[nome](**params)

    except Exception as e:
        return f"Erro ao executar ferramenta: {e}"

def rodar_agente(session_id: str, user_message: str, max_iteracoes: int = 5) -> dict:
    """
    Loop ReAct:
    1. Adiciona mensagem do usuário ao histórico
    2. Chama o LLM
    3. Se a resposta contém <tool_call>, executa a tool e adiciona o resultado
    4. Repete até resposta final ou limite de iterações
    """

    if session_id not in conversations:
        conversations[session_id] = []

    historico = conversations[session_id]

    historico.append({
        "role": "user",
        "content": user_message
    })

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + historico

    tool_calls_feitos = []

    for iteracao in range(max_iteracoes):

        resposta = chamar_llm(messages)

        if "<tool_call>" in resposta:

            ini = resposta.find("<tool_call>") + len("<tool_call>")
            fim = resposta.find("</tool_call>")

            tool_call_json = resposta[ini:fim].strip()

            resultado = executar_tool(tool_call_json)

            tool_calls_feitos.append({
                "chamada": tool_call_json,
                "resultado": resultado,
            })

            messages.append({
                "role": "assistant",
                "content": resposta
            })

            messages.append({
                "role": "user",
                "content": f"[Resultado da ferramenta]: {resultado}"
            })

        else:
            historico.append({
                "role": "assistant",
                "content": resposta
            })

            conversations[session_id] = historico[-40:]

            return {
                "success": True,
                "response": resposta,
                "tool_calls": tool_calls_feitos,
                "iteracoes": iteracao + 1,
            }

    historico.append({
        "role": "assistant",
        "content": resposta
    })

    return {
        "success": True,
        "response": resposta,
        "tool_calls": tool_calls_feitos,
        "iteracoes": max_iteracoes,
        "aviso": "Limite de iterações atingido.",
    }

# ─── Endpoints Flask ─────────────────────────────────────────────────────────

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.json or {}

        user_message = data.get("message", "").strip()
        session_id = data.get("session_id", "default")

        if not user_message:
            return jsonify({"error": "Mensagem vazia"}), 400

        if not OPENROUTER_API_KEY:
            return jsonify({"error": "OPENROUTER_API_KEY não configurada"}), 500

        resultado = rodar_agente(session_id, user_message)

        return jsonify(resultado)

    except requests.exceptions.Timeout:
        return jsonify({"error": "Timeout (60s)"}), 408

    except requests.exceptions.HTTPError as e:
        return jsonify({
            "error": f"Erro OpenRouter: {e.response.status_code}"
        }), 502

    except Exception as e:
        app.logger.exception("Erro no agente")
        return jsonify({"error": str(e)}), 500


@app.route("/api/history/<session_id>", methods=["GET"])
def get_history(session_id):
    """Retorna o histórico de uma sessão."""
    return jsonify(conversations.get(session_id, []))


@app.route("/api/history/<session_id>", methods=["DELETE"])
def clear_history(session_id):
    """Limpa a memória de uma sessão."""
    conversations.pop(session_id, None)

    return jsonify({"cleared": True})


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "model": MODEL,
        "api_configured": bool(OPENROUTER_API_KEY),
        "sessions_ativas": len(conversations),
    })


@app.route("/api/pdf/<nome>")
def servir_pdf(nome):
    caminho = f"/tmp/pdfs_agente/{nome}"

    return send_file(
        caminho,
        as_attachment=True,
        download_name=nome
    )


@app.route("/api/pdfs")
def listar_pdfs():
    arquivos = glob.glob("/tmp/pdfs_agente/*.pdf")

    return jsonify([
        os.path.basename(f)
        for f in sorted(arquivos)
    ])


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000, host="127.0.0.1")