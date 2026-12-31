#!/usr/bin/env python3
"""Importa TODAS as pistas de skate mapeadas no OpenStreetMap no Brasil.

Pedido do Marcos (31/12/2026): colocar todas as pistas que achar, sem teto,
incluindo pista de bairro/pequena — mantida a regra de existência
verificável em fonte pública, sem inventar e sem copiar base de concorrente.

Fontes:
  1. OpenStreetMap/Overpass — nwr sport~skateboard no Brasil (ODbL).
  2. IBGE — malha municipal (qualidade mínima) + localidades, para
     cidade/UF por ponto-em-polígono (nunca chutar cidade).
  3. OpenStreetMap — nós/áreas place=suburb|neighbourhood para bairro
     (só o mais próximo a <1,5 km, igual ao enriquecer-pistas-osm.py).

Regras de entrada:
  - fora: access=private, superfície grass/ground/unpaved (não é pista),
    esporte com skateboard só como item menor de lista longa (>3 esportes);
  - dedupe: osmType+osmId já catalogado, ponto a <100 m de pista já
    catalogada (mesma pista física, elemento OSM duplicado) e duplicatas
    internas a <50 m (fica a com nome, depois a com mais tags);
  - nome: o do OSM quando existe; genérico ("Pista de Skate") ou ausente
    vira nome DESCRITIVO do Portal com bairro/cidade, e a nota diz isso
    explicitamente (nunca fingir nome oficial);
  - foto: ilustrativa identificada do pool existente (rodízio), com crédito;
    foto real só entra depois, com fonte legal/comunidade autorizada.

Uso: python3 scripts/importar-pistas-osm.py [--dry-run]
Cache das fontes em /tmp/osm-pistas-import/.
"""
import json
import math
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CACHE = Path("/tmp/osm-pistas-import")
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "PortalNewSkateboards/1.0 (portalnewskate.com.br)"}
GENERICO = {"pista de skate", "skate park", "skatepark", "skate", "rampa de skate",
            "pista", "skate parque", "parque de skate", "pista de skateboard"}


