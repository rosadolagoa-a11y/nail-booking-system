#!/usr/bin/env python3
"""Busca produtos no Mercado Livre e na Shopee Afiliados; imprime JSON normalizado."""
import argparse, hashlib, json, os, re, sys, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36"


def http(url, headers=None, data=None, timeout=20):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def com_tag(link):
    tag = os.environ.get("ML_AFFILIATE_TAG")
    if not tag or not link:
        return link
    return link + ("&" if "?" in link else "?") + tag.lstrip("?&")


def ml_token():
    """Gera um token novo (dura 6h) com ML_CLIENT_ID/ML_CLIENT_SECRET; cai para ML_ACCESS_TOKEN."""
    cid, sec = os.environ.get("ML_CLIENT_ID"), os.environ.get("ML_CLIENT_SECRET")
    if cid and sec:
        body = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid,
                                       "client_secret": sec}).encode()
        h = {"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"}
        return json.loads(http("https://api.mercadolibre.com/oauth/token", h, body))["access_token"]
    return os.environ.get("ML_ACCESS_TOKEN")


def ml_api(q, limite, ordem):
    sort = {"preco": "price_asc", "vendas": "sold_quantity_desc"}.get(ordem)
    params = {"q": q, "limit": limite}
    if sort:
        params["sort"] = sort
    h = {}
    token = ml_token()
    if token:
        h["Authorization"] = "Bearer " + token
    d = json.loads(http("https://api.mercadolibre.com/sites/MLB/search?" + urllib.parse.urlencode(params), h))
    return [{
        "fonte": "mercadolivre", "titulo": r.get("title"), "preco": r.get("price"),
        "vendedor": (r.get("seller") or {}).get("nickname"), "vendidos": r.get("sold_quantity"),
        "condicao": r.get("condition"), "frete_gratis": (r.get("shipping") or {}).get("free_shipping"),
        "link": com_tag(r.get("permalink")),
    } for r in d.get("results", [])]


def ml_html(q, limite):
    slug = urllib.parse.quote(q.strip().replace(" ", "-"))
    html = http(f"https://lista.mercadolivre.com.br/{slug}")
    if "account-verification" in html:
        raise RuntimeError("o Mercado Livre bloqueou a listagem pública (verificação anti-robô); use a API oficial com ML_CLIENT_ID e ML_CLIENT_SECRET")
    out = []
    for m in re.finditer(r'<a[^>]+href="(https://[^"]*mercadolivre\.com\.br/[^"]+)"[^>]*title="([^"]+)"', html):
        link, titulo = m.groups()
        trecho = html[m.end(): m.end() + 2500]
        p = re.search(r'andes-money-amount__fraction[^>]*>([\d.]+)<', trecho)
        if p:
            out.append({"fonte": "mercadolivre", "titulo": titulo, "preco": float(p.group(1).replace(".", "")),
                        "link": com_tag(link.split("#")[0])})
        if len(out) >= limite:
            break
    return out


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def shopee_ids(link, saltos=6):
    """Segue os redirecionamentos (sem JavaScript) e extrai (shopId, itemId) da URL final."""
    padroes = [r"/product/(\d+)/(\d+)", r"-i\.(\d+)\.(\d+)", r"shopee\.com\.br/[^/?#]+/(\d+)/(\d+)"]
    abre = urllib.request.build_opener(_NoRedirect)
    url = link
    for _ in range(saltos):
        for pad in padroes:
            m = re.search(pad, url)
            if m:
                return int(m.group(1)), int(m.group(2))
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            abre.open(req, timeout=20)
            break
        except urllib.error.HTTPError as e:
            loc = e.headers.get("Location")
            if e.code in (301, 302, 303, 307, 308) and loc:
                url = urllib.parse.urljoin(url, loc)
                continue
            break
    for pad in padroes:
        m = re.search(pad, url)
        if m:
            return int(m.group(1)), int(m.group(2))
    raise RuntimeError("não consegui extrair o ID do produto desse link da Shopee")


