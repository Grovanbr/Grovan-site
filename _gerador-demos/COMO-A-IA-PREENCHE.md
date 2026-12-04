# Como a IA preenche uma empresa

Cada empresa é um arquivo `.json` na pasta `empresas`. O Claude preenche esse arquivo; o Gerador monta o site.

## Pedido para colar no Claude

> Preencha um arquivo JSON do Gerador de Demos da Grovan para a empresa abaixo.
> Use só o que for público (Google, Instagram, site antigo). Onde não souber, deixe o campo de fora.
> Os preços são de exemplo: use valores comuns na região.
> Escolha o kit: loja, salao, restaurante, oficina ou clinica.
> Empresa: NOME, CIDADE, INSTAGRAM, O QUE VENDE

## Campos

| Campo | Para que serve | Exemplo |
|---|---|---|
| kit | Qual modelo usar | `loja` |
| nome | Nome completo | `Casa das Velas` |
| nome_curto | Nome no logo (opcional) | `Casa das Velas` |
| subtitulo | Linha embaixo do nome (salão, oficina, clínica) | `Beauty Studio` |
| cidade | Cidade - UF | `Botucatu - SP` |
| endereco, bairro | Opcionais | `Rua X, 100`, `Centro` |
| instagram | Opcional | `@casadasvelas` |
| telefone | Só a oficina mostra | `(64) 99999-0000` |
| cor | Cor da marca | `#8A5A3B` |
| chamada | Frase pequena acima do título | `Feitas à mão em Botucatu` |
| titulo | Título grande | `Velas e aromas para a sua casa` |
| texto | Texto curto do topo (loja, restaurante) | |
| aviso | Faixa no topo da loja | `Entrega na cidade` |
| nota_google | Só a oficina mostra | `4,9` |
| horarios | Lista | `["Seg a sex: 9h às 18h"]` |
| contato | Nome de quem atende (entra na mensagem do WhatsApp) | |
| itens | Produtos ou serviços | veja abaixo |

### itens

- **loja**: `cat`, `nome`, `preco`, `desc`, e se quiser `de` (preço riscado), `tag` (selo), `opcoes` (lista de tamanhos), `foto`
- **salao**: `cat`, `nome`, `preco`
- **restaurante**: `cat`, `nome`, `desc`, `preco`, `foto` ou `emoji`
- **oficina**: `nome`, `preco`, `preco_max`
- **clinica**: não usa itens (mantém as especialidades do modelo)

Fotos que já existem nos kits:
- loja: vela1, vela2, vela3, vela4, dif1, dif3, sab1, sab2, presente1 (também `foto_capa`)
- restaurante: classico, bacon, duplo, veggie, fritas, onion, refri, suco

Sem foto, a loja mostra um ícone na cor da marca.
