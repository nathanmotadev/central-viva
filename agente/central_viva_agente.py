"""
Central Viva - agente que transforma dúvidas repetidas de creators em tutoriais.

Pipeline (o mesmo da arquitetura):
  1. entrada      -> mensagens de WhatsApp, e-mail e Reclame Aqui
  2. anonimizar   -> tira nome, telefone, e-mail e CPF antes de qualquer IA
  3. embeddings   -> cada mensagem vira um vetor (produção: PostgreSQL + pgvector)
  4. agrupar      -> mensagens parecidas viram um "tema"
  5. comparar     -> o tema já tem tutorial na Central de Ajuda? tem regra oficial?
  6. rascunhar    -> Claude escreve o tutorial usando SÓ regras oficiais, com fonte
  7. aprovar      -> uma pessoa aprova; status salvo em SQL
  8. publicar     -> tutorial vai para a Central e para a tela do app

Como rodar:
  python central_viva_agente.py            # modo demonstração (sem internet, sem chave)
  ANTHROPIC_API_KEY=... python central_viva_agente.py --claude   # rascunho escrito pelo Claude

No modo demonstração, os embeddings são calculados localmente (trigramas de letras)
e o rascunho sai de um modelo de texto fixo. A lógica do pipeline é a mesma.
"""
import json, math, os, re, sqlite3, sys, unicodedata
from collections import Counter

# ---------------------------------------------------------------- 1. ENTRADA
# canal "reclame_aqui": resumo de reclamações reais (out/2025 a nov/2026), sem nomes.
# canal "whatsapp"/"email": mensagens de EXEMPLO, inventadas para o teste.
MENSAGENS = [
    ("reclame_aqui", "07/10/2026", "Não consigo sacar R$ 15,00 que tenho disponível na plataforma. Estou com dificuldade para fazer vendas e esse dinheiro faz diferença."),
    ("reclame_aqui", "05/11/2026", "Não consigo realizar o saque do meu saldo e também não me aceitam na vitrine de afiliados."),
    ("reclame_aqui", "08/10/2026", "Preciso configurar meus dados bancários para receber e não tenho retorno."),
    ("reclame_aqui", "06/11/2026", "Fiz a solicitação de afiliação a uma marca no dia 30 e não tive retorno sobre a afiliação."),
    ("reclame_aqui", "08/12/2025", "Quero me afiliar e não consigo, a afiliação não sai. Preciso de retorno urgente."),
    ("reclame_aqui", "05/11/2026", "Comecei agora nesse mundo de creator e não entendo o link 2YOU de divulgação nem os links personalizados."),
    ("reclame_aqui", "05/12/2025", "Não encontro meu link de divulgação no app."),
    ("reclame_aqui", "29/10/2026", "Fui aprovada pela marca mas não consegui entrar no grupo de WhatsApp da marca e o e-mail da marca não responde."),
    ("reclame_aqui", "14/10/2026", "Não sei como criar cupom de desconto e meus clientes estão pedindo, preciso de ajuda urgente."),
    ("reclame_aqui", "06/10/2026", "Tenho dúvidas sobre amostra: qual o limite de amostras e o prazo para chegar?"),
    ("whatsapp", "exemplo", "Oi, aqui é a Júlia Souza, meu número é (11) 98765-4321. Tenho R$ 12 de saldo e o botão de sacar não funciona, não dá pra clicar."),
    ("email", "exemplo", "Olá, sou o Pedro (pedro.lima@email.com, CPF 123.456.789-00). Por que não consigo sacar meu saldo? O botão de saque fica cinza."),
    ("whatsapp", "exemplo", "Onde eu cadastro minha conta bancária pra receber as comissões? Não acho os dados bancários."),
    ("email", "exemplo", "Pedi afiliação numa marca faz uma semana e continua pendente, sem retorno. Quanto tempo demora a afiliação?"),
    ("whatsapp", "exemplo", "Cadê o meu link de divulgação? Quero colocar na bio e não encontro o link."),
]

