#!/usr/bin/env python3
"""Acrescenta UMA notícia nova ao arquivo do Portal, sem apagar as antigas
e sem duplicar história já publicada.

Uso (o Jarvis roda isto na rotina horária, depois de apurar a notícia):
  python3 scripts/adicionar-noticia.py noticia-nova.json

Formato de noticia-nova.json:
  {"title": "...", "summary": "2-3 frases", "body": "4-6 parágrafos separados por linha em branco",
   "category": "Campeonato|Pistas|Cena|Brasil no mundo", "sourceName": "ge.globo.com",
   "sourceUrl": "https://...", "publishedLabel": "29 de dezembro de 2026" ou null,
   "imageUrl": "assets/news/arquivo.jpg" ou null}

Regras (as mesmas do portal atual):
- Só notícia real e recente, de fonte confiável; nunca rede social/agregador.
- Texto próprio, só com fatos da fonte; nunca copiar o texto da fonte.
- Dedupe: URL normalizada (sem utm/fbclid/gclid/âncora/barra final) e título
  igual/parecido com matéria já publicada = não entra (exit 2, nada muda).
- Antigas NUNCA são apagadas; arquivo com teto de 120 matérias.
- Foto REAL OBRIGATÓRIA e ÚNICA (Marcos 30/12: notícia de portal usa foto
  real; capa tipográfica/editorial PROIBIDA): foto do assunto/local/
  modalidade da matéria, da fonte oficial/imprensa, baixada para
  assets/news/ com imageCredit completo (fotógrafo/fonte). Sem foto real
  utilizável, a notícia NÃO publica — espera até achar foto. Qualidade
  acima de quantidade. Este script REJEITA: imageUrl vazio, arquivo
  inexistente, hero genérico, imagem já usada por outra matéria, crédito
  vazio/genérico e crédito de capa editorial.
"""
import hashlib, json, re, sys, unicodedata
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
from urllib.parse import urlparse, parse_qsl, urlencode

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO = RAIZ / "data" / "noticias.json"
TETO = 120

def normalizar_url(u):
    p = urlparse(u or "")
    q = [(k, v) for k, v in parse_qsl(p.query)
         if not k.startswith("utm_") and k not in ("fbclid", "gclid")]
    return (p.netloc.lower().removeprefix("www.") + p.path.rstrip("/")
            + ("?" + urlencode(q) if q else "")).lower()

def normalizar_titulo(t):
    t = unicodedata.normalize("NFD", t or "")
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9 ]", "", t).split()

def mesma_historia(a, b):
    A, B = set(normalizar_titulo(a)), set(normalizar_titulo(b))
    return bool(A and B) and len(A & B) / min(len(A), len(B)) >= 0.8

def main():
    if len(sys.argv) != 2:
        print(__doc__); return 1
    nova = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for campo in ("title", "summary", "body", "category", "sourceName", "sourceUrl"):
        if not nova.get(campo):
            print(f"ERRO: campo obrigatório vazio: {campo}"); return 1
    arquivo = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    url = normalizar_url(nova["sourceUrl"])
    for antiga in arquivo:
        if normalizar_url(antiga.get("sourceUrl")) == url or mesma_historia(antiga.get("title"), nova["title"]):
            print(f"DUPLICADA: história já publicada (id {antiga.get('id')}: {antiga.get('title')}). Nada mudou.")
            return 2
    # Trava de imagem: única, existente, creditada — nunca genérica/repetida.
    img = (nova.get("imageUrl") or "").strip()
    if not img:
        print("ERRO: imageUrl vazio. Notícia só publica com foto real do "
              "assunto; sem foto utilizável, não publica. Nada mudou."); return 1
    if "hero-skatepark" in img or img.startswith("./blobs/"):
        print("ERRO: imagem genérica proibida. Nada mudou."); return 1
    if not (RAIZ / img).exists():
        print(f"ERRO: arquivo de imagem não existe: {img}. Nada mudou."); return 1
    if any((a.get("imageUrl") or "") == img for a in arquivo):
        print(f"ERRO: imagem já usada por outra matéria: {img}. Nada mudou."); return 1
    hash_nova = hashlib.md5((RAIZ / img).read_bytes()).hexdigest()
    for antiga in arquivo:
        caminho = RAIZ / (antiga.get("imageUrl") or "")
        if caminho.exists() and hashlib.md5(caminho.read_bytes()).hexdigest() == hash_nova:
            print(f"ERRO: mesma foto já usada na matéria id {antiga.get('id')}. Nada mudou."); return 1
    credito = (nova.get("imageCredit") or "").strip()
    if not credito or credito.lower().startswith("capa editorial") or credito == "Foto ilustrativa":
        print("ERRO: imageCredit precisa ser o crédito real da foto "
              "(fotógrafo/fonte). Capa editorial e crédito genérico são "
              "proibidos. Nada mudou."); return 1
    nova["id"] = max((n.get("id", 0) for n in arquivo), default=0) + 1
    nova.setdefault("publishedLabel", None)
    meses = {"janeiro":1,"fevereiro":2,"março":3,"abril":4,"maio":5,"junho":6,
             "julho":7,"agosto":8,"setembro":9,"outubro":10,"novembro":11,"dezembro":12}
    m = re.match(r"(\d+) de (\w+) de (\d+)", nova.get("publishedLabel") or "")
    if m and not nova.get("publishedAt"):
        nova["publishedAt"] = f"{m.group(3)}-{meses[m.group(2)]:02d}-{int(m.group(1)):02d}"
    # addedAt = instante em que a notícia ENTRA no Portal (não a data da fonte).
    # É ele que manda na ordem: notícia recém-publicada fica sempre no topo,
    # mesmo se a fonte publicou dias antes (bug 30/12: Glicerão, fonte de 28/12,
    # entrou em 7º lugar porque a ordem usava publishedAt).
    nova["addedAt"] = datetime.now(ZoneInfo("America/Sao_Paulo")).isoformat(timespec="seconds")
    arquivo = [nova] + arquivo
    arquivo.sort(key=lambda n: (n.get("addedAt") or n.get("publishedAt") or "", n.get("id", 0)), reverse=True)
    arquivo = arquivo[:TETO]
    ARQUIVO.write_text(json.dumps(arquivo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"OK: notícia id {nova['id']} acrescentada. Arquivo com {len(arquivo)} matérias (antigas preservadas).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
