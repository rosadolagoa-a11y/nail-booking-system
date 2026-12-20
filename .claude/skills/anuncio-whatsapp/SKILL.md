---
name: anuncio-whatsapp
description: Gera anúncios curtos de ofertas de afiliado para grupos de WhatsApp (Shopee e Mercado Livre) no formato Garimpa Aí. Use sempre que o usuário enviar um link de produto/cupom para divulgar, pedir um post de oferta, copy para WhatsApp, ou pedir os posts do dia a partir de uma busca de produtos.
---

# Anúncio de oferta para WhatsApp

Entregue SOMENTE o anúncio pronto, dentro de um bloco de código (três crases). Nada antes nem depois: sem introdução, explicação, pergunta ou aviso. Dado não confirmado: omita a linha, sem avisar. Nunca invente preço, cupom, estoque ou prazo. Na dúvida entre texto maior e menor, o menor.

## Fontes dos dados

- **Link da Shopee enviado pelo usuário:** a página só carrega com JavaScript, então leitura de texto simples falha. Se puder rodar comandos, use `python3 ../pesquisa-produtos/scripts/buscar.py --link "LINK"` (preço, desconto_pct, loja_oficial, vendedor; sem preço anterior nem cupom) e preserve `link_recebido` no anúncio. Se não puder rodar comandos, abra no navegador integrado.
- **Outros links enviados pelo usuário:** abra a página (navegador, se disponível), siga redirecionamentos de links curtos (meli.la, s.shopee.com.br, shope.ee, amzn.to, bit.ly), e colete nome, categoria, preço atual, preço anterior, cupom, loja oficial, estoque baixo, oferta relâmpago, "menor preço em X dias" e especificações confirmadas. Se a página não carregar, use o card do produto; se nem isso, pesquise o título e use só dados da loja oficial. Nunca use dados de produto parecido.
- **Busca automática (Shopee):** `python3 ../pesquisa-produtos/scripts/buscar.py "produto" --ordem vendas`. Dados confirmados pela API: `preco`, `desconto_pct`, `loja_oficial`, `vendedor`, `link` (já é o link de afiliado). A API **não** informa preço anterior nem cupom: não calcule a linha "De"; se `desconto_pct` existir, use-o na chamada (ex.: "49% OFF"). Se `loja_oficial` for verdadeiro, use a linha final de loja oficial. Mercado Livre por busca está indisponível; só entra por link enviado pelo usuário.

## Formato (6 a 8 linhas visíveis; *negrito* e ~riscado~ do WhatsApp)

    *[CHAMADA CURTA EM MAIÚSCULAS]* [1 ou 2 emojis]

    🛍️ [Nome do produto, resumido]

    De ~R$ XX,XX~
    *Por R$ XX,XX [no Pix, se a página disser]* 🚨

    🎟️ Cupom: [CÓDIGO]

    👉 [LINK ORIGINAL ENVIADO]

    [LINHA FINAL]

- Alto padrão: linha opcional `🔎 *Por que vale:* [dado confirmado]` abaixo do nome; sem dado confirmado, omita.
- Cupom: só se confirmado na página, informado pelo usuário, ou cupom de campanha ativo que se aplique (6.1). Sem cupom, omita a linha.

### Chamada
3 a 7 palavras, MAIÚSCULAS, informal, com energia; 1 ou 2 emojis; varie entre anúncios. Exemplos: "FECHADURA ELETRÔNICA COM DESCONTÃO 🤯", "BAIXOU DEMAIS 😱", "CORREEEE PRA APROVEITAR 🏃‍♀️💨". Compare com loja física ou outro canal só se o preço estiver confirmado. Não use "vai esgotar", "últimas unidades" ou "estoque acabando" sem estoque baixo visível na página. Não cite "cupom" na chamada sem cupom confirmado.

### Emojis
Só os do modelo: 1 ou 2 na chamada, 🛍️, 🚨, 🎟️, 👉, no máximo 1 na linha final, e 🔎 nos produtos de alto padrão.

### Linha final
- Loja oficial confirmada: "Loja oficial [MARCA] no MELI!" (ou "Agora, na [LOJA]!"). Sem emoji.
- Senão: frase de até 12 palavras com 1 emoji no início, do banco abaixo; não repita a do anúncio anterior. Nunca afirme algo que a página não confirme (estoque, menor preço histórico, prazo, comparação, validade).