def shopee(q, limite, ordem, ids=None):
    app, secret = os.environ.get("SHOPEE_APP_ID"), os.environ.get("SHOPEE_SECRET")
    if not (app and secret):
        raise RuntimeError("defina SHOPEE_APP_ID e SHOPEE_SECRET (Open API de afiliados)")
    sort = {"relevancia": 1, "vendas": 2, "preco": 4}.get(ordem, 1)
    campos = ("{nodes{productName price priceMin priceMax commissionRate commission sales ratingStar "
              "shopName shopType priceDiscountRate imageUrl offerLink productLink}}")
    if ids:
        query = "query{productOfferV2(shopId:%d,itemId:%d,listType:0,sortType:1,limit:1,page:1)%s}" % (ids[0], ids[1], campos)
    else:
        query = "query{productOfferV2(keyword:%s,listType:0,sortType:%d,limit:%d,page:1)%s}" % (json.dumps(q), sort, limite, campos)
    payload = json.dumps({"query": query}, separators=(",", ":"))
    d = None
    for tentativa in range(6):  # a API da Shopee devolve erro 10000 de forma intermitente
        ts = str(int(time.time()))
        sig = hashlib.sha256((app + ts + payload + secret).encode()).hexdigest()
        h = {"Content-Type": "application/json",
             "Authorization": f"SHA256 Credential={app}, Timestamp={ts}, Signature={sig}"}
        d = json.loads(http("https://open-api.affiliate.shopee.com.br/graphql", h, payload.encode()))
        if not d.get("errors"):
            break
        if d["errors"][0].get("extensions", {}).get("code") != 10000:
            break
        time.sleep(1 + tentativa)
    if d.get("errors"):
        raise RuntimeError(d["errors"][0].get("message", "erro na API da Shopee"))
    out = []
    for n in d["data"]["productOfferV2"]["nodes"]:
        f = lambda v: float(v) if v not in (None, "") else None
        out.append({"fonte": "shopee", "titulo": n["productName"], "preco": f(n.get("priceMin") or n.get("price")),
                    "preco_max": f(n.get("priceMax")), "vendedor": n.get("shopName"), "vendidos": n.get("sales"),
                    "nota": n.get("ratingStar"), "desconto_pct": n.get("priceDiscountRate"),
                    "loja_oficial": 1 in (n.get("shopType") or []), "imagem": n.get("imageUrl"), "taxa_comissao": f(n.get("commissionRate")),
                    "comissao": f(n.get("commission")), "link": n.get("offerLink") or n.get("productLink")})
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("produto", nargs="?", default="")
    a.add_argument("--link", help="link da Shopee (curto ou longo): busca o produto exato pela API")
    a.add_argument("--fonte", choices=["ml", "shopee", "ambas"], default="shopee")
    a.add_argument("--ordem", choices=["preco", "vendas", "relevancia"], default="relevancia")
    a.add_argument("--limite", type=int, default=15)
    a.add_argument("--preco-min", type=float)
    a.add_argument("--preco-max", type=float)
    a = a.parse_args()
    itens, erros = [], {}
    if a.fonte in ("ml", "ambas"):
        try:
            itens += ml_api(a.produto, a.limite, a.ordem)
        except Exception as e1:
            try:
                itens += ml_html(a.produto, a.limite)
            except Exception as e2:
                erros["mercadolivre"] = f"API: {e1}; HTML: {e2}"
    if a.link:
        try:
            r = shopee("", 1, a.ordem, ids=shopee_ids(a.link))
            for i in r:
                i["link_recebido"] = a.link  # o link enviado pelo usuário deve ser preservado no anúncio
            itens += r
        except Exception as e:
            erros["shopee"] = str(e)
        a.fonte = "link"
    if a.fonte in ("shopee", "ambas"):
        try:
            itens += shopee(a.produto, a.limite, a.ordem)
        except Exception as e:
            erros["shopee"] = str(e)
    itens = [i for i in itens if i.get("preco") is not None
             and (a.preco_min is None or i["preco"] >= a.preco_min)
             and (a.preco_max is None or i["preco"] <= a.preco_max)]
    if a.ordem == "preco":
        itens.sort(key=lambda i: i["preco"])
    res = {"consulta": a.produto, "data": time.strftime("%Y-%m-%d %H:%M"), "erros": erros, "itens": itens}
    precos = [i["preco"] for i in itens]
    if precos:
        res["resumo"] = {"menor": min(precos), "maior": max(precos), "media": round(sum(precos) / len(precos), 2)}
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
