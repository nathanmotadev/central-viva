<p align="center">
  <img src="docs/img/banner.jpg" alt="Central Viva: Desafio de Inovação, Estágio YouShop 2027" width="100%">
</p>

<p align="center">
  <a href="https://nathanmotadev.github.io/central-viva/"><img alt="Ver o site" src="https://img.shields.io/badge/▶_Ver_o_site-4FF0A0?style=for-the-badge&labelColor=0B1716&color=4FF0A0"></a>
  <a href="https://nathanmotadev.github.io/central-viva/prototipos/central-viva-por-dentro.html"><img alt="Abrir o protótipo" src="https://img.shields.io/badge/Abrir_o_protótipo-0A3A31?style=for-the-badge"></a>
  <a href="#-4-como-rodar-o-agente"><img alt="Rodar o agente" src="https://img.shields.io/badge/Rodar_o_agente-0A3A31?style=for-the-badge"></a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.9+-3E9F7E?logo=python&logoColor=white">
  <img alt="Claude API" src="https://img.shields.io/badge/IA-Claude_API-3E9F7E">
  <img alt="PostgreSQL + pgvector" src="https://img.shields.io/badge/PostgreSQL-pgvector-3E9F7E?logo=postgresql&logoColor=white">
  <img alt="GitHub Pages" src="https://img.shields.io/badge/site-GitHub_Pages-3E9F7E?logo=github&logoColor=white">
  <img alt="Desafio YouShop 2027" src="https://img.shields.io/badge/Desafio_de_Inovação-YouShop_2027-9BE22D?labelColor=0B1716">
</p>

<h3 align="center">Uma Central de Ajuda que se escreve a partir das dúvidas dos creators.</h3>

## 💡 Sobre este projeto

Este repositório foi feito para o **Desafio de Inovação do Programa de Estágio YouShop 2027**. O desafio pede uma carência real do negócio da YouShop e uma solução com inteligência artificial para ela.

Autor: **Nathan Mota de Barros**, estudante do 2º semestre na Fatec São Paulo.

A carência escolhida é o atendimento ao creator. A Central de Ajuda quase não responde às dúvidas de quem divulga os produtos, e essas dúvidas acabam virando chamados e reclamações públicas. A **Central Viva** é uma IA que encontra as dúvidas que os creators repetem e que ainda não têm tutorial. Ela rascunha o tutorial usando só regras oficiais da YouShop, uma pessoa do time aprova e o tutorial aparece no app, na tela em que a dúvida nasce. Quando a resposta depende de uma regra que ainda não existe, a IA não inventa: leva a pergunta para a área dona da regra.

| 📚 **8 de 110** | 🔍 **0 de 10** | 📣 **8 de 12** | ⏳ **7 de 8** |
| :---: | :---: | :---: | :---: |
| tutoriais da Central são para creators | dúvidas comuns têm tutorial próprio | reclamações no Reclame Aqui desde out/2026 vêm de creators | dessas reclamações não tiveram resposta no 1º canal |

Tudo aqui se baseia em dados públicos. Os números estimados estão marcados como **[palpite]**.

## 🔗 Links rápidos

