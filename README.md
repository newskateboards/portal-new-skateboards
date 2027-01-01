# Portal New Skateboards — versão GitHub Pages

Migração aprovada pelo Marcos em 29/12/2026: mesma estrutura/visual/conteúdo do
Portal atual, mas hospedado no GitHub Pages (grátis) para o Jarvis publicar
atualizações sozinho, sem o Marcos precisar sincronizar nada.

Site estático puro (HTML/CSS/JS, sem build). Rotas por hash, iguais às atuais:
`#inicio #pistas #noticias #eventos #lojas #guia #videos #contato #noticia/<id>`
e busca `#pistas?q=&uf=SP&tipo=Bowl`.

## Estrutura

- `index.html` — SEO (title/description/OG/JSON-LD Organization+WebSite+FAQPage), conteúdo sem-JS
- `styles.css` / `app.js` — visual navy `#0f1e3f`, amarelo `#f5c400`, Archivo/Archivo Black
- `i18n.js` — seletor de idioma PT/ES/EN (ver seção abaixo)
- `data/noticias.json` — arquivo de notícias (acumula, mais nova primeiro, antigas nunca apagadas)
- `data/pistas.json` — 1.766 pistas / 791 cidades / 27 estados (31/12/2026)
- `data/lojas.json` — 11 lojas com link oficial
- `data/eventos.json` — calendário confirmado
- `assets/` — logo real, mascote, fotos
- `scripts/adicionar-noticia.py` — acrescenta notícia nova com dedupe
- `scripts/gerar-sitemap.py` — regenera `sitemap.xml`
- `robots.txt`, `sitemap.xml`, `.nojekyll`

## Publicação no GitHub Pages (passo único, depende do Marcos)

1. Marcos cria/autoriza uma conta gratuita no GitHub (ele digita a senha; nunca no chat).
2. Criar repositório público, ex.: `portal-new-skateboards`.
3. Nesta pasta: `git init && git add -A && git commit -m "Portal New Skateboards"`,
   conectar o remoto e `git push -u origin main`.
4. No GitHub: Settings → Pages → Source: branch `main`, pasta `/ (root)`.
5. Endereço final: `https://<usuario>.github.io/portal-new-skateboards/`.
6. Trocar canonical/og:url/JSON-LD em `index.html`, base do `sitemap.xml` e
   `robots.txt` para esse endereço (procurar `TODO publicação`).
7. Apontar o link curto `tinyurl.com/portalnewskate` para o endereço novo
   (as bios já usam o tinyurl, então nada muda nas redes).
8. Quando houver grana: registrar `portalnewskate.com.br` (R$40/ano no
   Registro.br, checado 29/12/2026) e ligar como domínio customizado no Pages
   (arquivo `CNAME` + DNS), sem mudar o site.

## Atualização horária de notícias (Jarvis, sozinho)

Na rotina de hora em hora, em vez de sincronizar com o Marcos:

1. Apurar notícias reais e recentes de skate brasileiro em fontes confiáveis
   (ge/globo, CBSk, Olympics, World Skate, SLS, STU, UOL, Terra, Gazeta
   Esportiva, Lance, CNN Brasil, Agência Brasil, gov.br/prefeituras).
   Nunca rede social nem agregador. Sem notícia nova de verdade = não publica
   nada (silêncio, sem filler).
2. Escrever matéria própria (título, resumo 2–3 frases, corpo 4–6 parágrafos,
   só fatos da fonte) num JSON temporário e rodar:
   `python3 scripts/adicionar-noticia.py noticia-nova.json`
   O script faz dedupe por URL normalizada e por mesma história, mantém as
   antigas e aplica o teto de 120 matérias. Exit 2 = duplicada, nada muda.
   ORDEM (bug corrigido 30/12): o script grava `addedAt` (instante de entrada
   no Portal) e a lista ordena por ele — notícia nova fica sempre no topo,
   mesmo se a fonte publicou dias antes (`publishedAt`/`publishedLabel` são a
   data da FONTE e não mandam nem na ordem nem na data exibida no card).
   O front busca `noticias.json` com `cache:'no-cache'` (revalida ETag).