# ------------------------------------------------- base oficial (Central de Ajuda)
TUTORIAIS = {
    "Como criar meu link 2YOU": "criar link 2YOU página de links do creator bio redes sociais links personalizados",
    "Como criar cupom de desconto": "criar cupom de desconto limite máximo de desconto definido pela marca clientes",
    "Como solicitar e acompanhar uma amostra": "solicitar amostra acompanhar amostra limite de amostras prazo de envio",
    "Como se afiliar a uma marca da vitrine": "afiliar marca vitrine pedido pendente até o produtor aprovar ou rejeitar",
    "Guia do app YouShop Creators": "guia do app creators passo a passo afiliação saque carteira cupom link reserva de garantia",
}
# Cada regra: texto oficial + fonte. Regra com "falta" = a Central não define isso.
REGRAS = [
    {"id": "R1", "tema": "saque", "texto": "O saque mínimo é de R$ 20,00.", "fonte": "Guia do app YouShop Creators"},
    {"id": "R2", "tema": "saque", "texto": "Cada saque abaixo de R$ 10.000,00 tem taxa de R$ 3,67. Acima disso, é grátis.", "fonte": "Guia do app YouShop Creators"},
    {"id": "R3", "tema": "saque", "texto": "Venda no cartão de crédito fica disponível em D+30. Venda por Pix ou boleto, em D+2.", "fonte": "Primeiros passos para se afiliar a um produto"},
    {"id": "R4", "tema": "saque", "texto": "Pedido de saque até 12h é pago em até 1 dia útil; depois das 12h, no próximo dia útil.", "fonte": "Guia do app YouShop Creators"},
    {"id": "R5", "tema": "saque", "texto": "A YouShop retém 1% das vendas como reserva de garantia.", "fonte": "Guia do app YouShop Creators",
     "falta": "Prazo de liberação da reserva nas primeiras vendas", "area": "Financeiro"},
    {"id": "R6", "tema": "afiliacao", "texto": "A afiliação pode ser automática ou depender da aprovação da marca.", "fonte": "Guia do app YouShop Creators",
     "falta": "Prazo máximo para a marca responder a um pedido de afiliação", "area": "Comercial"},
    {"id": "R7", "tema": "banco", "texto": "Para sacar, é preciso ter uma conta bancária cadastrada.", "fonte": "Guia do app YouShop Creators",
     "falta": "Passo a passo de onde cadastrar a conta no app", "area": "Produto"},
    {"id": "R9", "tema": "cupom", "texto": "O desconto máximo do cupom é definido pela marca (ex.: até 20%).", "fonte": "Guia do app YouShop Creators"},
    {"id": "R10", "tema": "amostra", "texto": "Cada creator pode pedir até 5 amostras; a marca tem 7 dias para aprovar.", "fonte": "Como gerenciar solicitações de amostra de Creators"},
    {"id": "R11", "tema": "marca", "texto": "Marcas podem criar grupos e convites para seus creators.", "fonte": "Tutoriais do lado da marca sobre afiliados",
     "falta": "Canal oficial quando a marca que aprovou o creator não responde", "area": "Comercial"},
    {"id": "R8", "tema": "link", "texto": "O link de divulgação fica em 'Links de divulgação', abaixo de 'Minhas vendas'.", "fonte": "Resposta oficial da YouShop no Reclame Aqui (05/11/2026)"},
]
PALAVRAS_TEMA = {  # só para ligar tema -> regras; quem agrupa são os vetores
    "saque": ["saque", "sacar", "saldo"], "afiliacao": ["afiliação", "afiliar"],
    "banco": ["bancária", "bancários", "conta"], "link": ["link"],
    "cupom": ["cupom"], "amostra": ["amostra"], "marca": ["grupo", "marca não responde", "e-mail da marca"],
}

# ------------------------------------------------------------- 2. ANONIMIZAR
def anonimizar(t):
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[E-MAIL]", t)
    t = re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[CPF]", t)
    t = re.sub(r"\(?\d{2}\)?\s?9?\d{4}-?\d{4}", "[TELEFONE]", t)
    t = re.sub(r"(aqui é (?:a|o)|sou (?:a|o)|meu nome é)\s+[A-ZÁÉÍÓÚ][a-záéíóúãõç]+(?:\s[A-ZÁÉÍÓÚ][a-záéíóúãõç]+)?",
               r"\1 [NOME]", t)
    return t

# ------------------------------------------------------------- 3. EMBEDDINGS
def _norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))

PARADAS = set(_norm(_t) for _t in ("a o e de do da que não no na me meu minha um uma para pra com por os as se eu é tem em mas nem "
              "preciso ajuda urgente retorno consigo sei como estou tenho também quero nao").split())
SINONIMOS = {"sacar": "saque", "saldo": "saque", "carteira": "saque", "afiliar": "afiliacao",
             "bancaria": "banco", "bancarios": "banco", "conta": "banco", "receber": "banco",
             "divulgacao": "link", "links": "link", "2you": "link"}

