#!/usr/bin/env python3
"""Gera assets/logo-transparente.webp a partir do logo real do Marcos.

O arquivo original (~/workspace/user/files/120091_1_xh07.png, JPEG 720x720)
tem fundo azul-marinho sólido (#0f1e3f, o navy da identidade). Para o logo
assentar direto sobre o mosaico do cabeçalho, sem retângulo/placa, este
script remove só o fundo:

- alfa por distância de cor até o navy, com transição suave (sem serrilhado);
- descontaminação de cor nos pixels de borda (desfaz a mistura com o navy,
  sem halo azul);
- recorte justo no desenho, sem deformar nem recolorir nada.

Uso: python3 scripts/gerar-logo-transparente.py [origem]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
ORIGEM = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path.home() / "workspace/user/files/120091_1_xh07.png")
DESTINO = RAIZ / "assets/logo-transparente.webp"

im = np.asarray(Image.open(ORIGEM).convert("RGB")).astype(np.float64)
cantos = np.concatenate([
    im[:60, :60].reshape(-1, 3), im[:60, -60:].reshape(-1, 3),
    im[-60:, :60].reshape(-1, 3), im[-60:, -60:].reshape(-1, 3)])
fundo = np.median(cantos, axis=0)

dist = np.sqrt(((im - fundo) ** 2).sum(2))
# 0 até 20 (ruído JPEG do fundo), 1 a partir de 52 (contorno preto dista ~70)
t = np.clip((dist - 20) / 32, 0, 1)
alfa = t * t * (3 - 2 * t)  # smoothstep

# Descontamina a borda: cor = (pixel - (1-alfa)*fundo) / alfa
a = alfa[..., None]
cor = np.where(a > 0.02, (im - (1 - a) * fundo) / np.maximum(a, 0.02), 0)
cor = np.clip(cor, 0, 255)

rgba = np.dstack([cor, alfa * 255]).astype(np.uint8)
img = Image.fromarray(rgba, "RGBA")
# Suaviza só o alfa (1px) para a borda não serrilhar ao reduzir no CSS
img.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(0.6)))

caixa = img.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
margem = 6
caixa = (max(0, caixa[0] - margem), max(0, caixa[1] - margem),
         min(img.width, caixa[2] + margem), min(img.height, caixa[3] + margem))
img = img.crop(caixa)
img.save(DESTINO, "WEBP", quality=94, method=6)
print(f"{DESTINO} {img.width}x{img.height} "
      f"{DESTINO.stat().st_size // 1024} KB fundo removido={fundo}")
