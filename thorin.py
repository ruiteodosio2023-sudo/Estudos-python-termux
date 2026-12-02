import json
import os
import re
import subprocess
import requests
import pyttsx3

# Configurações do Thorin
OLLAMA_URL = "http://localhost:11434/api/chat"
MODELO = "thorin-dev"
PASTA_PROJETOS = r"C:\Projetos"


def configurar_voz():
    """Inicializa o motor de voz e seleciona uma voz masculina (Daniel ou padrão)."""
    try:
        engine = pyttsx3.init()
        vozes = engine.getProperty("voices")
        voz_escolhida = None

        for voz in vozes:
            nome = voz.name.lower()
            if "daniel" in nome or "david" in nome or "male" in nome or "masculin" in nome:
                voz_escolhida = voz.id
                break

        if voz_escolhida:
            engine.setProperty("voice", voz_escolhida)

        engine.setProperty("rate", 185)
        engine.setProperty("volume", 1.0)
        return engine
    except Exception as e:
        print(f"[AVISO] Voz indisponível ({e}). A seguir apenas em modo de texto.")
        return None


def falar(engine, texto):
    """Lê apenas as explicações em voz alta, ignorando blocos de código."""
    if not engine:
        return
    texto_limpo = re.sub(r"```[\s\S]*?```", " Código gerado no ecrã. ", texto)
    texto_limpo = re.sub(r"[*#`]", "", texto_limpo).strip()

    if texto_limpo:
        try:
            engine.say(texto_limpo)
            engine.runAndWait()
        except Exception:
            pass


def resolver_caminho(caminho):
    """Resolve caminhos relativos a partir de C:\\Projetos."""
    caminho = caminho.strip().strip('"').strip("'")
    if not os.path.isabs(caminho):
        return os.path.join(PASTA_PROJETOS, caminho)
    return caminho


def ler_arquivo_codigo(caminho):
    """Lê o conteúdo de um ficheiro local para o Thorin analisar."""
    caminho = resolver_caminho(caminho)
    if not os.path.exists(caminho):
        return None, f"Ficheiro não encontrado: {caminho}"

    try:
        with open(caminho, "r", encoding="utf-8", errors="replace") as f:
            return f.read(), caminho
    except Exception as e:
        return None, f"Erro ao ler ficheiro: {e}"


def salvar_ultimo_codigo(resposta_ia, nome_arquivo):
    """Extrai o primeiro bloco de código da última resposta e guarda em ficheiro."""
    blocos = re.findall(r"```(?:\w+)?\n([\s\S]*?)```", resposta_ia)
    if not blocos:
        return False, "Nenhum bloco de código encontrado na última resposta do Thorin."

    caminho_destino = resolver_caminho(nome_arquivo)
    pasta_pai = os.path.dirname(caminho_destino)
    if pasta_pai:
        os.makedirs(pasta_pai, exist_ok=True)

    try:
        with open(caminho_destino, "w", encoding="utf-8") as f:
            f.write(blocos[0].strip() + "\n")
        return True, f"Código guardado com sucesso em: {caminho_destino}"
    except Exception as e:
        return False, f"Erro ao guardar ficheiro: {e}"


def obter_contexto_git(caminho_repo):
    """Recolhe git status e git diff (limitado) de uma pasta de projeto."""
    pasta = resolver_caminho(caminho_repo)
    if not os.path.isdir(pasta):
        return None, f"Pasta não encontrada: {pasta}"

    try:
        status = subprocess.run(
            ["git", "status", "--short"],
            cwd=pasta,
            capture_output=True,
            text=True,
            timeout=15
        )
        if status.returncode != 0:
            return None, f"Esta pasta não parece ser um repositório Git válido ({status.stderr.strip()})."

        diff = subprocess.run(
            ["git", "diff"],
            cwd=pasta,
            capture_output=True,
            text=True,
            timeout=15
        )
        resumo_diff = diff.stdout.strip()
        if len(resumo_diff) > 3500:
            resumo_diff = resumo_diff[:3500] + "\n... [diff truncado para análise]"

        return {
            "pasta": pasta,
            "status": status.stdout.strip() or "(sem alterações pendentes)",
            "diff": resumo_diff or "(sem diferenças de linhas registadas)"
        }, None
    except FileNotFoundError:
        return None, "O comando 'git' não foi encontrado no sistema."
    except Exception as e:
        return None, f"Erro ao consultar Git: {e}"


def listar_arquivos_projeto(caminho_projeto):
    """Lista ficheiros relevantes do projeto ignorando pastas técnicas comuns."""
    pasta = resolver_caminho(caminho_projeto)
    if not os.path.isdir(pasta):
        return None, f"Pasta não encontrada: {pasta}"

    ignorar = {".git", "__pycache__", ".venv", "venv", "node_modules"}
    arquivos_encontrados = []

    for raiz, dirs, files in os.walk(pasta):
        dirs[:] = [d for d in dirs if d not in ignorar]
        for nome in sorted(files):
            caminho_completo = os.path.join(raiz, nome)
            relativo = os.path.relpath(caminho_completo, pasta)
            arquivos_encontrados.append(relativo)

    return arquivos_encontrados, pasta


