#!/usr/bin/env python3
"""Mosaico do cabeçalho: 8 fotos reais de pistas do acervo do Portal.
Créditos exibidos no cabeçalho via CSS (.topo::after em styles.css):
Pablo Vaz/STU; Tiago Celestino (CC BY 2.0); Lucas Lopes/Semel–Prefeitura de
Goiânia; Manoel Barbosa/Secom–Prefeitura de Natal; Otávio Astor Vaz Costa
(CC BY-SA 4.0); Anderson Bueno Pereira (CC BY-SA 4.0); Eugenio Hansen
(CC BY-SA 3.0); Eduardo P (CC BY-SA 3.0) — via Wikimedia Commons quando CC.
Saída: assets/cabecalho-mosaico.webp (1600x600, grade 4x2)."""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FOTOS = [
    "assets/parks/stu-legacy-parque-da-cidade-brasilia.webp",
    "assets/parks/pista-do-parque-da-cidade-joventino-silva-salvador.webp",
    "assets/parks/baciao-do-setor-sul-goiania.webp",
    "assets/parks/skate-park-de-ponta-negra-natal.webp",
    "assets/parks/megapista-da-orla-do-guaiba-porto-alegre.webp",
    "assets/parks/pista-publica-de-ribeirao-preto-ribeirao-preto.webp",
    "assets/parks/iapi-skate-park-porto-alegre.webp",
    "assets/parks/pista-do-aterro-do-flamengo-rio-de-janeiro.webp",
]
TW, TH = 400, 300
mosaico = Image.new("RGB", (TW * 4, TH * 2))
for i, rel in enumerate(FOTOS):
    im = Image.open(ROOT / rel).convert("RGB")
    tile = ImageOps.fit(im, (TW, TH), method=Image.LANCZOS)
    mosaico.paste(tile, ((i % 4) * TW, (i // 4) * TH))
out = ROOT / "assets/cabecalho-mosaico.webp"
mosaico.save(out, "WEBP", quality=72, method=6)
print(out, mosaico.size, out.stat().st_size // 1024, "KB")
