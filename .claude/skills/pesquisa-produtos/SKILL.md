---
name: pesquisa-produtos
description: Pesquisa produtos no Mercado Livre e na Shopee (programa de afiliados) e devolve preços, menor preço, média, vendedores, comissão e links de afiliado. Use sempre que o usuário pedir para pesquisar, comparar, cotar ou achar o melhor preço de um produto, ou pedir ofertas/produtos para divulgar como afiliado, mesmo que não cite as duas lojas.
---

# Pesquisa de produtos: Mercado Livre + Shopee

Responda sempre em português. O objetivo é entregar ao usuário uma comparação clara de preços, não uma lista crua de resultados.

## Como funciona

O script `scripts/buscar.py` consulta as duas lojas e imprime JSON normalizado (título, preço, loja, vendas, nota, comissão, link). Rode-o e depois analise o JSON.

```bash
python3 scripts/buscar.py "fone bluetooth" --limite 15 --ordem preco
```

Para um link da Shopee (curto ou longo), use `--link`: o script segue o redirecionamento, descobre o produto e consulta a API de afiliados (sem navegador, sem JavaScript):

```bash
python3 scripts/buscar.py --link "https://s.shopee.com.br/XXXX"
```

O JSON traz `link_recebido`; use sempre esse link no anúncio, exatamente como veio.

Opções: `--fonte ml|shopee|ambas` (padrão shopee), `--ordem preco|vendas|relevancia`, `--limite N`, `--preco-max X`, `--preco-min X`.

## Estado atual das fontes

- **Shopee**: funcionando via API de afiliados (testado em 2026-12-20).
- **Mercado Livre**: desligado por padrão. O app atual autentica, mas a busca, o catálogo e as tendências respondem 403 (sem permissão). Só use `--fonte ml` ou `ambas` se o usuário disser que o acesso foi liberado. Não use serviços de terceiros para driblar a verificação anti-robô; isso viola os termos da loja e pode custar a conta de afiliado. Avise o usuário de que o resultado cobre só a Shopee.

## Credenciais (variáveis de ambiente)

- **Mercado Livre**: `ML_CLIENT_ID` e `ML_CLIENT_SECRET` do app (developers.mercadolivre.com.br). O script gera um token novo a cada consulta, pois os tokens duram só 6 horas. `ML_ACCESS_TOKEN` fixo funciona como alternativa, mas expira. A API devolve 403 sem token válido ou se o app não tem permissão de busca, e a página de listagem tem verificação anti-robô que não deve ser contornada.
- **Shopee Afiliados**: `SHOPEE_APP_ID` e `SHOPEE_SECRET` (Open API de afiliados, painel affiliate.shopee.com.br). Sem elas a Shopee é pulada, pois não há busca pública estável. Nunca peça para o usuário colar segredos no chat; use `request_credential` ou variáveis do ambiente.
- **Link de afiliado do Mercado Livre**: `ML_AFFILIATE_TAG` (opcional, anexado como parâmetro ao link).

## O que entregar

1. Tabela com os melhores resultados de cada loja: produto, preço, loja/vendedor, vendas, nota, link.
2. Resumo: menor preço, preço médio e a faixa de preço por loja.
3. Recomendação do melhor custo-benefício. Não olhe só o menor preço; desconfie de preço muito abaixo da média (pode ser outro modelo, usado ou golpe) e de vendedor sem reputação.
4. Para afiliados: destaque a comissão estimada (Shopee informa; no ML use a tabela da categoria apenas como estimativa e diga que é estimativa). Para análise de lucro e copy de divulgação, passe para a skill `consultor-afiliados`.

## Relevância dos resultados

Ordenar só por preço traz acessórios e itens que nem são o produto (capinhas, cabos, organizadores). Para achar o produto de verdade, ordene por `vendas` ou `relevancia`, ou use `--preco-min`, e descarte da análise o que não for o item pedido. Taxa de comissão da Shopee vem como fração (0.03 = 3%).

## Honestidade com os dados

- Preços mudam o tempo todo: informe a data/hora da consulta.
- Se uma fonte falhou (sem rede, sem credencial, bloqueio), diga qual e por quê. Nunca invente preços nem complete com dados de memória.
- Compare itens equivalentes (mesmo modelo/capacidade/estado). Se a busca for ambígua, filtre por palavras-chave ou pergunte.