3. Foto REAL OBRIGATÓRIA e ÚNICA por matéria (Marcos 30/12: notícia de
   portal usa foto real — capa tipográfica/editorial PROIBIDA, personagem
   em capa de notícia também não). Foto do assunto/local/modalidade da
   matéria, da fonte oficial/imprensa (og:image, prefeitura, organizador),
   baixada para `assets/news/`, conferida visualmente (nada de foto de
   outro esporte/assunto — ex.: vôlei ou BMX em matéria de skate) e
   `imageCredit` completo (fotógrafo/fonte). Sem foto real utilizável, a
   notícia NÃO publica: espera até achar foto. Qualidade acima de
   quantidade. O `adicionar-noticia.py` rejeita imageUrl
   vazio/inexistente/genérico/repetido (caminho e conteúdo) e crédito
   vazio/genérico/de capa editorial. O front não tem fallback tipográfico.
   DATA EXIBIDA = entrada no Portal (`addedAt`, "Hoje/Ontem, …"), nunca a
   data da fonte; `publishedLabel` só aparece dentro da matéria como
   "publicada na fonte em …".
4. `python3 scripts/gerar-sitemap.py https://<usuario>.github.io/portal-new-skateboards`
5. Publicar: `git add -A && git commit -m "Notícia: <título>" && git push`.
   O GitHub Pages atualiza sozinho em ~1 minuto. Nenhuma ação do Marcos.
6. Avisar o Marcos só quando entrar notícia nova de verdade (regra atual),
   sem pedir sincronização.

## Idiomas PT / ES / EN (seletor no topo, 29/12/2026)

- Botões 🇧🇷 PT | 🇪🇸 ES | 🇺🇸 EN no topo (desktop e mobile, e nas páginas
  geradas de pistas/eventos). Padrão PT, sem redirect por IP; a escolha fica
  no `localStorage` (`portal-lang`) e vale ao navegar. `?lang=es|en|pt`
  também funciona para compartilhar link já no idioma.
- Como traduz: `i18n.js` tem dicionário de texto PT exato → ES/EN + padrões
  regex para frases com nome/cidade/número interpolados. Traduz navegação,
  títulos, botões, formulários (#envie, #anuncie, cadastro de pista/foto,
  contato), guia, lojas, eventos (UI), rodapé, sucesso/erro e o template das
  páginas geradas (ficha, FAQ, breadcrumbs). Conteúdo novo que o `app.js`
  renderiza é traduzido na hora (MutationObserver).
- O que fica em PT de propósito: título/resumo/corpo das notícias (com aviso
  discreto traduzido na página de notícias e na matéria), nota/descrição de
  evento, nome de pista/loja/cidade e endereço. **A rotina horária de
  notícias não muda nada**: continua publicando em PT em `data/noticias.json`
  do mesmo jeito; a interface em volta traduz sozinha.
- String nova de interface no `app.js`/geradores: adicionar a tradução em
  `i18n.js` (senão ela aparece em PT nos outros idiomas — nunca quebra).
- SEO: não há URL própria por idioma, então **sem hreflang** (hreflang falso
  prejudica). Canonical/sitemap seguem PT. Se um dia houver `/es/` e `/en/`
  de verdade, aí sim entra hreflang recíproco.

## Formulários (Contato e Cadastro de pista)

GitHub Pages é estático, sem backend. Hoje os formulários abrem o e-mail do
visitante (mailto) com os campos preenchidos — nenhum dado se perde em
silêncio, mas depende do visitante enviar. Melhorias futuras, com aprovação
do Marcos: endpoint gratuito de formulário (ex.: Formspree) ou GitHub Issues.
Não há e-mail/telefone publicados no portal; o destino do mailto está vazio
de propósito até o Marcos definir um e-mail público do Portal.

