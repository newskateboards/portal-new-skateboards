#!/usr/bin/env python3
"""Valida e ordena data/eventos.json (rotina semanal de eventos do Portal).

Uso: python3 scripts/validar-eventos.py
- Confere campos obrigatórios e formato de datas ISO (start/end ou null).
- Ordena por data de início (sem data vai para o fim).
- Lista eventos passados (o front já os move para "Já rolou" sozinho).
Só lê/escreve o JSON local; sem rede, sem subprocesso.
"""
import json
import sys
from datetime import date
from pathlib import Path

ARQUIVO = Path(__file__).resolve().parent.parent / "data" / "eventos.json"
OBRIGATORIOS = ["title", "city", "place", "category", "note", "sourceName", "sourceUrl"]


def main() -> int:
    eventos = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    erros = []
    for e in eventos:
        for campo in OBRIGATORIOS:
            if not str(e.get(campo) or "").strip():
                erros.append(f"{e.get('title', '?')}: falta {campo}")
        for campo in ("start", "end"):
            valor = e.get(campo)
            if valor is not None:
                try:
                    date.fromisoformat(valor)
                except ValueError:
                    erros.append(f"{e.get('title', '?')}: {campo} inválido {valor!r}")
        if e.get("start") and e.get("end") and e["end"] < e["start"]:
            erros.append(f"{e.get('title', '?')}: end antes de start")
    if erros:
        print("ERROS:\n" + "\n".join(erros))
        return 1
    eventos.sort(key=lambda e: e.get("start") or "9999-12-31")
    ARQUIVO.write_text(json.dumps(eventos, ensure_ascii=False) + "\n", encoding="utf-8")
    hoje = date.today().isoformat()
    futuros = [e for e in eventos if not e.get("end") or e["end"] >= hoje]
    passados = [e for e in eventos if e.get("end") and e["end"] < hoje]
    print(f"OK: {len(eventos)} eventos ({len(futuros)} futuros, {len(passados)} passados)")
    for e in futuros[:5]:
        print(f"  {e.get('start') or 'a confirmar'} · {e['title']} · {e['city']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
