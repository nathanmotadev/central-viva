# CLAUDE.md

Contexto para quem (pessoa ou IA) for trabalhar neste repositório.

## O projeto

Central Viva é a entrega de Nathan Mota de Barros (2º semestre, Fatec São Paulo) para o Desafio de Inovação do Programa de Estágio YouShop 2027. Idioma do projeto: português.

**Problema:** a Central de Ajuda da YouShop quase não fala com o creator. São 8 de 110 tutoriais para creators, e nenhuma das 10 dúvidas comuns de um creator novo tem tutorial próprio. Desde out/2026, 8 de 12 reclamações no Reclame Aqui vêm de creators, e 7 de 8 tentaram outro canal antes, sem resposta.

**Solução:** uma IA que agrupa as dúvidas repetidas, verifica se já existe tutorial e separa dois tipos de lacuna:
- **falta escrever:** a regra oficial existe; a IA rascunha o tutorial citando a regra.
- **falta decidir:** a regra não existe; a IA não rascunha e leva a pergunta para a área dona (Financeiro, Comercial, Produto).

Uma pessoa do time aprova o rascunho, e o tutorial aparece na Central de Ajuda e na tela do app em que a dúvida nasce.

## Arquitetura

- Python.
- Modelo Claude por API (biblioteca `anthropic`), com saída em JSON com esquema fixo.
- Embeddings + PostgreSQL com pgvector para achar dúvidas parecidas.
- SQL para contar repetições por tema e guardar cada regra com a fonte.
- Tela web simples de aprovação; publicação na Central e no app.

## Estrutura

- `index.html`: site do projeto no GitHub Pages (publicado da raiz da branch `main`). Não mover nem renomear; ele usa imagens de `docs/img/`.
- `agente/central_viva_agente.py`: pipeline em 8 etapas (entrada, anonimizar, embeddings, agrupar, comparar, rascunhar, aprovar, publicar). Sem argumentos roda em modo demonstração (sem internet, sem chave, SQLite em memória). Com `--claude` chama a API usando `ANTHROPIC_API_KEY` do ambiente.
- `agente/saida_demo.txt`: saída esperada do modo demonstração. Se mudar o agente, rode de novo e atualize.
- `prototipos/`: páginas HTML autônomas, também servidas pelo Pages em `https://nathanmotadev.github.io/central-viva/prototipos/`.
- `docs/evidencias.md`: dados e fontes públicas, coletados em 28 e 29/11/2026.
- `docs/img/`: imagens do README e do site. Renomear uma imagem quebra o `index.html`.

Testar: `cd agente && python central_viva_agente.py` e comparar com `saida_demo.txt`.

## Regras do projeto

- **Não comparar a YouShop com outras marcas ou concorrentes.** Usar só dados e regras da própria YouShop.
- **Marcar todo número estimado como [palpite].** Fato só com fonte pública e data.
- **Nada de chaves de API, senhas ou dados pessoais** no repositório. Reclamações aparecem resumidas e sem nomes. As mensagens de WhatsApp e e-mail do agente são inventadas para testar a anonimização.
- **A IA nunca publica sem aprovação humana.** Lacuna "falta decidir" nunca vira rascunho. Números e regras vêm do sistema, nunca do modelo.
- Anonimizar antes de qualquer chamada de IA (LGPD).
- Escrever em português simples, frases completas.
- O deck/slides não entra no repositório (o Nathan anexa em outro lugar).
- Não incluir viabilidade financeira (custos, economia, ponto de equilíbrio) no repositório nem no site.
- Ordem do README: sobre o projeto, links, problema, solução, demonstração, como rodar, arquitetura, estrutura, métricas, plano em 3 etapas, ética, riscos, fontes e palpites.