## Teste local

```
cd ~/workspace/portal-github && python3 -m http.server 8765
# abrir http://localhost:8765 e navegar pelas 8 abas + uma matéria
```

## Pendências de imagens (não recuperáveis nesta preparação)

- Fotos reais das 15 pistas em destaque + genéricas por tipo + hero: os binários
  vivem dentro do space atual e não foram exportáveis; créditos e URLs de
  crédito já estão em `data/pistas.json`. Até copiar os JPGs para
  `assets/parks/` e preencher o campo `photo` de cada pista, os cards mostram
  o mascote como foto ilustrativa identificada.
- Fotos das notícias antigas (12 matérias tinham foto da fonte): idem, os
  cards mostram foto ilustrativa; notícias novas já entram com foto em
  `assets/news/` pela rotina horária.

## Calendário de eventos (atualização semanal, Jarvis sozinho)

Autorizado pelo Marcos em 29/12/2026. Rotina agendada semanal
(`portal-eventos-semanal`, segundas de manhã) apura eventos reais e futuros
de skate no Brasil e grandes internacionais em fontes oficiais (CBSk/Skate
Brasil, SLS, STU, World Skate, X Games, federações estaduais, prefeituras).
Só entra evento confirmado com fonte — nunca inventar data/local.

- Dados em `data/eventos.json`: `title, start, end` (ISO ou `null` = data a
  confirmar), `city, uf, place, category` (Street/Park/Vert/Festival/Curso),
  `note` curta em pt-BR, `sourceName, sourceUrl`.
- O front ordena por data, destaca o próximo evento com contagem regressiva,
  filtra por categoria e move passados para "Já rolou" automaticamente.
- A cada rodada: adicionar novos confirmados, corrigir/remover cancelados,
  rodar `python3 scripts/validar-eventos.py`, bump de cache se mexer em
  CSS/JS, `git add/commit/push` sozinho.
- Avisar o Marcos só quando entrar evento novo relevante (pt-BR curto:
  título + data + cidade). Sem novidade = silêncio.

## Páginas SEO de pistas (por pista/cidade/estado)

Autorizado pelo Marcos em 29/12/2026. Além da seção `#pistas`, cada pista tem
página própria indexável, gerada estaticamente de `data/pistas.json`:

- `/pistas/` índice · `/pistas/<uf>/` estado · `/pistas/<uf>/<cidade>/` cidade
- `/pistas/<uf>/<cidade>/<pista>/` pista (ficha, bairro, mapa, como chegar,
  pistas próximas, breadcrumbs + schema SportsActivityLocation/BreadcrumbList)
- Só dado existente entra; campo ausente é omitido. Foto ilustrativa é identificada.
- Enriquecimento OSM (29/12/2026, pedido do Marcos — página pobre não pode
  parecer vazia): `scripts/enriquecer-pistas-osm.py` casa cada pista com o
  OpenStreetMap (Overpass, casamento conservador por nome/proximidade; match
  duvidoso não entra) e grava em `data/pistas.json` coordenadas, bairro,
  superfície, iluminação, cobertura, acesso, entrada, horário, operador e
  ano quando a fonte tem (dados © OpenStreetMap, ODbL, crédito na página).
  Página com coordenada mostra mapa no ponto exato, schema com geo e pistas
  próximas com distância real em km; sem coordenada, mapa busca por nome.
- Cards da seção `#pistas` linkam para a página da pista (slug no `app.js`
  espelha o do gerador; sem colisão de slug dentro da mesma cidade).

Quando pista nova entrar em `data/pistas.json`, regenerar tudo:

```
python3 scripts/enriquecer-pistas-osm.py  # opcional: atualiza dados OSM (cache /tmp/osm-pistas)
python3 scripts/gerar-paginas-pistas.py   # recria pistas/ por completo (idempotente)
python3 scripts/gerar-sitemap.py          # home + todas as páginas de pistas
git add -A && git commit -m "Pistas: regenera páginas SEO" && git push
```

