# OFFsets – Gestor da coleção Lego

App web (GitHub Pages) para gerir os sets Lego da coleção pessoal e os que estão para venda.
Os dados ficam guardados no próprio dispositivo (localStorage). Liga-se à API do Rebrickable para preencher automaticamente nome, tema, subtema, ano, número de peças, minifiguras e imagem do set.

## Publicar
1. Cria um repositório (ex.: `OFFsets`) na conta OFFbricks-Ai.
2. Envia todos os ficheiros deste zip para a raiz do repositório.
3. O logótipo Off Bricks do rodapé já vem incluído (`logo-offbricks.png` e `logo-offbricks-claro.png` para o modo escuro).
4. Settings → Pages → Branch `main` / pasta `/ (root)` → Save.
5. Abre `https://offbricks-ai.github.io/OFFsets/` e, nas Definições (roda dentada), cola a chave da API do Rebrickable.

## Preço no lançamento (Brickset, via Cloudflare)
O Brickset não deixa a app ligar-se diretamente a partir do navegador, por isso usa-se um pequeno intermediário gratuito na Cloudflare (ficheiro `brickset-worker.js`). A chave do Brickset fica guardada na Cloudflare e não na app.

1. Criar conta gratuita em https://dash.cloudflare.com
2. Workers & Pages → Create → Worker ("Hello World") → nome `offsets-brickset` → Deploy.
3. Edit code → apagar tudo → colar o conteúdo de `brickset-worker.js` → Deploy.
4. Settings → Variables and Secrets → Add → tipo **Secret**, nome `BRICKSET_KEY`, valor = chave do Brickset → Deploy.
5. Copiar o endereço do worker (ex.: `https://offsets-brickset.NOME.workers.dev`).
6. Testar no navegador: abrir esse endereço com `?method=checkKey` no fim. Deve aparecer `"status":"success"`.
7. Na app: Definições → "Endereço do intermediário (Cloudflare)" → colar o endereço → Guardar e testar.

O intermediário só aceita pedidos de `https://offbricks-ai.github.io` (linha `ORIGENS` no início do ficheiro) e guarda as respostas 30 dias para poupar as 100 pesquisas diárias.

## Minifiguras
Ao procurar um set no Rebrickable, a app guarda a lista das minifiguras. Na ficha pode marcar-se as que faltam. O separador Minifiguras mostra todas as minifiguras da coleção, com a quantidade e os sets de onde vêm. Para os sets registados antes, usar "Ir buscar minifiguras" (no separador Minifiguras ou nas Definições).

## Nova versão
Ao mudar a app, atualizar o número em três sítios: `VERSION` no `index.html`, `CACHE` no `sw.js` e `version.json`.
A app avisa quando há versão nova e propõe atualizar.

## Cópias de segurança
Definições → Exportar (JSON) para guardar; Importar JSON para repor ou passar para outro dispositivo. Também exporta CSV para Excel.
