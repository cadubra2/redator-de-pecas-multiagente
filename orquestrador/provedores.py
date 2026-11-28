"""Provedores de LLM para os papéis do loop.

- simulado: respostas gravadas (sem chave), para ver o loop rodar de ponta a ponta;
- openai / anthropic: SDKs oficiais, importados só no modo real;
- comando: qualquer outro LLM por linha de comando (Ollama, llama.cpp, um CLI próprio...). O prompt vai
  pela entrada padrão e a resposta é a saída padrão. Ex.: LLM_COMANDO="ollama run llama3.1".

Cada papel pode usar um provedor diferente: LLM_PROVEDOR_JUIZ=anthropic e LLM_PROVEDOR_REDATOR=openai,
por exemplo. Juízes de outro fornecedor que o Redator também reduzem o viés de "gostar do próprio texto".
"""
import glob
import os
import re
import shlex
import subprocess
import threading


class ErroLLM(RuntimeError):
    pass


class Simulado:
    """Lê respostas_gravadas/r<rodada>/<papel>-<k>.<ext>, onde k é a k-ésima chamada daquele papel
    naquela rodada. Sem o arquivo k, repete a última resposta gravada do papel na rodada."""
    nome = "simulado"

    def __init__(self, pasta):
        self.pasta = pasta
        self.cont = {}
        self.trava = threading.Lock()

    def completar(self, papel, rodada, sistema, usuario):
        with self.trava:
            k = self.cont[(rodada, papel)] = self.cont.get((rodada, papel), 0) + 1
        base = os.path.join(self.pasta, f"r{rodada}")
        achados = glob.glob(os.path.join(base, f"{papel}-{k}.*"))
        if not achados:
            todos = sorted(glob.glob(os.path.join(base, f"{papel}-*.*")),
                           key=lambda p: int(re.search(r"-(\d+)\.", os.path.basename(p)).group(1)))
            if not todos:
                raise ErroLLM(f"sem resposta gravada para {papel} na rodada {rodada}")
            achados = todos[-1:]
        with open(achados[0], encoding="utf-8") as f:
            return f.read()


class OpenAIProvedor:
    nome = "openai"

    def __init__(self):
        from openai import OpenAI  # importado só no modo real
        self.cliente = OpenAI()
        self.modelo = os.environ.get("OPENAI_MODELO", "gpt-4.1")

    def completar(self, papel, rodada, sistema, usuario):
        r = self.cliente.chat.completions.create(
            model=self.modelo,
            messages=[{"role": "system", "content": sistema}, {"role": "user", "content": usuario}],
        )
        return r.choices[0].message.content


_COM_FALLBACK = ("claude-opus-5-5", "claude-opus-5", "claude-sonnet-5-5", "claude-fable-5-1", "claude-fable-5-2")


class AnthropicProvedor:
    nome = "anthropic"

    def __init__(self):
        import anthropic  # importado só no modo real
        self.cliente = anthropic.Anthropic()
        self.modelo = os.environ.get("ANTHROPIC_MODELO", "claude-opus-5-5")
        self.esforco = os.environ.get("ANTHROPIC_ESFORCO", "high")

    def completar(self, papel, rodada, sistema, usuario):
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"} if self.modelo in _COM_FALLBACK else {}
        # streaming: a peça inteira pode passar de vários mil tokens
        with self.cliente.beta.messages.stream(
            model=self.modelo, max_tokens=64000, system=sistema,
            messages=[{"role": "user", "content": usuario}],
            output_config={"effort": self.esforco}, **extra,
        ) as stream:
            r = stream.get_final_message()
        if r.stop_reason == "refusal":
            raise ErroLLM("o modelo recusou o pedido")
        return "".join(b.text for b in r.content if b.type == "text")


class ComandoProvedor:
    nome = "comando"

    def __init__(self):
        self.cmd = os.environ.get("LLM_COMANDO")
        if not self.cmd:
            raise ErroLLM("defina LLM_COMANDO (ex.: 'ollama run llama3.1')")

    def completar(self, papel, rodada, sistema, usuario):
        r = subprocess.run(shlex.split(self.cmd), input=f"{sistema}\n\n---\n\n{usuario}", capture_output=True,
                           text=True, encoding="utf-8", timeout=1800)
        if r.returncode != 0:
            raise ErroLLM(f"o comando falhou: {r.stderr[-300:]}")
        return r.stdout


def provedor_para(papel, pasta_respostas, cache):
    """LLM_PROVEDOR_<PAPEL> (REDATOR, REVISOR, CRITICO, JUIZ) tem prioridade sobre LLM_PROVEDOR.
    `cache` é um dicionário da execução: um provedor por tipo, reaproveitado entre as chamadas."""
    grupo = re.sub(r"\d+$", "", papel).upper()
    nome = (os.environ.get(f"LLM_PROVEDOR_{grupo}") or os.environ.get("LLM_PROVEDOR") or "simulado").lower()
    chave = (nome, pasta_respostas)
    if chave not in cache:
        if nome == "simulado":
            cache[chave] = Simulado(pasta_respostas)
        elif nome == "openai":
            cache[chave] = OpenAIProvedor()
        elif nome == "anthropic":
            cache[chave] = AnthropicProvedor()
        elif nome == "comando":
            cache[chave] = ComandoProvedor()
        else:
            raise ErroLLM(f"provedor desconhecido: {nome} (simulado, openai, anthropic ou comando)")
    return cache[chave]