`sitemap.xml` lista só URLs canônicas reais (home + `/pistas/...`); rotas por
hash não entram porque fragmento não é indexável.

Guias de cidade pro Google (31/12/2026, aprovado pelo Marcos):
`scripts/gerar-paginas-cidades.py` gera `/onde-andar-de-skate/` +
`/onde-andar-de-skate/<uf>/<cidade>/` para capitais e cidades com 3+ pistas
(33 guias; as 241 cidades seguem cobertas por `/pistas/<uf>/<cidade>/`).
Guia = ranking transparente (destaque, foto real, ficha completa), recortes
por bairro/formato/iluminação, FAQ e schema, só com dado real do cadastro.
Menu Pistas ▾ tem "Onde andar por cidade". Regenerar junto das pistas:
`python3 scripts/gerar-paginas-cidades.py && python3 scripts/gerar-sitemap.py`.
Sitemap: 810 URLs (31/12/2026).
Páginas legais (31/12/2026, preparação AdSense): `/privacidade/` e
`/termos/` geradas por `scripts/gerar-paginas-legais.py`, linkadas no
rodapé de todas as páginas (navegacao.py + app.js). Sitemap: 812 URLs (antes da expansão de pistas).

### Coordenadas e fotos reais (29/12/2026, pedido do Marcos)

- 396/400 pistas com coordenada: 384 ponto exato e 12 ponto aproximado
  (`coordPrecision: "approx"` — centro da praça/parque/complexo, identificado
  como aproximado na ficha, no texto e no FAQ; nunca fingir precisão).
  Sem coordenada: São José dos Campos, Juiz de Fora e Vila Velha (entradas
  genéricas sem fonte que eleja a pista principal — candidatas já catalogadas
  separadamente) e Ji-Paraná (pista em obra, entrega prevista 2027).
- Foto real só com direito de uso claro: Wikimedia Commons (licença livre,
  crédito autor/licença/fonte na página), fonte oficial pública ou material
  próprio/comunidade autorizada. Nunca Google Imagens/Instagram/Facebook.
  42/400 com foto real (30/12/2026: +16 fotos reais de pistas de 13 capitais — AC, AP, AM, DF, GO, MT, MG, PB, PE, PI, RN, RO — de fonte oficial/imprensa com crédito; capitais ainda sem foto real: Vitória/ES, Campo Grande/MS, Boa Vista/RR, Palmas/TO); o resto é ilustrativa identificada.
- Fluxo comunidade: página de pista com foto ilustrativa tem chamada
  "Tem foto dessa pista?" → `/#pistas?foto=1&nome=...&cidade=...&ufpista=...`
  com formulário pré-preenchido (FormSubmit, anexo até 10 MB, checkbox de
  autorização + crédito). Foto recebida: conferir se é a pista, otimizar
  WebP, gravar em `assets/parks/`, atualizar `data/pistas.json`
  (`photoIllustrative: false`, `photoCredit`, `photoCreditUrl`) e regenerar.

## Transmissões ao vivo de eventos (embed oficial)

Aprovado pelo Marcos em 29/12/2026. **Regra de direito dura:** só embed
oficial do YouTube/Twitch do canal organizador (SLS, STU, CBSk, World Skate,
X Games, federação/prefeitura/organizador), com crédito do canal e link
"assistir no canal oficial". Nunca baixar, reupar, restream ou embutir
transmissão pirata/de terceiro. Na dúvida sobre ser oficial, não embute.

- `data/eventos.json`: cada evento tem `slug` e `live` (`null` em curso
  presencial) com `status` (`sem-transmissao`/`programada`/`ao-vivo`/
  `encerrada`), `platform` (`youtube`/`twitch`/`site-oficial`),
  `channelName` (crédito obrigatório), `channelUrl`, `watchUrl`, `embedId`
  (só YouTube/Twitch oficial), `startsAt`/`endsAt` ISO com fuso, `note`,
  `sourceUrl` da confirmação. `scripts/validar-eventos.py` impõe essas regras.
