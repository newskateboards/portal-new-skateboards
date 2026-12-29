#!/usr/bin/env python3
"""Enriquece data/pistas.json com dados reais do OpenStreetMap.

Uso: python3 scripts/enriquecer-pistas-osm.py
Fontes (uso moderado, com cache em /tmp/osm-pistas/):
  1. Overpass API — todas as pistas de skate do Brasil (leisure=skatepark /
     sport=skateboard), com tags e coordenadas.
  2. Centroides municipais (dataset IBGE via kelvins/municipios-brasileiros)
     só para medir distância cidade <-> pista no casamento.
  3. Overpass — nós de bairro (place=suburb/neighbourhood) num raio de
     2 km dos pontos casados; aceito só o mais próximo a <1,5 km.
  4. Nominatim — busca por nome+cidade apenas para pistas famosas sem
     casamento no Overpass (1 req/s, resultado conferido por nome/distância).

Casamento conservador (match duvidoso NÃO entra):
  a. nome quase exato (similaridade >= 0,92) a até 60 km do centro da cidade;
  b. nome contido um no outro (tokens distintivos) com Jaccard >= 0,4;
  c. cidade com uma única pista catalogada e um único elemento OSM de skate
     num raio de 10 km do centro da cidade.
Campos gravados por pista (só quando a fonte tem): lat, lon, osmId, osmType,
surface, lit, covered, access, fee, openingHours, operator, website,
startDate, neighborhood e address (preenchido só se faltava, a partir de
addr:* do OSM). Endereço/nota/foto existentes nunca são sobrescritos.
Dados © OpenStreetMap contributors, ODbL.
"""
import csv
import json
import math
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CACHE = Path("/tmp/osm-pistas")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "PortalNewSkateboards/1.0 (portalnewskate.com.br)"}
UF_IBGE = {11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO",
           21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE", 27: "AL",
           28: "SE", 29: "BA", 31: "MG", 32: "ES", 33: "RJ", 35: "SP", 41: "PR",
           42: "SC", 43: "RS", 50: "MS", 51: "MT", 52: "GO", 53: "DF"}
STOP = {"pista", "de", "do", "da", "dos", "das", "skate", "skatepark", "park",
        "parque", "municipal", "publica", "publico", "centro", "esportes", "radicais"}
# cidades sem centroide municipal próprio (regiões administrativas / grafia)
CENTRO_MANUAL = {("taguatinga", "DF"): (-15.8333, -48.0567),
                 ("gama", "DF"): (-16.0194, -48.0658),
                 ("acu", "RN"): (-5.5764, -36.9108)}


def norm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def toks(s):
    return set(norm(s).split()) - STOP