def embed(texto):
    """Demonstração: vetor de palavras (radical + sinônimos do creator).
    Produção: API de embeddings -> coluna vector do pgvector."""
    v = Counter()
    for p in re.findall(r"[a-z0-9]+", _norm(texto)):
        if p in PARADAS or len(p) < 3:
            continue
        v[SINONIMOS.get(p, p[:5])] += 1
    n = math.sqrt(sum(x * x for x in v.values())) or 1
    return {k: x / n for k, x in v.items()}

def cos(a, b):
    return sum(x * b.get(k, 0) for k, x in a.items())

# ------------------------------------------------------------- 4. AGRUPAR
def agrupar(vetores, limiar=0.20):
    grupos = []  # cada grupo: lista de índices
    for i, v in enumerate(vetores):
        melhor, nota = None, 0
        for g in grupos:
            s = sum(cos(v, vetores[j]) for j in g) / len(g)
            if s > nota:
                melhor, nota = g, s
        if melhor is not None and nota >= limiar:
            melhor.append(i)
        else:
            grupos.append([i])
    return grupos

# ------------------------------------------------------------- 5. COMPARAR
def regras_do_tema(textos):
    tudo = _norm(" ".join(textos))
    temas = [t for t, ps in PALAVRAS_TEMA.items() if any(_norm(p) in tudo for p in ps)]
    tema = max(temas, key=lambda t: sum(tudo.count(_norm(p)) for p in PALAVRAS_TEMA[t])) if temas else None
    return tema, [r for r in REGRAS if r["tema"] == tema]

def comparar(textos, regras):
    """Situação do tema:
       ja_existe      -> há tutorial próprio e nenhuma regra faltando: só levar para a tela do app
       falta_escrever -> há regra oficial, mas não há tutorial próprio: a IA rascunha
       falta_decidir  -> a resposta depende de uma regra que a YouShop não definiu: vai para a área dona"""
    centro = embed(" ".join(textos))
    tut, nota = max(((t, cos(centro, embed(d))) for t, d in TUTORIAIS.items()), key=lambda x: x[1])
    proprio = tut != "Guia do app YouShop Creators" and nota >= 0.30
    faltas = [r for r in regras if r.get("falta")]
    completas = [r for r in regras if not r.get("falta")]
    if proprio and not faltas:
        return "ja_existe", tut, nota, faltas
    if completas and not proprio:
        return "falta_escrever", tut, nota, faltas
    if faltas:
        return "falta_decidir", tut, nota, faltas
    return "ja_existe" if proprio else "falta_decidir", tut, nota, faltas

# ------------------------------------------------------------- 6. RASCUNHAR
ESQUEMA = {
    "type": "object",
    "properties": {
        "titulo": {"type": "string"},
        "passos": {"type": "array", "items": {"type": "object", "properties": {
            "texto": {"type": "string"}, "regra": {"type": "string"}},
            "required": ["texto", "regra"], "additionalProperties": False}},
        "precisa_confirmar": {"type": "array", "items": {"type": "string"}},
        "tela_do_app": {"type": "string"},
    },
    "required": ["titulo", "passos", "precisa_confirmar", "tela_do_app"],
    "additionalProperties": False,
}

def rascunhar_com_claude(duvidas, regras):
    import anthropic  # pip install anthropic
    cliente = anthropic.Anthropic()
    prompt = (
        "Você escreve tutoriais curtos da Central de Ajuda da YouShop para creators iniciantes.\n"
        "Use SOMENTE as regras oficiais abaixo. Cada passo cita o id da regra usada.\n"
        "Se a dúvida pedir algo que nenhuma regra responde, NÃO invente: coloque em precisa_confirmar.\n\n"
        f"Dúvidas (anonimizadas):\n{json.dumps(duvidas, ensure_ascii=False, indent=1)}\n\n"
        f"Regras oficiais:\n{json.dumps(regras, ensure_ascii=False, indent=1)}"
    )
    resp = cliente.messages.create(
        model="claude-sonnet-5-5", max_tokens=16000,
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ESQUEMA}},
        messages=[{"role": "user", "content": prompt}],
    )
    if resp.stop_reason == "refusal":
        raise RuntimeError("O modelo recusou o pedido")
    return json.loads(next(b.text for b in resp.content if b.type == "text"))