- Front (`app.js`): evento ao vivo (status `ao-vivo` ou dentro da janela
  programada com embed válido) ganha faixa "AO VIVO AGORA" na home e em
  `#eventos`, player 16:9 responsivo. Sem live: nenhum player; evento com
  transmissão programada mostra "transmissão oficial aqui no dia" na lista.
- Indicador AO VIVO no topo (`live-topo.js`, ideia do Marcos 29/12):
  pill no header da home e das páginas geradas (pistas/eventos), ao lado
  do seletor de idioma, lendo `data/eventos.json` a cada 5 min. Estados:
  apagado/cinza sem transmissão (clique → `/#eventos`, nunca botão morto);
  âmbar "HOJE · HH:MM" com live oficial programada em até 24h (clique →
  página do evento); vermelho pulsante com transmissão oficial rolando
  (clique → `/eventos/<slug>/#ao-vivo`, direto no player). Só acende com
  embed ou `watchUrl` oficial; respeita `prefers-reduced-motion`;
  PT/ES/EN (AO VIVO / EN VIVO / LIVE).
- Páginas SEO por evento: `python3 scripts/gerar-paginas-eventos.py` gera
  `/eventos/` + `/eventos/<slug>/` (ficha, onde assistir, FAQ, schema
  SportsEvent, pistas da cidade, outros eventos). Rodar junto do
  `gerar-sitemap.py` sempre que `eventos.json` mudar — inclusive na rotina
  semanal `portal-eventos-semanal`, que também deve apurar `live` dos
  eventos novos/próximos (só com fonte oficial).
- Rotina `portal-live-eventos` (diária de manhã, custo mínimo): lê
  `eventos.json`; sem evento hoje/amanhã nem live próxima, silêncio total.
  Em dia de evento, confere o canal oficial, atualiza `live`, valida, gera
  páginas/sitemap, push sozinho e avisa o Marcos quando live grande começar.
- Apuração 29/12/2026: só o Tampa Pro 2027 tem webcast oficial anunciado
  (Skatepark of Tampa, sáb/dom 12h ET) — `programada`, embed entra quando o
  canal divulgar. Rei do Disco, DIY World Tour (SP/Floripa), SLS Awards,
  Belco, World Skate Ostia/Roma e Mystic: transmissão oficial ainda não
  anunciada (`sem-transmissao`), a conferir perto da data.

## Página Sobre / Nossa história (/sobre/)

Criada em 29/12/2026 a pedido do Marcos: história real da New Skateboards
(nasceu em 2026; criador Marcos Rodrigues de Lima, São Paulo/SP;
andou de skate, machucou-se e parou, começou postando vídeos de manobras),
retrato do fundador (`assets/marcos-fundador.webp`), personagem, números,
missão e CTAs. Página estática indexável com schema AboutPage/Organization
(founder Marcos), link "Sobre" no menu e rodapé da home (`app.js`) e das
páginas geradas (geradores de pistas/eventos tratam `sobre` como `/sobre/`,
não hash). Strings traduzidas em `i18n.js` (ES/EN). Sitemap inclui `/sobre/`.

## Conteúdo: manobras, guia, resultados, professores, tempo (29/12/2026)

Aprovado pelo Marcos ("consegue colocar tudo isso aí?"). Páginas estáticas
geradas por `scripts/gerar-paginas-conteudo.py` a partir de JSON em `data/`:

- `/manobras/` + `/manobras/<slug>/` — 162 tutoriais de `data/manobras.json`
  (78 em 29/12/2026; +84 em 31/12/2026 a pedido do Marcos, com 2 categorias
  novas), organizados por categoria (Base e flatground 50, Grinds e slides 30,
  Transição/bowl/vert 38, Street e obstáculos 22, Freestyle e old school 12,
  Longboard e downhill 10) e nível, com busca no
  índice: pré-requisitos linkados, base, passo a passo, erros comuns, treino,
  segurança, FAQ, schema HowTo/FAQ. Texto próprio; sem vídeo de terceiro
  (só embed oficial se um dia entrar). Manobra nova = item no JSON com
  `categoria` + rodar o gerador e o sitemap.
