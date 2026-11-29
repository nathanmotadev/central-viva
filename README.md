# Central Viva

**Uma Central de Ajuda que se escreve a partir das dúvidas dos creators.**

Projeto do Desafio de Inovação do Programa de Estágio YouShop 2027, por Nathan Mota de Barros (2º semestre, Fatec São Paulo).

A Central Viva é uma IA que encontra as dúvidas que os creators repetem e que ainda não têm tutorial. Ela rascunha o tutorial usando só regras oficiais da YouShop, uma pessoa do time aprova e o tutorial aparece no app, na tela em que a dúvida nasce. Quando a resposta depende de uma regra que ainda não existe, a IA não inventa: leva a pergunta para a área dona da regra.

![Prévia da apresentação](docs/img/deck-previa.png)

| | |
| --- | --- |
| 📄 Documento completo | [Central Viva: carências e solução](https://claude.ai/artifact/MPbQj3nzquqyKgjUfVBRzT) |
| 🎞️ Apresentação | [Deck](https://claude.ai/artifact/NZ5j3q7hSa4GvgVS6yNKtr) |
| 🧪 Protótipo do agente (passo a passo) | [online](https://claude.ai/artifact/1LvsWN7nuswoZhn9fkKvpw) · [arquivo](prototipos/central-viva-por-dentro.html) |
| 📱 Protótipo da experiência (time + app) | [online](https://claude.ai/artifact/LwsyJBfcxh4n76XKwFwPuQ) · [arquivo](prototipos/central-viva-app.html) |
| 🔎 Evidências e fontes | [docs/evidencias.md](docs/evidencias.md) |

---

## 1. O problema

O creator é quem leva a venda até o cliente: no próprio PDF do desafio, a compra passa pelo link dele. Mas quando ele tem dúvida sobre dinheiro, regras ou prazos, a Central de Ajuda não responde.

- **8 de 110** tutoriais da Central de Ajuda são para creators (7%).
- **0 de 10** dúvidas comuns de um creator novo têm tutorial próprio. Só duas têm resposta parcial, escondida no meio de guias longos.
- **8 de 12** reclamações no Reclame Aqui desde outubro de 2026 vêm de creators. Antes, quase todas eram de compradores.
- **7 de 8** dessas reclamações recentes tentaram outro canal antes e ficaram sem resposta.

O caminho se repete: a Central não responde, a dúvida vira chamado, o primeiro canal não dá conta e o creator vai reclamar em público. Um exemplo real (07/10/2026): um creator não conseguia sacar R$ 15. O saque mínimo é R$ 20, mas o app só desativa o botão, sem dizer o motivo.

Testando as 10 dúvidas, apareceram **dois tipos de lacuna**:

- **Falta escrever (5 de 10):** a regra existe, só está espalhada. Ex.: saque mínimo, prazo D+30 do cartão, conta bancária.
- **Falta decidir (5 de 10):** a regra não existe em lugar nenhum. Ex.: prazo para a marca aprovar a afiliação, comissão em caso de reembolso, regras de divulgação.

Nenhum tutorial resolve o segundo tipo, então a solução precisa separar os dois. Detalhes e links em [docs/evidencias.md](docs/evidencias.md).

## 2. A solução

```mermaid
flowchart LR
    A[WhatsApp, e-mail,<br/>Reclame Aqui,<br/>buscas sem resultado] --> B[Anonimizar<br/>nome, CPF, telefone]
    B --> C[Embeddings<br/>+ agrupar em temas]
    C --> D{Já existe<br/>tutorial?}
    D -- sim --> H[Levar para a<br/>tela do app]
    D -- falta escrever --> E[IA rascunha<br/>só com regras oficiais]
    D -- falta decidir --> F[Área dona da regra<br/>Financeiro, Comercial, Produto]
    E --> G[Pessoa do time<br/>aprova]
    F -.decide.-> E
    G --> H
    H --> I[Central de Ajuda<br/>+ tela do app]
```

1. **Escuta:** junta as dúvidas dos canais. Nome, CPF, telefone e e-mail saem antes de qualquer IA ver o texto.
2. **Agrupa:** "não consigo sacar R$ 15" e "qual o mínimo do saque?" viram o mesmo tema.
3. **Compara:** para cada tema, procura o tutorial que responde e classifica a lacuna.
4. **Rascunha:** escreve o tutorial usando só regras oficiais. Cada passo cita a regra de onde veio. O que não tem fonte fica em "precisa confirmar".
5. **Uma pessoa aprova:** sem aprovação, nada vai ao ar.
6. **Mostra na tela certa:** na Carteira, por exemplo, "faltam R$ 5 para o saque mínimo".
7. **Vigia mudanças:** quando sai versão nova do app, aponta os tutoriais que podem ter ficado velhos.

Para a afiliação sem prazo, a Central Viva mostra ao creator quanto tempo aquela marca costuma levar e lembra a marca dos pedidos parados, como a YouShop já faz com amostras (7 dias).

## 3. Arquitetura

| Parte | Tecnologia | Por quê |
| --- | --- | --- |
| Código | Python | Linguagem mais usada para IA, com bibliotecas prontas para cada etapa |
| Entender e escrever texto | Modelo Claude por API (biblioteca `anthropic`) | Agrupa, classifica a lacuna e rascunha com saída em JSON fixo |
| Dúvidas parecidas | Embeddings + PostgreSQL com pgvector | Acha dúvidas com o mesmo sentido, mesmo sem palavras em comum |
| Contagem e regras | SQL | Conta repetições por tema e por semana; guarda cada regra com a fonte |
| Aprovação | Tela web simples | O time lê, edita e aprova antes de publicar |
| Publicação | Central de Ajuda + tela do app | A resposta aparece onde a dúvida nasce |

Regra de ouro: **números e regras vêm sempre do sistema, nunca do modelo.** O modelo só entra onde é preciso entender ou escrever texto.

## 4. Como rodar o agente

O agente em [`agente/central_viva_agente.py`](agente/central_viva_agente.py) roda as 8 etapas de ponta a ponta com 15 mensagens: 10 resumos de reclamações reais do Reclame Aqui (sem nomes) e 5 mensagens de exemplo inventadas para testar a anonimização.

**Modo demonstração** (sem internet e sem chave, só Python 3.9+):

```bash
cd agente
python central_viva_agente.py
```

**Com o Claude escrevendo o rascunho:**

```bash
cd agente
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sua-chave"   # nunca coloque a chave no código
python central_viva_agente.py --claude
```

Saída do modo demonstração (completa em [`agente/saida_demo.txt`](agente/saida_demo.txt)):

```text
== 3-4. Embeddings e agrupamento ==
  15 vetores -> 7 temas

== 5. Comparação com a Central ==
  tema 1: saque      4 msg  -> falta_escrever  mais perto: 'Guia do app YouShop Creators' (0.43)
  tema 2: afiliacao  3 msg  -> falta_decidir   mais perto: 'Como se afiliar a uma marca da vitrine' (0.20)
  tema 3: link       3 msg  -> ja_existe       mais perto: 'Como criar meu link 2YOU' (0.83)
  tema 4: banco      2 msg  -> falta_decidir   mais perto: nenhum tutorial parecido
  ...

== 6. Rascunho do tema mais repetido sem tutorial (saque) ==
  "titulo": "Por que não consigo sacar meu saldo?"
  passos citando as regras R1 a R4; "precisa_confirmar": prazo da reserva -> Financeiro
```

No modo demonstração, os embeddings são calculados localmente e o banco é SQLite em memória. A lógica do pipeline é a mesma da produção, onde entram a API de embeddings e o PostgreSQL com pgvector (o SQL equivalente está comentado no código).

## 5. Como saber se funcionou

| Número | Hoje | Meta [palpite] |
| --- | --- | --- |
| Dúvidas comuns com tutorial próprio | 0 de 10 | 10 de 10 em 6 semanas |
| Chamados repetidos por tema, por mês | Não público | Metade em 3 meses |
| Tempo entre a dúvida se repetir e o tutorial ir ao ar | Sem prazo | Até 7 dias |
| Reclamações de creators no Reclame Aqui | 8 em out e nov/2026 | 0 a 1 por mês |

**Teste:** durante 1 mês, publicar os tutoriais para metade dos temas e comparar os chamados com a outra metade.

**Teste da IA antes de ligar:** a própria pesquisa é o gabarito. A IA precisa achar as 10 lacunas e classificar certo as 5 de cada tipo. Nenhuma frase sem fonte pode ir ao ar.

## 6. Viabilidade financeira

> Tudo marcado **[palpite]** precisa ser trocado pelos números internos da YouShop. O volume de chamados não é público.

- **IA:** menos de R$ 100 por mês em qualquer cenário. Preços oficiais da API (03/11/2026): Claude Haiku 5.5 a US$ 0,10 / 0,50 e Claude Sonnet 5.5 a US$ 2 / 10 por milhão de tokens. Classificar uma dúvida custa ~US$ 0,0001; um rascunho, ~US$ 0,08.
- **Construção [palpite]:** ~R$ 23.100 (20 h de suporte a R$ 35/h + 320 h de dev a R$ 70/h), em 3 etapas.
- **Revisão humana [palpite]:** ~15 min por rascunho, de R$ 175 a R$ 700 por mês.
- **Economia [palpite]:** 8 min por atendimento e corte de 25% das dúvidas.
- **Ponto de equilíbrio [palpite]:** ~2.000 dúvidas de creators por mês pagam o investimento em 12 meses.

| Etapa | Prazo | O que entrega | Custo [palpite] |
| --- | --- | --- | --- |
| 1 | Semanas 1 e 2 | Escrever à mão os 5 tutoriais "falta escrever" e levar os 5 "falta decidir" às áreas. Sem IA. | ~R$ 700 |
| 2 | Semanas 3 a 6 | IA agrupa as dúvidas e rascunha a partir dos chamados | ~R$ 5.600 |
| 3 | Semanas 7 a 12 | Resposta dentro do app, prazo por marca, aviso de tutorial velho | ~R$ 16.800 |

Se o volume for pequeno, só a Etapa 1 já reduz chamados e custa quase nada.

## 7. Ética e LGPD

- A IA só lê mensagens depois que nome, CPF, telefone e e-mail são removidos ([função `anonimizar`](agente/central_viva_agente.py)).
- As mensagens originais são apagadas depois de um prazo [palpite: 90 dias]; fica só o resumo sem dados pessoais.
- Nada é publicado sem uma pessoa aprovar, e toda regra publicada mostra a fonte.
- A IA não promete prazo nem valor que a regra oficial não garanta. Lacuna "falta decidir" nunca vira rascunho.
- A IA lembra a marca, mas não aprova nem recusa nenhum creator.
- O creator continua podendo falar com uma pessoa a qualquer momento.

## 8. Riscos de manutenção

- **O modelo muda ou encarece:** a IA é chamada num lugar só do código; antes de trocar, roda-se de novo o teste das 10 dúvidas.
- **Uma regra oficial muda:** cada tutorial guarda a fonte; quando a fonte muda, o tutorial volta para revisão.
- **Um conector quebra:** alerta quando um canal passa um dia sem mensagens.
- **Dependência de quem construiu:** código documentado, testes e uma pessoa do time como dona do sistema.

## Estrutura do repositório

```text
agente/
  central_viva_agente.py   pipeline completo (demonstração ou --claude)
  saida_demo.txt           saída do modo demonstração
  requirements.txt
prototipos/
  central-viva-por-dentro.html   cada etapa do agente, passo a passo
  central-viva-app.html          a tela do time e a tela do creator
docs/
  evidencias.md            dados, fontes e links
  img/                     prints
```

Para ver os protótipos, baixe o arquivo `.html` e abra no navegador, ou use os links online acima.

## Fontes e limites

Todos os dados são públicos (Central de Ajuda, site da YouShop, Reclame Aqui, lojas de app e o PDF do desafio), coletados entre 28 e 29/11/2026. Não houve entrevistas nem acesso a dados internos. As reclamações aparecem resumidas e sem nomes. As mensagens de WhatsApp e e-mail no agente são inventadas para o teste.
