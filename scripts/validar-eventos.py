#!/usr/bin/env python3
"""Valida e ordena data/eventos.json (rotina semanal de eventos do Portal).

Uso: python3 scripts/validar-eventos.py
- Confere campos obrigatórios e formato de datas ISO (start/end ou null).
- Ordena por data de início (sem data vai para o fim).
- Lista eventos passados (o front já os move para "Já rolou" sozinho).
Só lê/escreve o JSON local; sem rede, sem subprocesso.
"""
import json
import re
import sys
from datetime import date, datetime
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
        if not re.fullmatch(r"[a-z0-9-]+", e.get("slug") or ""):
            erros.append(f"{e.get('title', '?')}: slug inválido {e.get('slug')!r}")
        live = e.get("live")
        if live is not None:
            status = live.get("status")
            if status not in ("sem-transmissao", "programada", "ao-vivo", "encerrada"):
                erros.append(f"{e.get('title', '?')}: live.status inválido {status!r}")
            if live.get("platform") not in (None, "youtube", "twitch", "site-oficial"):
                erros.append(f"{e.get('title', '?')}: live.platform inválida {live.get('platform')!r}")
            for campo in ("watchUrl", "channelUrl", "sourceUrl"):
                if live.get(campo) and not str(live[campo]).startswith("https://"):
                    erros.append(f"{e.get('title', '?')}: live.{campo} precisa ser https")
            for campo in ("startsAt", "endsAt"):
                if live.get(campo):
                    try:
                        datetime.fromisoformat(live[campo])
                    except ValueError:
                        erros.append(f"{e.get('title', '?')}: live.{campo} inválido {live[campo]!r}")
            # regra de direito: embed só oficial YouTube/Twitch, com canal creditado
            if live.get("embedId"):
                if live.get("platform") not in ("youtube", "twitch"):
                    erros.append(f"{e.get('title', '?')}: embedId só em youtube/twitch oficial")
                if not live.get("channelName"):
                    erros.append(f"{e.get('title', '?')}: embed sem channelName (crédito do canal oficial)")
            if status == "ao-vivo" and not live.get("embedId"):
                erros.append(f"{e.get('title', '?')}: status ao-vivo exige embedId oficial")
            if status == "programada" and not (live.get("watchUrl") or live.get("embedId")):
                erros.append(f"{e.get('title', '?')}: live programada exige watchUrl ou embedId oficial")
    if erros:
        print("ERROS:\n" + "\n".join(erros))
        return 1
    eventos.sort(key=lambda e: e.get("start") or "9999-12-31")
    ARQUIVO.write_text(json.dumps(eventos, ensure_ascii=False) + "\n", encoding="utf-8")
    hoje = date.today().isoformat()
    futuros = [e for e in eventos if not e.get("end") or e["end"] >= hoje]
    passados = [e for e in eventos if e.get("end") and e["end"] < hoje]
    slugs = [e.get("slug") for e in eventos]
    if len(set(slugs)) != len(slugs):
        print("ERROS:\nslug duplicado em eventos.json")
        return 1
    print(f"OK: {len(eventos)} eventos ({len(futuros)} futuros, {len(passados)} passados)")
    for e in eventos:
        live = e.get("live") or {}
        if live.get("status") in ("programada", "ao-vivo"):
            print(f"  📺 {live['status']}: {e['title']} · {live.get('channelName')}")
    for e in futuros[:5]:
        print(f"  {e.get('start') or 'a confirmar'} · {e['title']} · {e['city']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