- `/guia-montar-skate/` — guia completo de montagem (shape por idade/pé,
  truck, rodas, rolamentos, lixa, faixas de preço em R$ com ressalva,
  checklist, FAQ). O `#guia` da home continua existindo e aponta pra cá.
- `/resultados/` + `/resultados/<slug>/` — pódios de `data/resultados.json`,
  só resultado confirmado com `fonteNome`/`fonteUrl` oficial. **Rotina:**
  depois de campeonato grande (SLS, STU, Mundial, Tampa, X Games), a rotina
  de eventos/notícias deve apurar o pódio na fonte oficial, acrescentar em
  `data/resultados.json` (mais recente primeiro, sem duplicar slug) e rodar
  `python3 scripts/gerar-paginas-conteudo.py && python3 scripts/gerar-sitemap.py`
  antes do push. Nunca inventar pódio/nota; sem nota oficial, omitir `nota`.
- Navegação (reorganizada 29/12, menu tinha 13 itens): topo com **7 itens**
  — Início, Notícias, **Pistas ▾** (Mapa das pistas, Pistas por cidade,
  Cadastrar pista ou foto), **Eventos ▾** (Calendário e ao vivo, Resultados),
  **Aprenda ▾** (Manobras, Como montar seu skate, Professores, Guia do
  Portal), **Lojas ▾** (Onde comprar, Anuncie no Portal) e Envie sua manobra.
  Vídeos/Sobre/Contato ficam no rodapé agrupado (Portal/Explore/Participe).
  Fonte única: `scripts/navegacao.py` (geradores) espelhada em `app.js`
  (home); interação em `navegacao.js` (dropdown desktop, acordeão mobile,
  aria-expanded/Escape). Não voltar Professores pra só rodapé nem recriar
  lista longa no topo.
- `/professores/` — professores/escolinhas de `data/professores.json`
  (começou vazio, sem cadastro inventado). Cadastro real entra pelo
  formulário Anuncie (tipo professor/escolinha): conferir, acrescentar
  `{nome, cidade, uf, bairro, descricao, idades, niveis, contato}` e regenerar.
- Tempo no rolê: páginas de pista com coordenada mostram previsão hoje/amanhã
  (Open-Meteo, gratuito sem chave, crédito no bloco) via `tempo.js`, cache de
  1h no cliente; falha de rede remove o bloco sem quebrar a página.

Regenerar tudo após mexer nos JSON: `python3 scripts/gerar-paginas-conteudo.py
&& python3 scripts/gerar-paginas-pistas.py && python3 scripts/gerar-paginas-eventos.py
&& python3 scripts/gerar-sitemap.py`. Interface nova traduzida em `i18n.js`
(ES/EN); texto editorial longo segue em PT, como as notícias.

## Publicação (atualizado 30/12/2026)

Domínio oficial: https://portalnewskate.com.br (HTTPS forçado, CNAME no repo).
Deploy atual: GitHub Pages legacy (branch main, raiz). Em 30/12/2026 os builds
legacy travaram em fila (runs cancelados/pendentes desde ~15h); migração para
GitHub Actions preparada em `.github/workflows/pages.yml` (upload-pages-artifact
+ deploy-pages, rsync excluindo .git/.github/qc), mas o token gh desta máquina
só tem escopo `repo` — falta escopo `workflow` para publicar o arquivo do
workflow. Após `gh auth refresh -s workflow` (código no navegador), commitar o
workflow, mudar Pages build_type para `workflow` mantendo cname/https_enforced
e acompanhar o run até success. Até lá, não disparar builds em rajada.