def norm(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def hav(lat1, lon1, lat2, lon2):
    p = math.radians
    a = (math.sin(p(lat2 - lat1) / 2) ** 2
         + math.cos(p(lat1)) * math.cos(p(lat2)) * math.sin(p(lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def baixar(url, destino, data=None):
    if destino.exists() and destino.stat().st_size > 100:
        return destino.read_bytes()
    req = urllib.request.Request(url, data=data, headers=UA)
    with urllib.request.urlopen(req, timeout=300) as r:
        conteudo = r.read()
    destino.write_bytes(conteudo)
    return conteudo


def overpass(consulta, destino):
    return json.loads(baixar(
        "https://overpass-api.de/api/interpreter", destino,
        data=urllib.parse.urlencode({"data": consulta}).encode()))["elements"]


def ponto_no_anel(lon, lat, anel):
    dentro = False
    j = len(anel) - 1
    for i in range(len(anel)):
        xi, yi = anel[i][0], anel[i][1]
        xj, yj = anel[j][0], anel[j][1]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            dentro = not dentro
        j = i
    return dentro


def ponto_na_geometria(lon, lat, geom):
    poligonos = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    for pol in poligonos:
        if ponto_no_anel(lon, lat, pol[0]) and not any(
                ponto_no_anel(lon, lat, furo) for furo in pol[1:]):
            return True
    return False


def tipo_pelo_nome(nome):
    n = norm(nome)
    if "bowl" in n:
        return "Bowl"
    if "mini ramp" in n or "miniramp" in n:
        return "Mini ramp"
    if "half" in n:
        return "Half pipe"
    if "vert" in n:
        return "Vert"
    return "Skatepark"


def main():
    dry = "--dry-run" in sys.argv
    pistas = json.loads((RAIZ / "data/pistas.json").read_text(encoding="utf-8"))
    print(f"base atual: {len(pistas)} pistas")

    elementos = overpass(
        '[out:json][timeout:180];area["ISO3166-1"="BR"][admin_level=2]->.br;'
        'nwr["sport"~"skateboard"](area.br);out center tags;',
        CACHE / "skate-br.json")
    for e in elementos:
        e["_lat"] = e.get("lat", e.get("center", {}).get("lat"))
        e["_lon"] = e.get("lon", e.get("center", {}).get("lon"))
    elementos = [e for e in elementos if e["_lat"] is not None]
    print(f"OSM: {len(elementos)} elementos sport=skateboard no Brasil")

    # IBGE: município por ponto-em-polígono
    localidades = json.loads(baixar(
        "https://servicodados.ibge.gov.br/api/v1/localidades/municipios",
        CACHE / "municipios.json"))
    nome_uf = {}
    for m in localidades:
        uf = (m.get("microrregiao") or {}).get("mesorregiao", {}).get("UF", {}).get("sigla")
        if not uf:
            uf = (m.get("regiao-imediata") or {}).get("regiao-intermediaria", {}) \
                .get("UF", {}).get("sigla")
        nome_uf[str(m["id"])] = (m["nome"], uf)
    malha = json.loads(baixar(
        "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
        "?formato=application/vnd.geo+json&qualidade=intermediaria&intrarregiao=municipio",
        CACHE / "malha-municipios.geojson"))
    municipios = []
    for f in malha["features"]:
        cod = str(f["properties"].get("codarea", ""))
        if cod not in nome_uf or not f.get("geometry"):
            continue
        coords = []

        def coletar(c):
            if isinstance(c[0], (int, float)):
                coords.append(c)
            else:
                for x in c:
                    coletar(x)
        coletar(f["geometry"]["coordinates"])
        xs = [c[0] for c in coords]
        ys = [c[1] for c in coords]
        municipios.append((min(xs), min(ys), max(xs), max(ys), cod, f["geometry"]))
    print(f"IBGE: {len(municipios)} municípios com malha")

    def cidade_do_ponto(lat, lon):
        for minx, miny, maxx, maxy, cod, geom in municipios:
            if minx <= lon <= maxx and miny <= lat <= maxy and \
                    ponto_na_geometria(lon, lat, geom):
                return nome_uf[cod]
        # pista na faixa de praia pode cair fora do polígono simplificado:
        # aceita o município cuja borda está a <2 km (nunca chutar longe)
        melhor = None
        for minx, miny, maxx, maxy, cod, geom in municipios:
            if not (minx - 0.03 <= lon <= maxx + 0.03
                    and miny - 0.03 <= lat <= maxy + 0.03):
                continue
            poligonos = [geom["coordinates"]] if geom["type"] == "Polygon" \
                else geom["coordinates"]
            for pol in poligonos:
                for anel in pol[:1]:
                    for i in range(len(anel) - 1):
                        d = hav(lat, lon, anel[i][1], anel[i][0])
                        if melhor is None or d < melhor[0]:
                            melhor = (d, cod)
        if melhor and melhor[0] < 2:
            return nome_uf[melhor[1]]
        return None

    # Bairros OSM (grade espacial simples p/ busca rápida)
    bairros_brutos = overpass(
        '[out:json][timeout:180];area["ISO3166-1"="BR"][admin_level=2]->.br;'
        'nwr["place"~"^(suburb|neighbourhood)$"]["name"](area.br);out center tags;',
        CACHE / "bairros-br.json")
    grade = defaultdict(list)
    for e in bairros_brutos:
        lat = e.get("lat", e.get("center", {}).get("lat"))
        lon = e.get("lon", e.get("center", {}).get("lon"))
        nome_b = e.get("tags", {}).get("name")
        if lat is not None and nome_b:
            grade[(round(lat * 20), round(lon * 20))].append((lat, lon, nome_b))
    print(f"OSM: {sum(len(v) for v in grade.values())} bairros")

    def bairro_do_ponto(lat, lon, cidade):
        candidatos = []
        for dlat in (-1, 0, 1):
            for dlon in (-1, 0, 1):
                candidatos += grade.get((round(lat * 20) + dlat,
                                         round(lon * 20) + dlon), [])
        perto = sorted(((hav(lat, lon, la, lo), nb) for la, lo, nb in candidatos),
                       key=lambda x: x[0])
        if perto and perto[0][0] <= 1.5 and norm(perto[0][1]) != norm(cidade):
            return perto[0][1]
        return None

    # Filtros + dedupe
    ids_existentes = {(p.get("osmType"), p.get("osmId")) for p in pistas if p.get("osmId")}
    pontos_existentes = [(p["lat"], p["lon"]) for p in pistas if p.get("lat")]
    motivos = Counter()
    candidatas = []
    for e in elementos:
        t = e.get("tags", {})
        esportes = [s.strip() for s in t.get("sport", "").split(";")]
        if t.get("access") == "private":
            motivos["access=private"] += 1
            continue
        if t.get("surface") in ("grass", "ground", "unpaved"):
            motivos["superfície não-pista"] += 1
            continue
        if len(esportes) > 3:
            motivos["skateboard item menor de complexo"] += 1
            continue
        if (e["type"], e["id"]) in ids_existentes:
            motivos["já catalogada (osmId)"] += 1
            continue
        if any(abs(e["_lat"] - la) < 0.002 and abs(e["_lon"] - lo) < 0.002
               and hav(e["_lat"], e["_lon"], la, lo) < 0.1
               for la, lo in pontos_existentes):
            motivos["<100m de pista catalogada"] += 1
            continue
        candidatas.append(e)
    # duplicatas internas <50 m: fica nomeada / com mais tags
    candidatas.sort(key=lambda e: (bool(e["tags"].get("name")), len(e["tags"])),
                    reverse=True)
    aceitas = []
    for e in candidatas:
        if any(abs(e["_lat"] - a["_lat"]) < 0.001 and abs(e["_lon"] - a["_lon"]) < 0.001
               and hav(e["_lat"], e["_lon"], a["_lat"], a["_lon"]) < 0.05
               for a in aceitas):
            motivos["duplicata interna <50m"] += 1
            continue
        aceitas.append(e)
    print("descartes:", dict(motivos))
    print(f"candidatas novas: {len(aceitas)}")

    # Pool de fotos ilustrativas (foto + crédito casados, do acervo atual)
    pool = []
    vistos = set()
    for p in pistas:
        if p.get("photoIllustrative") and p["photo"] not in vistos:
            vistos.add(p["photo"])
            pool.append((p["photo"], p["photoCredit"], p["photoCreditUrl"]))
    pool.sort()

    nomes_cidade = Counter((norm(p["name"]), norm(p["city"]), p["uf"]) for p in pistas)
    novas = []
    sem_cidade = 0
    for i, e in enumerate(sorted(aceitas, key=lambda x: (x["_lat"], x["_lon"]))):
        t = e.get("tags", {})
        cidade_uf = cidade_do_ponto(e["_lat"], e["_lon"])
        if not cidade_uf or not cidade_uf[1]:
            # addr:city do próprio OSM como reserva verificável
            if t.get("addr:city") and t.get("addr:state"):
                cidade_uf = (t["addr:city"], t["addr:state"][:2].upper())
            else:
                sem_cidade += 1
                print(f"  sem cidade: {e['type']}/{e['id']} "
                      f"{e['_lat']:.5f},{e['_lon']:.5f} {t.get('name')}")
                continue
        cidade, uf = cidade_uf
        bairro = t.get("addr:suburb") or bairro_do_ponto(e["_lat"], e["_lon"], cidade)
        nome_osm = (t.get("name") or "").strip()
        descritivo = False
        if nome_osm and norm(nome_osm) not in GENERICO:
            nome = nome_osm
        else:
            descritivo = True
            nome = (f"Pista de Skate — {bairro}" if bairro
                    else f"Pista de Skate de {cidade}")
        # desambiguação dentro da cidade
        chave = (norm(nome), norm(cidade), uf)
        if nomes_cidade[chave]:
            if bairro and norm(bairro) not in norm(nome):
                nome = f"{nome} — {bairro}"
                chave = (norm(nome), norm(cidade), uf)
            n = 2
            base = nome
            while nomes_cidade[chave]:
                nome = f"{base} ({n})"
                chave = (norm(nome), norm(cidade), uf)
                n += 1
        nomes_cidade[chave] += 1

        foto, credito, credito_url = pool[i % len(pool)]
        nota_partes = [f"Pista mapeada no OpenStreetMap em {cidade}"
                       + (f", bairro {bairro}" if bairro else "") + "."]
        if descritivo:
            nota_partes.append("Nome descritivo do Portal (a pista não tem nome "
                               "oficial no mapa).")
        nota_partes.append("Confere o ponto no mapa antes de ir.")
        nova = {
            "name": nome,
            "city": cidade,
            "uf": uf,
            "type": tipo_pelo_nome(nome_osm or nome),
            "note": " ".join(nota_partes),
            "photo": foto,
            "photoIllustrative": True,
            "photoCredit": credito,
            "photoCreditUrl": credito_url,
            "lat": round(e["_lat"], 6),
            "lon": round(e["_lon"], 6),
            "osmId": e["id"],
            "osmType": e["type"],
        }
        if bairro:
            nova["neighborhood"] = bairro
        if t.get("addr:street"):
            endereco = t["addr:street"]
            if t.get("addr:housenumber"):
                endereco += f", {t['addr:housenumber']}"
            if bairro:
                endereco += f" — {bairro}"
            nova["address"] = endereco
        for tag, campo in [("surface", "surface"), ("lit", "lit"),
                           ("covered", "covered"), ("access", "access"),
                           ("fee", "fee"), ("opening_hours", "openingHours"),
                           ("operator", "operator"), ("website", "website"),
                           ("start_date", "startDate")]:
            if t.get(tag):
                nova[campo] = t[tag]
        novas.append(nova)

    print(f"sem cidade IBGE/OSM: {sem_cidade}")
    print(f"novas importáveis: {len(novas)}")
    print("por UF:", dict(sorted(Counter(p['uf'] for p in novas).items())))
    cidades_novas = {(p['city'], p['uf']) for p in novas} - \
        {(p['city'], p['uf']) for p in pistas}
    print(f"cidades novas: {len(cidades_novas)}")
    if dry:
        for p in novas[:15]:
            print(" ", p["name"], "|", p["city"], p["uf"], "|", p.get("neighborhood"))
        return
    todas = pistas + novas
    (RAIZ / "data/pistas.json").write_text(
        json.dumps(todas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"TOTAL: {len(todas)} pistas / "
          f"{len({(p['city'], p['uf']) for p in todas})} cidades / "
          f"{len({p['uf'] for p in todas})} estados")


if __name__ == "__main__":
    main()
