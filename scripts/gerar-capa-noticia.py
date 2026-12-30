#!/usr/bin/env python3
"""Gera capa editorial ÚNICA para notícia sem foto real utilizável da fonte.

Uso:
  python3 scripts/gerar-capa-noticia.py --titulo "..." --categoria Cena \
      --chamada "MACAPÁ · INSCRIÇÕES 2027" --saida assets/news/noticia-93.jpg

Regra do Portal (bug 30/12, imagem genérica repetida): notícia NUNCA publica
com a foto genérica do hero nem com imagem de outra matéria. Sem foto real
da fonte (com crédito), a matéria ganha esta capa editorial própria — título,
categoria e chamada na identidade New, com o personagem. Crédito no JSON:
"Capa editorial New Skateboards".
"""
import argparse, hashlib, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
NAVY, AMARELO, VERMELHO, AZUL, BRANCO = (15,30,63), (245,196,0), (216,38,44), (28,95,196), (255,255,255)
ACENTOS = [AMARELO, VERMELHO, AZUL, (0,170,140), (240,110,0)]

def fonte(tamanho):
    for p in (Path.home()/".fonts/Anton-Regular.ttf",
              Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")):
        if p.exists():
            return ImageFont.truetype(str(p), tamanho)
    return ImageFont.load_default()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--categoria", default="Cena")
    ap.add_argument("--chamada", default="")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()

    W, H = 1200, 675
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img, "RGBA")
    acento = ACENTOS[int(hashlib.md5(a.titulo.encode()).hexdigest(), 16) % len(ACENTOS)]
    # faixas diagonais discretas + barra inferior na identidade
    for i in range(-2, 10):
        d.polygon([(i*220, H), (i*220+110, H), (i*220+420, 0), (i*220+310, 0)], fill=(255,255,255,10))
    d.rectangle([0, H-18, W, H], fill=acento)
    d.rectangle([0, 0, 18, H], fill=VERMELHO)

    # personagem à direita, base colada no rodapé
    pers = RAIZ / "assets/personagem-veredito.webp"
    if pers.exists():
        p = Image.open(pers).convert("RGBA")
        ph = 560; pw = int(p.width * ph / p.height)
        img.paste(p.resize((pw, ph)), (W-pw-30, H-ph), p.resize((pw, ph)))

    x = 64
    # selo categoria
    f_cat = fonte(34)
    rotulo = a.categoria.upper()
    tw = d.textlength(rotulo, font=f_cat)
    d.rounded_rectangle([x, 56, x+tw+44, 116], 30, fill=AMARELO)
    d.text((x+22, 68), rotulo, font=f_cat, fill=NAVY)
    # chamada (cidade/tema)
    y = 150
    if a.chamada:
        d.text((x, y), a.chamada.upper(), font=fonte(40), fill=acento)
        y += 64
    # título quebrado, tamanho ajustado ao espaço (sem invadir personagem)
    largura = 760
    for tam in (76, 68, 60, 52, 46):
        f = fonte(tam)
        linhas = []
        for parte in textwrap.wrap(a.titulo.upper(), width=22):
            linhas.append(parte)
        # quebra por largura real
        linhas, atual = [], ""
        for palavra in a.titulo.upper().split():
            teste = (atual + " " + palavra).strip()
            if d.textlength(teste, font=f) <= largura:
                atual = teste
            else:
                linhas.append(atual); atual = palavra
        if atual: linhas.append(atual)
        if len(linhas) * (tam+10) <= 380:
            break
    for linha in linhas:
        # identidade logo: amarelo, contorno azul, sombra vermelha
        d.text((x+5, y+5), linha, font=f, fill=VERMELHO)
        d.text((x, y), linha, font=f, fill=AMARELO, stroke_width=2, stroke_fill=AZUL)
        y += tam + 10
    d.text((x, H-78), "PORTAL NEW SKATEBOARDS", font=fonte(34), fill=BRANCO)

    saida = RAIZ / a.saida
    saida.parent.mkdir(parents=True, exist_ok=True)
    img.save(saida, quality=86, optimize=True)
    print(f"OK: capa editorial única em {a.saida}")

if __name__ == "__main__":
    main()
