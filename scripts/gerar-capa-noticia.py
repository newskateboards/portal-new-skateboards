#!/usr/bin/env python3
"""Gera capa editorial ÚNICA para notícia sem foto real utilizável da fonte.

Uso:
  python3 scripts/gerar-capa-noticia.py \
      --chamada-curta "SKATE NA GRADE" --categoria Cena \
      --tema "MACAPÁ · GLICERÃO 2027" --saida assets/news/noticia-93.jpg

Regras duras (correções 30/12, print do Marcos):
- A capa NÃO repete o título/headline da matéria. Ela traz só uma chamada
  curta (máx. 42 caracteres / 5 palavras), categoria e cidade/tema. O título
  completo já está no card logo abaixo da imagem.
- Canvas 1600x1000 (16:10, a proporção do card) com área segura de 110px em
  todos os lados: nenhum texto encosta na borda, então recortes
  mobile/desktop não cortam a chamada.
- SEM personagem (correção do Marcos 30/12 04:17: "nada a ver isso").
  Capa de notícia é jornalismo: foto real da fonte com crédito quando
  houver; sem foto, capa editorial limpa só com tipografia, categoria,
  cidade/tema e identidade visual discreta da New. Personagem fica nos
  vídeos, no Sobre e nas seções de apresentação — não em notícia.
- O front exibe capa editorial com object-fit:contain (classe .foto-capa),
  ou seja, a capa aparece INTEIRA em qualquer proporção de card/artigo.
- Chamada longa demais é REJEITADA (exit 1) em vez de encolher até ficar
  ilegível ou vazar da área segura. Quebra de linha é testada por largura
  real da fonte antes de desenhar.
Crédito no JSON: "Capa editorial New Skateboards".
"""
import argparse, hashlib, re, sys, unicodedata
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
NAVY, AMARELO, VERMELHO, AZUL, BRANCO = (15,30,63), (245,196,0), (216,38,44), (28,95,196), (255,255,255)
ACENTOS = [AMARELO, (240,110,0), (0,170,140), AZUL, VERMELHO]
W, H = 1600, 1000
MARGEM = 110
MAX_CHAMADA = 42
MAX_PALAVRAS = 5

def fonte(tamanho):
    for p in (Path.home()/".fonts/Anton-Regular.ttf",
              Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if p.exists():
            return ImageFont.truetype(str(p), tamanho)
    return ImageFont.load_default()

def normalizar(t):
    t = unicodedata.normalize("NFD", t or "")
    return re.sub(r"[^a-z0-9 ]", "", "".join(
        c for c in t if not unicodedata.combining(c)).lower()).split()

def quebrar(d, texto, f, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if d.textlength(teste, font=f) <= largura:
            atual = teste
        else:
            if not atual:
                return None
            linhas.append(atual); atual = palavra
    if atual:
        linhas.append(atual)
    return linhas

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chamada-curta", required=True,
                    help="chamada curta da capa (máx. 42 caracteres, 5 palavras); "
                         "NUNCA o título completo da matéria")
    ap.add_argument("--titulo", default="",
                    help="título da matéria (só valida que a chamada não "
                         "repete o headline; não é desenhado)")
    ap.add_argument("--categoria", default="Cena")
    ap.add_argument("--tema", default="", help="cidade · tema (linha pequena)")
    ap.add_argument("--chamada", default="", help="legado: vira --tema se --tema vazio")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    chamada = " ".join(a.chamada_curta.upper().split())
    tema = " ".join((a.tema or a.chamada).upper().split())
    if len(chamada) > MAX_CHAMADA or len(chamada.split()) > MAX_PALAVRAS:
        print(f"ERRO: chamada longa demais ({len(chamada)} caracteres, "
              f"{len(chamada.split())} palavras; máx. {MAX_CHAMADA}/{MAX_PALAVRAS}). "
              "Resuma para uma chamada de capa, não o título. Nada gerado.")
        return 1
    if a.titulo and normalizar(chamada) == normalizar(a.titulo):
        print("ERRO: a chamada repete o título da matéria. A capa traz chamada "
              "curta; o headline já está no card. Nada gerado.")
        return 1
    if len(tema) > 48:
        print(f"ERRO: tema longo demais ({len(tema)} caracteres; máx. 48). Nada gerado.")
        return 1

    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img, "RGBA")
    semente = int(hashlib.md5((chamada + tema).encode()).hexdigest(), 16)
    acento = ACENTOS[semente % len(ACENTOS)]
    for i in range(-2, 12):
        d.polygon([(i*260, H), (i*260+130, H), (i*260+500, 0), (i*260+370, 0)],
                  fill=(255,255,255,10))
    d.rectangle([0, H-22, W, H], fill=acento)
    d.rectangle([0, 0, 22, H], fill=VERMELHO)

    pers_w = 0

    x = MARGEM
    largura_texto = W - 2*MARGEM
    f_cat = fonte(40)
    rotulo = a.categoria.upper()
    tw = d.textlength(rotulo, font=f_cat)
    if tw + 56 > largura_texto:
        print("ERRO: categoria não cabe na área segura. Nada gerado."); return 1
    d.rounded_rectangle([x, MARGEM+60, x+tw+56, MARGEM+132], 36, fill=AMARELO)
    d.text((x+28, MARGEM+73), rotulo, font=f_cat, fill=NAVY)
    y = MARGEM + 178
    if tema:
        for tam in (46, 42, 38, 34):
            f_tema = fonte(tam)
            if d.textlength(tema, font=f_tema) <= largura_texto:
                break
        else:
            print("ERRO: tema não cabe na área segura. Nada gerado."); return 1
        d.text((x, y), tema, font=f_tema, fill=acento)
        y += tam + 34
    for tam in (150, 138, 126, 114, 102, 92):
        f = fonte(tam)
        linhas = quebrar(d, chamada, f, largura_texto)
        if linhas and len(linhas) <= 3 and y + len(linhas)*(tam+14) <= H - MARGEM - 90:
            break
    else:
        print("ERRO: chamada não cabe na área segura com leitura boa. "
              "Resuma mais. Nada gerado.")
        return 1
    for linha in linhas:
        d.text((x+6, y+6), linha, font=f, fill=VERMELHO)
        d.text((x, y), linha, font=f, fill=AMARELO, stroke_width=3, stroke_fill=AZUL)
        y += tam + 14
    d.rectangle([x, y+22, x+220, y+34], fill=acento)
    d.text((x, H - MARGEM - 52), "PORTAL NEW SKATEBOARDS", font=fonte(42), fill=BRANCO)

    saida = RAIZ / a.saida
    saida.parent.mkdir(parents=True, exist_ok=True)
    img.save(saida, quality=88, optimize=True)
    print(f"OK: capa editorial única em {a.saida} ({W}x{H}, chamada '{chamada}')")
    return 0

if __name__ == "__main__":
    sys.exit(main())