Cabeçalho mosaico (31/12/2026, pedido do Marcos — "só faz se ficar bom"):
banner de 8 fotos reais de pistas do acervo (`assets/cabecalho-mosaico.webp`,
gerado por `scripts/gerar-mosaico-cabecalho.py`) sob véu azul translúcido da
identidade, no cabeçalho global via `styles.css` (`.topo`), mantendo data,
logo, AO VIVO, idiomas, redes e menu de 7 itens; nav segue sólida ao rolar.
Crédito das fotos no rodapé (`.rodape::after`). QC com screenshot desktop +
mobile antes do push. Logo do cabeçalho é transparente, direto sobre o
mosaico, sem retângulo/placa (Marcos rejeitou a placa em 31/12):
`assets/logo-transparente.webp` gerado por
`scripts/gerar-logo-transparente.py` do logo real (remove só o fundo navy,
sem deformar/recolorir); `logo-new.jpg` segue só em og:image/favicon/contato.

Expansão total de pistas (31/12/2026, pedido do Marcos — "todas as pistas
que achar, todas mesmo", meta passar das 1.535 da Central do Skate sem
copiar base de concorrente): `scripts/importar-pistas-osm.py` importou
1.216 pistas novas do OpenStreetMap (sport=skateboard, ODbL) com cidade/UF
por ponto-em-polígono na malha municipal do IBGE e bairro OSM <1,5 km;
descartes registrados (access=private, superfície não-pista, duplicatas
<100 m/<50 m, já catalogadas). Nome ausente/genérico vira nome descritivo
do Portal com bairro/cidade, dito na nota — nunca nome oficial fingido.
Foto ilustrativa identificada do pool; foto real segue 42 (fluxo
comunidade). Resultado: **1.766 pistas / 791 cidades / 27 estados**,
guias de cidade 33→123, sitemap 812→2.594 URLs. Fontes complementares
(prefeitura/imprensa) entram em levas seguintes com sourceUrl por pista.
Leva 2 (31/12/2026): +150 pistas de fontes públicas prefeitura/imprensa/
federação (pesquisa regional Sul+Sudeste 65, Nordeste 60, Norte+Centro-Oeste
44 candidatas em ~/workspace/portal-pistas-expansao/), cada uma com
sourceName/sourceUrl gravados; 18 candidatas que eram a mesma pista física
de entrada OSM genérica enriqueceram a existente (nome real + fonte) sem
duplicar; 1 fora por entrega não confirmada (Picos/PI CEU). Total:
**1.766 pistas / 791 cidades / 27 estados**.

Lojas e profissionais (31/12/2026, Marcos: "varredura, máximo que encontrar"):
lojas 11→648 (235 cidades/27 UFs + 36 online) e professores 0→217, em 3 levas
de pesquisa em fontes públicas próprias (site oficial/Instagram público/
prefeitura/imprensa), sem inventar e sem copiar base da Central do Skate
(520 lojas/216 profissionais — passamos nos dois). Cada ficha tem sourceUrl;
contato de professor só comercial público. Páginas /lojas/ + /lojas/<uf>/ +
/lojas/<uf>/<cidade>/ por scripts/gerar-paginas-lojas.py; #lojas da home com
busca/filtro UF; /professores/ agrupado por UF com fonte na ficha.
Pesquisa bruta em ~/workspace/portal-lojas-prof-expansao/ (mesclar.py).
Regenerar: gerar-paginas-lojas.py + gerar-paginas-conteudo.py + gerar-sitemap.py.
Sitemap: 3.179 URLs (31/12/2026, após tutoriais 78→162).