def enviar_para_thorin(historico):
    """Envia o histórico para o Ollama em modo streaming para evitar timeout."""
    payload = {
        "model": MODELO,
        "messages": historico,
        "stream": True
    }
    try:
        resposta = requests.post(OLLAMA_URL, json=payload, timeout=300, stream=True)
        resposta.raise_for_status()

        texto_completo = []
        for linha in resposta.iter_lines(decode_unicode=True):
            if not linha:
                continue
            import json
            dados = json.loads(linha)
            parte = dados.get("message", {}).get("content", "")
            if parte:
                print(parte, end="", flush=True)
                texto_completo.append(parte)
            if dados.get("done"):
                break

        print("\n")
        return "".join(texto_completo).strip()
    except requests.exceptions.ConnectionError:
        return "[ERRO] Não consegui ligar ao Ollama. Verifique se ele está aberto no Windows."
    except requests.exceptions.ReadTimeout:
        return "[ERRO] O Ollama demorou demais mesmo em streaming. Tente um modelo menor ou reduza num_ctx."
    except Exception as e:
        return f"[ERRO] Falha na comunicação com o modelo: {e}"

def main():
    os.system("cls" if os.name == "nt" else "clear")
    engine = configurar_voz()
    historico = []
    ultima_resposta = ""

    print("=" * 68)
    print("        THORIN DEV v3.0 - ENGENHARIA LOCAL & GIT ASSISTANT")
    print("=" * 68)
    print(" Comandos disponíveis:")
    print("  /ler <caminho>     -> Analisa um ficheiro de código")
    print("  /salvar <caminho>  -> Guarda o último bloco de código gerado")
    print("  /git <pasta>       -> Analisa alterações e sugere commit + comandos")
    print("  /readme <pasta>    -> Gera um README.md para o projeto indicado")
    print("  /voz               -> Liga ou desliga a voz do Thorin")
    print("  /limpar            -> Limpa o histórico da conversa atual")
    print("  sair               -> Encerra o Thorin")
    print("=" * 68)

    voz_ativa = True
    saudacao = "Thorin versão 3 online. Pronto para código, Git e documentação."
    print(f"\nThorin: {saudacao}\n")
    falar(engine, saudacao)

    while True:
        try:
            entrada = input("Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            break

        if not entrada:
            continue

        if entrada.lower() in ("sair", "exit", "quit"):
            despedida = "Sessão encerrada. Bom trabalho no seu portfólio."
            print(f"\nThorin: {despedida}")
            if voz_ativa:
                falar(engine, despedida)
            break

        if entrada.lower() == "/voz":
            voz_ativa = not voz_ativa
            status = "ativada" if voz_ativa else "desativada"
            print(f"[SISTEMA] Voz do Thorin {status}.\n")
            continue

        if entrada.lower() == "/limpar":
            historico.clear()
            print("[SISTEMA] Memória da conversa atual limpa.\n")
            continue

        if entrada.lower().startswith("/ler "):
            alvo = entrada[5:].strip()
            conteudo, info = ler_arquivo_codigo(alvo)
            if conteudo is None:
                print(f"[ERRO] {info}\n")
                continue
            print(f"[SISTEMA] A ler ficheiro: {info}...\n")
            entrada = (
                f"Analise o ficheiro '{info}' abaixo. Aponte melhorias de "
                f"segurança, clareza e boas práticas para o GitHub:\n\n```\n{conteudo}\n```"
            )

        elif entrada.lower().startswith("/salvar "):
            destino = entrada[8:].strip()
            ok, msg = salvar_ultimo_codigo(ultima_resposta, destino)
            print(f"[SISTEMA] {msg}\n")
            continue

        elif entrada.lower().startswith("/git "):
            alvo_pasta = entrada[5:].strip()
            dados_git, erro_git = obter_contexto_git(alvo_pasta)
            if erro_git:
                print(f"[ERRO] {erro_git}\n")
                continue
            print(f"[SISTEMA] A inspecionar repositório Git em: {dados_git['pasta']}...\n")
            entrada = (
                f"Analise o estado do repositório Git em '{dados_git['pasta']}'.\n"
                f"Forneça:\n"
                f"1. Uma mensagem de commit clara no padrão Conventional Commits (ex: feat:, fix:, docs:).\n"
                f"2. Os comandos Git prontos para adicionar e fazer commit.\n"
                f"3. Algum alerta caso exista ficheiro sensível ou desnecessário.\n\n"
                f"git status --short:\n```\n{dados_git['status']}\n```\n\n"
                f"git diff:\n```\n{dados_git['diff']}\n```"
            )

        elif entrada.lower().startswith("/readme "):
            alvo_pasta = entrada[8:].strip()
            arquivos, info_pasta = listar_arquivos_projeto(alvo_pasta)
            if arquivos is None:
                print(f"[ERRO] {info_pasta}\n")
                continue
            print(f"[SISTEMA] A mapear estrutura de: {info_pasta}...\n")
            lista_str = "\n".join(f"- {a}" for a in arquivos) if arquivos else "(pasta vazia)"
            entrada = (
                f"Crie um README.md profissional e objetivo para o projeto localizado em '{info_pasta}', "
                f"com base nos ficheiros encontrados:\n{lista_str}\n\n"
                f"Inclua: título, descrição, estrutura do projeto, como executar e próximos passos/roadmap. "
                f"Coloque o README.md completo dentro de um bloco ```markdown."
            )

        historico.append({"role": "user", "content": entrada})
        print("\nThorin: ", end="", flush=True)

        resposta = enviar_para_thorin(historico)

        if not resposta.startswith("[ERRO]"):
            historico.append({"role": "assistant", "content": resposta})
            ultima_resposta = resposta
            if voz_ativa:
                falar(engine, resposta)
        else:
            print(f"{resposta}\n")


if __name__ == "__main__":
    main()