| | |
| --- | --- |
| 🌐 Site do projeto | [nathanmotadev.github.io/central-viva](https://nathanmotadev.github.io/central-viva/) |
| 🧪 Protótipo do agente (passo a passo) | [abrir](https://nathanmotadev.github.io/central-viva/prototipos/central-viva-por-dentro.html) |
| 📱 Protótipo da experiência (time + app) | [abrir](https://nathanmotadev.github.io/central-viva/prototipos/central-viva-app.html) |
| 📄 Documento da solução | [Central Viva: carências e solução](https://claude.ai/artifact/MPbQj3nzquqyKgjUfVBRzT) |
| 🐍 Agente em Python | [agente/central_viva_agente.py](agente/central_viva_agente.py) |
| 🔎 Evidências e fontes | [docs/evidencias.md](docs/evidencias.md) |

## 📋 Sumário

1. [O problema](#-1-o-problema)
2. [A solução](#-2-a-solução)
3. [Demonstração](#-3-demonstração)
4. [Como rodar o agente](#-4-como-rodar-o-agente)
5. [Arquitetura](#-5-arquitetura)
6. [Estrutura do repositório](#-6-estrutura-do-repositório)
7. [Como saber se funcionou](#-7-como-saber-se-funcionou)
8. [Plano em 3 etapas](#-8-plano-em-3-etapas)
9. [Ética e LGPD](#-9-ética-e-lgpd)
10. [Riscos de manutenção](#-10-riscos-de-manutenção)
11. [Fontes, limites e palpites](#-11-fontes-limites-e-palpites)

## 🧭 1. O problema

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

## ✨ 2. A solução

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

## 💻 3. Demonstração

- **Site do projeto:** [nathanmotadev.github.io/central-viva](https://nathanmotadev.github.io/central-viva/). Resume o problema e a solução e leva aos protótipos.
- **O agente por dentro:** [abrir](https://nathanmotadev.github.io/central-viva/prototipos/central-viva-por-dentro.html). Mostra cada etapa do agente com dúvidas reais, clicável.
- **A experiência:** [abrir](https://nathanmotadev.github.io/central-viva/prototipos/central-viva-app.html). Mostra a tela do time que aprova o rascunho e a tela do creator no app.

<p align="center"><a href="https://nathanmotadev.github.io/central-viva/"><img src="docs/img/site-topo.jpg" alt="Abertura do site da Central Viva" width="90%"></a></p>

<p align="center"><a href="https://nathanmotadev.github.io/central-viva/#demo"><img src="docs/img/site-demo.jpg" alt="Demo interativa: o agente passo a passo" width="90%"></a></p>

Os protótipos são páginas HTML que abrem direto no navegador, sem instalar nada. O código delas está em [`prototipos/`](prototipos/).

## 🚀 4. Como rodar o agente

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

## 🧩 5. Arquitetura

| Parte | Tecnologia | Por quê |
| --- | --- | --- |
| Código | Python | Linguagem mais usada para IA, com bibliotecas prontas para cada etapa |
| Entender e escrever texto | Modelo Claude por API (biblioteca `anthropic`) | Agrupa, classifica a lacuna e rascunha com saída em JSON fixo |
| Dúvidas parecidas | Embeddings + PostgreSQL com pgvector | Acha dúvidas com o mesmo sentido, mesmo sem palavras em comum |
| Contagem e regras | SQL | Conta repetições por tema e por semana; guarda cada regra com a fonte |
| Aprovação | Tela web simples | O time lê, edita e aprova antes de publicar |
| Publicação | Central de Ajuda + tela do app | A resposta aparece onde a dúvida nasce |

Regra de ouro: **números e regras vêm sempre do sistema, nunca do modelo.** O modelo só entra onde é preciso entender ou escrever texto.

## 📁 6. Estrutura do repositório

```text
index.html                 site do projeto (GitHub Pages, publicado da raiz da main)
agente/
  central_viva_agente.py   pipeline completo (demonstração ou --claude)
  saida_demo.txt           saída esperada do modo demonstração
  requirements.txt
prototipos/
  central-viva-por-dentro.html   cada etapa do agente, passo a passo
  central-viva-app.html          a tela do time e a tela do creator
docs/
  evidencias.md            dados, fontes e links
  img/                     banner, prints do site e do app
CLAUDE.md                  contexto e regras para quem trabalhar no projeto
```

## 📈 7. Como saber se funcionou

| Número | Hoje | Meta [palpite] |
| --- | --- | --- |
| Dúvidas comuns com tutorial próprio | 0 de 10 | 10 de 10 em 6 semanas |
| Chamados repetidos por tema, por mês | Não público | Metade em 3 meses |
| Tempo entre a dúvida se repetir e o tutorial ir ao ar | Sem prazo | Até 7 dias |
| Reclamações de creators no Reclame Aqui | 8 em out e nov/2026 | 0 a 1 por mês |

**Teste:** durante 1 mês, publicar os tutoriais para metade dos temas e comparar os chamados com a outra metade.

**Teste da IA antes de ligar:** a própria pesquisa é o gabarito. A IA precisa achar as 10 lacunas e classificar certo as 5 de cada tipo. Nenhuma frase sem fonte pode ir ao ar.

## 📅 8. Plano em 3 etapas

| Etapa | Prazo | O que entrega |
| --- | --- | --- |
| 1 | Semanas 1 e 2 | Escrever à mão os 5 tutoriais "falta escrever" e levar os 5 "falta decidir" às áreas. Não precisa de IA. |
| 2 | Semanas 3 a 6 | A IA agrupa as dúvidas e rascunha os tutoriais a partir dos chamados. |
| 3 | Semanas 7 a 12 | A resposta aparece dentro do app, com o prazo por marca e o aviso de tutorial desatualizado. |

## 🔒 9. Ética e LGPD

- A IA só lê mensagens depois que nome, CPF, telefone e e-mail são removidos ([função `anonimizar`](agente/central_viva_agente.py)).
- As mensagens originais são apagadas depois de um prazo [palpite: 90 dias]; fica só o resumo sem dados pessoais.
- Nada é publicado sem uma pessoa aprovar, e toda regra publicada mostra a fonte.
- A IA não promete prazo nem valor que a regra oficial não garanta. Lacuna "falta decidir" nunca vira rascunho.
- A IA lembra a marca, mas não aprova nem recusa nenhum creator.
- O creator continua podendo falar com uma pessoa a qualquer momento.

## 🔧 10. Riscos de manutenção

- **O modelo muda ou encarece:** a IA é chamada num lugar só do código; antes de trocar, roda-se de novo o teste das 10 dúvidas.
- **Uma regra oficial muda:** cada tutorial guarda a fonte; quando a fonte muda, o tutorial volta para revisão.
- **Um conector quebra:** alerta quando um canal passa um dia sem mensagens.
- **Dependência de quem construiu:** código documentado, testes e uma pessoa do time como dona do sistema.

## 📚 11. Fontes, limites e palpites

Todos os dados são públicos (Central de Ajuda, site da YouShop, Reclame Aqui, lojas de app e o PDF do desafio), coletados entre 28 e 29/11/2026. Não houve entrevistas nem acesso a dados internos. As reclamações aparecem resumidas e sem nomes. As mensagens de WhatsApp e e-mail no agente são inventadas para o teste.

**Sobre os palpites:** todo número marcado **[palpite]** é estimativa minha, feita sem dados internos. Isso vale principalmente para as metas. Para virar conta exata, cada um precisa ser trocado pelo número real da YouShop, como o volume de chamados de creators por mês.

---

<p align="center"><sub>Feito por Nathan Mota de Barros para o Desafio de Inovação do Programa de Estágio YouShop 2027.</sub></p>
