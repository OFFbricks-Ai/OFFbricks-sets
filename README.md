# OFFsets – Gestor da coleção Lego

App web (GitHub Pages) para gerir os sets Lego da coleção pessoal e os que estão para venda.
Os dados ficam guardados no próprio dispositivo (localStorage). Liga-se à API do Rebrickable para preencher automaticamente nome, tema, subtema, ano, número de peças, minifiguras e imagem do set.

## Publicar
1. Cria um repositório (ex.: `OFFsets`) na conta OFFbricks-Ai.
2. Envia todos os ficheiros deste zip para a raiz do repositório.
3. O logótipo Off Bricks do rodapé já vem incluído (`logo-offbricks.png` e `logo-offbricks-claro.png` para o modo escuro).
4. Settings → Pages → Branch `main` / pasta `/ (root)` → Save.
5. Abre `https://offbricks-ai.github.io/OFFsets/` e, nas Definições (roda dentada), cola a chave da API do Rebrickable.

## Preço oficial (opcional)
Nas Definições pode colar-se uma chave da API do Brickset (gratuita, pedida em brickset.com depois de iniciar sessão; 100 pesquisas por dia). Ao procurar um set, a app preenche o "Preço no lançamento" com o preço da LEGO Alemanha (€), se o campo estiver vazio.

## Minifiguras
Ao procurar um set no Rebrickable, a app guarda a lista das minifiguras. Na ficha pode marcar-se as que faltam. O separador Minifiguras mostra todas as minifiguras da coleção, com a quantidade e os sets de onde vêm. Para os sets registados antes, usar "Ir buscar minifiguras" (no separador Minifiguras ou nas Definições).

## Nova versão
Ao mudar a app, atualizar o número em três sítios: `VERSION` no `index.html`, `CACHE` no `sw.js` e `version.json`.
A app avisa quando há versão nova e propõe atualizar.

## Cópias de segurança
Definições → Exportar (JSON) para guardar; Importar JSON para repor ou passar para outro dispositivo. Também exporta CSV para Excel.