def hav(lat1, lon1, lat2, lon2):
    p = math.radians
    a = (math.sin(p(lat2 - lat1) / 2) ** 2
         + math.cos(p(lat1)) * math.cos(p(lat2)) * math.sin(p(lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def baixar(url, destino, data=None):
    if destino.exists() and destino.stat().st_size > 100:
        return destino.read_bytes()
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=240) as r:
        conteudo = r.read()
    destino.write_bytes(conteudo)
    return conteudo


def main():
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))

    # 1. Overpass: pistas de skate do Brasil
    consulta = ('[out:json][timeout:180];area["ISO3166-1"="BR"][admin_level=2]->.br;'
                '(nwr["leisure"="skatepark"](area.br);nwr["sport"="skateboard"](area.br););'
                'out center tags;')
    bruto = baixar("https://overpass-api.de/api/interpreter", CACHE / "br.json",
                   data=urllib.parse.urlencode({"data": consulta}).encode())
    elementos = json.loads(bruto)["elements"]
    for e in elementos:
        e["_lat"] = e.get("lat", e.get("center", {}).get("lat"))
        e["_lon"] = e.get("lon", e.get("center", {}).get("lon"))
        e["_name"] = e.get("tags", {}).get("name", "")
    elementos = [e for e in elementos if e["_lat"] is not None]
    print(f"OSM: {len(elementos)} pistas de skate no Brasil, "
          f"{sum(bool(e['_name']) for e in elementos)} com nome")

    # 2. Centroides municipais
    csv_bruto = baixar(
        "https://raw.githubusercontent.com/kelvins/municipios-brasileiros/main/csv/municipios.csv",
        CACHE / "municipios.csv").decode("utf-8")
    cidades = {}
    for r in csv.DictReader(csv_bruto.splitlines()):
        cidades[(norm(r["nome"]), UF_IBGE[int(r["codigo_uf"])])] = (
            float(r["latitude"]), float(r["longitude"]))
    cidades.update(CENTRO_MANUAL)

    contagem_cidade = Counter((p["city"], p["uf"]) for p in pistas)
    usados = set()
    casadas = Counter()

    def aplicar(p, e, regra):
        t = e.get("tags", {})
        p["lat"] = round(e["_lat"], 6)
        p["lon"] = round(e["_lon"], 6)
        p["osmId"] = e["id"]
        p["osmType"] = e["type"]
        for tag, campo in [("surface", "surface"), ("lit", "lit"), ("covered", "covered"),
                           ("access", "access"), ("fee", "fee"),
                           ("opening_hours", "openingHours"), ("operator", "operator"),
                           ("website", "website"), ("start_date", "startDate")]:
            if t.get(tag):
                p[campo] = t[tag]
        if t.get("addr:suburb"):
            p["neighborhood"] = t["addr:suburb"]
        if not p.get("address") and t.get("addr:street"):
            partes = [t["addr:street"]]
            if t.get("addr:housenumber"):
                partes[0] += f", {t['addr:housenumber']}"
            if t.get("addr:suburb"):
                partes.append(t["addr:suburb"])
            p["address"] = " — ".join(partes)
        usados.add((e["type"], e["id"]))
        casadas[regra] += 1

    for p in pistas:
        centro = cidades.get((norm(p["city"]), p["uf"]))
        if not centro:
            continue
        candidatos = []
        for e in elementos:
            dist = hav(centro[0], centro[1], e["_lat"], e["_lon"])
            if dist > 60:
                continue
            sim = SequenceMatcher(None, norm(p["name"]), norm(e["_name"])).ratio() if e["_name"] else 0
            t1, t2 = toks(p["name"]), toks(e["_name"])
            jac = len(t1 & t2) / len(t1 | t2) if t1 and t2 else 0
            contido = bool(t1 and t2 and (t1 <= t2 or t2 <= t1))
            candidatos.append((sim, jac, contido, dist, e))
        candidatos.sort(key=lambda x: (-(x[0] + x[1] + x[2]), x[3]))
        if not candidatos:
            continue
        sim, jac, contido, dist, e = candidatos[0]
        if (e["type"], e["id"]) in usados:
            continue
        if sim >= 0.92:
            aplicar(p, e, "nome quase exato")
        elif contido and jac >= 0.4:
            aplicar(p, e, "nome contido")
        elif contagem_cidade[(p["city"], p["uf"])] == 1:
            perto = [x for x in candidatos if x[3] <= 10]
            if len(perto) == 1:
                aplicar(p, perto[0][4], "única na cidade")
            else:
                # cidade de uma pista só: elemento genérico/sem nome bem
                # perto do centro e bem mais perto que o segundo
                ordenados = sorted(candidatos, key=lambda x: x[3])
                if ordenados:
                    s0, j0, c0, d0, e0 = ordenados[0]
                    generico = not toks(e0["_name"])
                    segundo = ordenados[1][3] if len(ordenados) > 1 else 999
                    if (d0 <= 6 and (generico or s0 >= 0.5)
                            and (segundo >= 2 * d0 or segundo > 10)
                            and (e0["type"], e0["id"]) not in usados):
                        aplicar(p, e0, "única na cidade (mais próxima)")
        if not p.get("osmId"):
            # nome OSM distintivo contido no nosso (ex.: "Vans Skatepark"
            # dentro de "Vans Skatepark — Parque Cândido Portinari"), único
            contidos = [x for x in candidatos
                        if toks(x[4]["_name"]) and toks(x[4]["_name"]) <= toks(p["name"])
                        and any(len(t) >= 4 for t in toks(x[4]["_name"]))
                        and x[3] <= 40 and (x[4]["type"], x[4]["id"]) not in usados]
            if len(contidos) == 1:
                aplicar(p, contidos[0][4], "nome distintivo contido")

    # 3. Nominatim para famosas sem casamento (nome distintivo)
    cache_nom = CACHE / "nominatim.json"
    respostas = json.loads(cache_nom.read_text()) if cache_nom.exists() else {}
    for p in pistas:
        if p.get("osmId") or not toks(p["name"]):
            continue
        centro = cidades.get((norm(p["city"]), p["uf"]))
        if not centro:
            continue
        variantes = [p["name"],
                     re.split(r"\s*[—(]", p["name"])[0].strip(),
                     " ".join(sorted(toks(p["name"])))]
        for variante_nome in dict.fromkeys(v for v in variantes if v):
            if p.get("osmId"):
                break
            chave = f"{variante_nome}|{p['city']}|{p['uf']}"
            if chave not in respostas:
                q = urllib.parse.quote(f"{variante_nome}, {p['city']}, {p['uf']}, Brasil")
                url = f"https://nominatim.openstreetmap.org/search?format=jsonv2&limit=3&addressdetails=1&q={q}"
                try:
                    req = urllib.request.Request(url, headers=UA)
                    with urllib.request.urlopen(req, timeout=30) as r:
                        respostas[chave] = json.loads(r.read())
                except Exception as exc:  # rede fora: segue sem inventar
                    print("nominatim falhou", chave, exc)
                    respostas[chave] = []
                cache_nom.write_text(json.dumps(respostas, ensure_ascii=False))
                time.sleep(1.1)
            for r in respostas[chave]:
                lat, lon = float(r["lat"]), float(r["lon"])
                if hav(centro[0], centro[1], lat, lon) > 60:
                    continue
                sim = SequenceMatcher(None, norm(p["name"]), norm(r.get("name", ""))).ratio()
                t1, t2 = toks(p["name"]), toks(r.get("name", ""))
                contido = bool(t1 and t2 and (t1 <= t2 or t2 <= t1))
                if sim >= 0.8 or contido:
                    e = {"type": r["osm_type"], "id": r["osm_id"], "_lat": lat, "_lon": lon,
                         "tags": {}}
                    if (e["type"], e["id"]) not in usados:
                        aplicar(p, e, "nominatim")
                        end = r.get("address", {})
                        bairro = end.get("suburb") or end.get("neighbourhood")
                        if bairro:
                            p["neighborhood"] = bairro
                    break

    # 4. Bairro via Overpass: nós place=suburb/neighbourhood num raio de
    #    2 km de cada ponto casado (consulta única); aceito só o mais
    #    próximo a menos de 1,5 km, para não atribuir bairro errado.
    sem_bairro = [p for p in pistas if p.get("lat") and not p.get("neighborhood")]
    if sem_bairro:
        unioes = "".join(
            f'nwr["place"~"^(suburb|neighbourhood)$"](around:2000,{p["lat"]},{p["lon"]});'
            for p in sem_bairro)
        consulta_b = f"[out:json][timeout:180];({unioes});out center tags;"
        bruto_b = baixar("https://overpass-api.de/api/interpreter",
                         CACHE / f"bairros-{len(sem_bairro)}-{abs(hash(tuple(sorted((p['lat'], p['lon']) for p in sem_bairro)))) % 99999}.json",
                         data=urllib.parse.urlencode({"data": consulta_b}).encode())
        bairros_osm = []
        for e in json.loads(bruto_b)["elements"]:
            lat = e.get("lat", e.get("center", {}).get("lat"))
            lon = e.get("lon", e.get("center", {}).get("lon"))
            nome_b = e.get("tags", {}).get("name")
            if lat is not None and nome_b:
                bairros_osm.append((lat, lon, nome_b))
        print(f"OSM: {len(bairros_osm)} bairros próximos aos pontos casados")
        for p in sem_bairro:
            perto = sorted(((hav(p["lat"], p["lon"], la, lo), nome_b)
                            for la, lo, nome_b in bairros_osm
                            if abs(la - p["lat"]) < 0.03 and abs(lo - p["lon"]) < 0.03),
                           key=lambda x: x[0])
            if perto and perto[0][0] <= 1.5 and norm(perto[0][1]) != norm(p["city"]):
                p["neighborhood"] = perto[0][1]

    (RAIZ / "data/pistas.json").write_text(
        json.dumps(pistas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("casamentos:", dict(casadas), "total", sum(casadas.values()), "de", len(pistas))
    for campo in ["address", "lat", "neighborhood", "surface", "lit", "covered",
                  "access", "fee", "openingHours", "operator", "website", "startDate"]:
        print(campo, sum(bool(p.get(campo)) for p in pistas))


if __name__ == "__main__":
    main()