Recursos adaptados dos concorrentes (31/12/2026, Marcos: varredura em todos
os portais, implantar só o relevante): `scripts/gerar-paginas-recursos.py`
gera /atletas/ (38 perfis c/ fonte, data/atletas.json), /rankings/ (WSR/
CBSk/SLS/STU/LA28 c/ links oficiais), /carreira/ (calculadora de categoria
CBSk, filiação, Bolsa Atleta, declarações), /historia-do-skate/,
/modalidades/, /glossario/ (28 termos), /escolas-de-skate/ (196 escolas/
projetos filtrados dos professores), /cupons/ (captura opt-in, sem cupom
falso), /organize-seu-evento/ (B2B) e /midia-kit/ (segmentado, sem preço).
Menu segue 7 itens (submenus Eventos/Aprenda/Lojas) + rodapé; i18n do menu.
Regenerar: gerar-paginas-recursos.py + gerar-sitemap.py. Sitemap: 3.227 URLs.
Descartado/proposta: app/check-in/desafios, classificados, curso próprio,
revista, loja com estoque, cobertura internacional, podcast próprio,
entrevistas (só com resposta real), avaliações da comunidade (moderação).

SEO profundo (31/12/2026, Marcos: "varredura profunda, máximo de SEO"):
- Notícias indexáveis: `scripts/gerar-paginas-noticias.py` gera /noticias/ +
  /noticias/<slug>-<id>/ (NewsArticle, foto real c/ crédito, fonte,
  relacionadas). Home linka direto pra página; rota hash antiga segue viva.
  ROTINA HORÁRIA: depois de adicionar notícia, rodar também
  `python3 scripts/gerar-paginas-noticias.py` antes do sitemap/push.
- Feed RSS (01/01/2027, divulgação em agregadores): `feed.xml` na raiz
  (https://portalnewskate.com.br/feed.xml), gerado por
  `scripts/gerar-feed.py` a partir de `data/noticias.json` — 50 notícias
  mais recentes, título/link canônico/data de entrada/descrição 300+
  caracteres/autor/categoria/imagem (media:content + enclosure) e corpo
  completo. `gerar-paginas-noticias.py` chama o gerador do feed ao final,
  então a rotina horária mantém o RSS atualizado sozinha. Link
  `rel="alternate"` no head (index, template `cabecalho` e
  `otimizar-seo.py`, que espalha pras demais páginas no próximo sitemap).
- Fluidez (01/01/2027): a home baixa só `data/home.json` (gerado por
  `scripts/gerar-home.py`, chamado no fim do gerar-paginas-noticias.py —
  conferir que home.json entrou no commit da rotina) em vez das bases
  completas; cada seção do app.js baixa só a sua base; i18n.js/live-topo
  entram no tempo ocioso na home (ES/EN salvo carrega na hora).
  Listagens paginadas: /noticias/ 24/página (+ /noticias/pagina/N/) e
  /manobras/ 36/página (+ /manobras/pagina/N/), busca de manobra baixa
  data/manobras.json só ao digitar. URLs de matéria/manobra intactas.
- Guias perenes: `scripts/gerar-paginas-guias-seo.py` gera
  /melhores-pistas-de-skate-do-brasil/ + /melhores-pistas/<uf>/ (27),
  /skate-para-iniciantes/, /quanto-custa-montar-um-skate/,
  /equipamentos-de-protecao-para-skate/, /qual-tamanho-de-skate-escolher/.
- `scripts/otimizar-seo.py` (chamado pelo gerar-sitemap.py): manifest
  (manifest.webmanifest + ícones 192/512/180), og:image absoluto+alt,
  twitter title/desc/image, robots max-image-preview, dimensões reais em
  toda <img> (anti-CLS), lazy/decoding, skip-link. Idempotente.
- Sitemap virou índice: sitemap.xml → 8 sitemaps por seção com lastmod e
  image:image (2.723 imagens); varre todas as páginas reais do repo.
- Auditoria 31/12: 3.295 páginas, titles/descriptions 100% únicos,
  canonical/OG/Twitter/manifest/schema/GA4/GSC em todas, 0 link interno
  quebrado (41 corrigidos nas lojas sem pista na cidade), 0 órfã,
  schema Store nas lojas, NewsArticle nas 35 matérias. Sem hreflang
  (sem URL por idioma — hreflang falso prejudica, ver seção Idiomas).