def rascunhar_demo(duvidas, regras):
    """Mesmo formato de saída do Claude, montado direto das regras (para rodar sem chave)."""
    return {
        "titulo": "Por que não consigo sacar meu saldo?",
        "passos": [{"texto": r["texto"], "regra": r["id"]} for r in regras if not r.get("falta")],
        "precisa_confirmar": [f'{r["falta"]} -> {r["area"]}' for r in regras if r.get("falta")],
        "tela_do_app": "Carteira > botão Sacar (quando estiver desativado)",
    }

# ------------------------------------------------------------- 7. SQL
SQL = """
CREATE TABLE mensagem (id INTEGER PRIMARY KEY, canal TEXT, data TEXT, texto_anonimo TEXT, tema_id INTEGER);
CREATE TABLE tema (id INTEGER PRIMARY KEY, nome TEXT, qtd INTEGER, situacao TEXT, tutorial_proximo TEXT);
CREATE TABLE rascunho (id INTEGER PRIMARY KEY, tema_id INTEGER, json TEXT, status TEXT, aprovado_por TEXT);
"""
# Em produção (PostgreSQL + pgvector) a mensagem também guarda o vetor:
#   ALTER TABLE mensagem ADD COLUMN vetor vector(1024);
#   SELECT id FROM mensagem ORDER BY vetor <=> :vetor_nova LIMIT 10;   -- vizinhos mais parecidos

def main():
    usar_claude = "--claude" in sys.argv
    db = sqlite3.connect(":memory:"); db.executescript(SQL)

    print("== 1-2. Entrada anonimizada ==")
    limpas = [(c, d, anonimizar(t)) for c, d, t in MENSAGENS]
    for (c, d, t), (_, _, l) in zip(MENSAGENS, limpas):
        if t != l:
            print(f"  [{c}] {l}")
    print(f"  {len(limpas)} mensagens, {sum(t != l for (_,_,t),(_,_,l) in zip(MENSAGENS, limpas))} tinham dado pessoal\n")

    print("== 3-4. Embeddings e agrupamento ==")
    vetores = [embed(l) for _, _, l in limpas]
    grupos = sorted(agrupar(vetores), key=len, reverse=True)
    print(f"  {len(vetores)} vetores -> {len(grupos)} temas")

    print("\n== 5. Comparação com a Central ==")
    alvo = None
    for gid, g in enumerate(grupos, 1):
        textos = [limpas[i][2] for i in g]
        tema, regras = regras_do_tema(textos)
        situacao, tut, nota, faltas = comparar(textos, regras)
        if not regras and situacao != "ja_existe":
            situacao = "falta_decidir"
        nome = tema or "outro"
        db.execute("INSERT INTO tema VALUES (?,?,?,?,?)", (gid, nome, len(g), situacao, tut))
        for i in g:
            db.execute("INSERT INTO mensagem (canal,data,texto_anonimo,tema_id) VALUES (?,?,?,?)", (*limpas[i], gid))
        perto = f"'{tut}' ({nota:.2f})" if nota >= 0.1 else "nenhum tutorial parecido"
        print(f"  tema {gid}: {nome:<10} {len(g)} msg  -> {situacao:<15} mais perto: {perto}")
        if nome == "saque" and alvo is None:
            alvo = (gid, textos, regras)

    print("\n== 6. Rascunho do tema mais repetido sem tutorial (saque) ==")
    gid, textos, regras = alvo
    rasc = rascunhar_com_claude(textos, regras) if usar_claude else rascunhar_demo(textos, regras)
    print(json.dumps(rasc, ensure_ascii=False, indent=2))
    db.execute("INSERT INTO rascunho (tema_id,json,status) VALUES (?,?,?)", (gid, json.dumps(rasc, ensure_ascii=False), "aguardando_aprovacao"))

    print("\n== 7. Aprovação humana ==")
    db.execute("UPDATE rascunho SET status='aprovado', aprovado_por='suporte' WHERE tema_id=?", (gid,))
    db.execute("UPDATE rascunho SET status='publicado' WHERE tema_id=? AND status='aprovado'", (gid,))
    for linha in db.execute("SELECT r.id, t.nome, r.status, r.aprovado_por FROM rascunho r JOIN tema t ON t.id=r.tema_id"):
        print("  rascunho", linha)

    print("\n== 8. Publicação ==")
    print(f"  Central de Ajuda: '{rasc['titulo']}'")
    print(f"  App: {rasc['tela_do_app']}")

if __name__ == "__main__":
    main()