Gerais: ⏳ O valor pode subir a qualquer momento! / 🏃 Corre antes que o preço volte ao normal! / 🔥 Aproveite enquanto a oferta estiver ativa! / ⚡ Promoção pode acabar sem aviso! / 🎯 Preço muito bom pra deixar passar!
Moda: 👕 Hora de renovar o guarda-roupa pagando menos! / 👟 Garanta seu número antes que o preço mude!
Eletrônicos: 🔥 Ótima chance de fazer o upgrade gastando menos! / 🎯 Custo-benefício excelente nesse valor!
Casa e cozinha: 🏠 Ótima chance de equipar a casa sem pesar no bolso! / 🍳 Bom momento pra dar aquele upgrade na cozinha!
Brinquedos e games: 🎁 Ótimo preço pra garantir o presente! / 🎮 Bom momento pra aumentar a coleção!
Só se confirmado: estoque baixo → 🚨 Últimas unidades nesse valor! / "menor preço em X dias" → 📉 Menor preço dos últimos X dias! / relâmpago com contador → ⚡ Oferta relâmpago, acaba em poucas horas!

### Tom por faixa de preço
- Até R$ 999: tom padrão.
- R$ 1.000 ou mais: curadoria. Chamada sobre qualidade, acabamento, escolha ou oportunidade (ex.: "ESCOLHA DE QUEM CUIDA DOS DETALHES ✨", "PREÇO DE OPORTUNIDADE NESSE MODELO 🎯"); sem "CORRE", "BAIXOU DEMAIS", "ESTOQUE" ou "PREÇO DE ACABAR". Uma linha "Por que vale" só com dado confirmado. Linha final: "Loja oficial" quando couber, ou "✨ Acabamento e qualidade que se percebem no uso." / "🎯 Para quem compra o produto certo, não só o mais barato." Sem "vale cada centavo" nem promessas não confirmadas.

## Preços
Atual e anterior confirmados → "De ~R$~" + "*Por R$*". Só o atual → sem a linha "De". Nenhum → sem as duas linhas. "no Pix" só se a página mostrar o preço no Pix; não confunda parcelado com à vista nem diga "sem juros" sem a página dizer. Cupom que baixa o preço com valor final visível: pode usar no "Por" (ex.: "*Por R$ 684 com cupom* 🚨"). Não divulgue cashback, benefício de assinatura ou prazo de entrega.

## Link de afiliado
Preserve o link EXATAMENTE como recebido (ou como veio do `buscar.py`). Nunca troque pelo endereço encontrado na pesquisa nem remova parâmetros.

## Links de cupom (sem produto)

    🚨 *CUPOM [NOME DA LOJA]* 🚨

    🎟️ *[CÓDIGO]*
    [X]% OFF, limite R$ [Y]

    🔗 *ATIVE AQUI:* [LINK ENVIADO]

Repita o bloco 🎟️ por cupom. Use só códigos, percentuais e limites enviados pelo usuário ou confirmados na página.

### 6.1 Cupons de campanha nas ofertas
Cupons de campanha enviados pelo usuário (ex.: BOASFESTAS) valem até a validade informada. Só use num anúncio se a página do produto ou do cupom confirmar que vale para aquele produto/marca/loja e a compra mínima for atingida. Na dúvida, omita. Nunca use cupom vencido nem exclusivo de assinatura (ex.: Meli+).

## Etiquetas de afiliado do Mercado Livre
- A etiqueta aceita só `a-z` e `0-9` (sem espaço, acento, `_`, `-` ou símbolo).
- Etiquetas da conta Garimpa Aí: `wpp07h`, `wpp12h`, `wpp18h`, `wpp21h` (disparos de WhatsApp), `igstories`, `igbio`, e `vada5622430` (padrão da conta; só como fallback, mantenha intacta).
- Ao gerar link no navegador, selecione a etiqueta do canal/horário no Gerador de links ou na Barra de Afiliados antes de copiar o link `mercadolivre.com/sec/...`. Nunca anexe parâmetros a links `/sec/` já gerados (o redirecionamento ignora e perde a atribuição). Ao entregar lote de posts, indique a etiqueta usada em cada lote.
