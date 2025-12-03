import json
import re
import time
import requests
import os

LLAMA_URL = os.getenv("LLAMA_URL", "http://localhost:8080")
TIMEOUT = 120
MAX_TENTATIVAS = 5


PROMPT_FMT = """Responda EXATAMENTE neste formato:

Queixa: {queixa}
Orientações:
1. <primeira orientação curta e prática>
2. <segunda orientação curta e prática>
3. <terceira orientação curta e prática>
Observação: <observação>"""


def aguardar(timeout_total=600):

    print("⏳ Aguardando servidor carregar o modelo...")

    inicio = time.time()
    tent = 0

    while True:
        tent += 1
        try:
            r = requests.get(f"{LLAMA_URL}/health", timeout=5)
            if r.status_code == 200:
                print("✅ Servidor pronto! (/health OK)")
                return True
            else:
                msg = ""
                try:
                    msg_json = r.json()
                    msg = msg_json.get("error", {}).get("message", "")
                except Exception:
                    msg = r.text[:100]

                print(f"⏳ Tentativa {tent}: status {r.status_code} – {msg or 'modelo ainda carregando'}")
        except Exception as e:
            print(f"⏳ Tentativa {tent}: servidor ainda não respondeu ({e})")

        if time.time() - inicio > timeout_total:
            print("⛔ Tempo máximo de espera atingido (timeout_total).")
            return False

        time.sleep(5)


def chamar_modelo(queixa: str):
    prompt = PROMPT_FMT.format(queixa=queixa.strip())
    try:
        payload = {
            "prompt": prompt,
            "n_predict": 350,
            "temperature": 0.3,
            "top_p": 0.9,
            "stop": ["\n\nQueixa:", "Observação:"]
        }
        r = requests.post(f"{LLAMA_URL}/completion", json=payload, timeout=TIMEOUT)
        if r.status_code == 200:
            data = r.json()
            return (data.get("content") or "").strip()
        print(f"HTTP {r.status_code}: {r.text}")
        return None
    except Exception as e:
        print(f"Erro na geração: {e}")
        return None


def normalizar_saida(raw: str, queixa: str):
    if not raw:
        return None

    t = re.sub(r"[ \t]+", " ", raw)
    t = re.sub(r"\r\n?", "\n", t).strip()
    t = re.sub(r"^Queixa:.*$", "", t, flags=re.MULTILINE).strip()

    itens = re.findall(r"(?:^|\n)(?:\d+[.)]|[-•])\s*(.+?)(?=\n|$)", t)
    itens_limpos = []
    for item in itens:
        s = item.strip()
        s = re.sub(r"\[.*?\]", "", s)
        s = re.split(r"[.;](\s|$)", s)[0].strip()
        if s and len(s) > 3 and not s.startswith(("<", "[")):
            itens_limpos.append(s)

    itens_finais = itens_limpos[:3]
    while len(itens_finais) < 3:
        itens_finais.append("Manter repouso e hidratação")

    obs_padrao = "Se os sintomas piorarem ou persistirem, procure atendimento médico."
    obs = obs_padrao
    m = re.search(r"(?:Observação|Obs\.?):?\s*(.+?)(?:\n|$)", t, re.IGNORECASE)
    if m:
        extra = m.group(1).strip()
        if extra and not extra.endswith("."):
            extra += "."
        if extra:
            obs = f"{obs_padrao} {extra}"

    return (
        f"Queixa: {queixa}\n"
        f"Orientações:\n"
        f"1. {itens_finais[0]}\n"
        f"2. {itens_finais[1]}\n"
        f"3. {itens_finais[2]}\n"
        f"Observação: {obs}"
    )


def salvar_jsonl(queixa, orientacao):
    with open("registros_medicos.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "queixa": queixa,
            "orientacao": orientacao
        }, ensure_ascii=False) + "\n")


def gerar_orientacoes(queixa: str):

    queixa = queixa.strip()
    if not queixa:
        return None

    for _ in range(MAX_TENTATIVAS):
        raw = chamar_modelo(queixa)
        saida = normalizar_saida(raw, queixa) if raw else None
        if saida:
            salvar_jsonl(queixa, saida)
            return saida

    return None
