# Teoria de jogo do dono

*Fonte: o dono, 2026-09-27 (2 rondas). Tratada como verdade do projeto; **não validada por nós** (o dono afirma resultados comprovados).*
*Regra: este ficheiro só muda quando o dono o disser. Não "otimizar" nem corrigir a teoria.*
*Implementação: `src/osmbot/theory/` e `src/osmbot/training/`. Pontos ainda por confirmar: **[?]**. Suposições nossas: **[S]**.*

## 1. Escolha de formação

**Regra atual (dono, 2026-10-13, depois da análise de 272 jogos das 2 ligas; substitui a de 2026-09-27):**

| Formação | Meio-campo | Quando |
|---|---|---|
| **4-3-3 A** | Leva **MCO** (médio centro ofensivo) | **Sempre**, exceto contra um adversário claramente mais forte. Com os melhores planteis da liga, é quase sempre |
| **5 defesas** (5-3-2, 5-2-3, 5-4-1) | O dono escolhe a que serve aos jogadores | Adversário **mais forte**, por qualquer margem (dono, 2026-10-14; antes: mais de 5 %). **Claramente mais forte** (> 12 %, D-074; antes [S] 5 %): **o 5-2-3 ou o 5-4-1**, em casa ou fora; nenhum 4-3-3 (dono, 2026-10-26, D-070; o 5-4-1 a 2026-11-09, D-098: "aceita os dois", tier A do autor como o 5-2-3 e mais gente atrás da bola) |
| 4-3-3 B | Leva **MCD** (médio centro defensivo) | **Fora de casa é a regra** em vez do A (dono, 2026-10-25); o A também serve fora quando o dono é **claramente mais forte**. Em casa não é a regra, mas **também serve** (verde, com nota; dono, 2026-10-26) |

**Porquê (os números, `WORKLOG.md` 2026-10-13):** pontos por jogo com a mesma diferença de força e o mesmo local: o 4-3-3 A foi o melhor em casa e fora, sendo mais forte (2,78 casa / 2,25 fora) ou parecido (2,41 / 1,33). O 4-3-3 B fora sendo mais forte deu 2,75, mas em 12 jogos quase todos de um clube do dono muito mais forte: não chega para concluir. O 5-3-2 sendo mais fraco: 3 vitórias em 3 jogos, só jogos do dono (os outros clubes quase não o usam). A força pesa muito mais do que a formação; e o banco também (um suplente fraco a entrar por lesão custou um empate).

Implementado em `choose_formation(my_rating, opp_rating, *, stronger_pct=0)`: adversário mais forte → 5 defesas; igual ou mais fraco → 4-3-3 A. O aviso do pré-jogo aceita qualquer formação de 5 defesas.

**4-3-3 B fora de casa (dono, 2026-10-25; OSMPro Dicas §9):** fora de casa (não em campo neutro), quando o adversário não é mais forte, a regra é o **4-3-3 B**. O 4-3-3 A fica amarelo ("devia ser 4-3-3 B (fora de casa)"), exceto quando o dono é **claramente mais forte**: aí os dois estão certos, e o A mostra uma nota ao passar o rato ("4-3-3 A aceite: fora, mas claramente mais forte (+N %)"). Se a leitura da força falhar (raro: desde 2026-10-25 há sempre a estimativa), pede o B, como em casa pede o A. Contra um adversário mais forte continuam as 5 defesas; sem extremos em forma continua o 4-4-2 B. **"Claramente mais forte" = mais de 12 %** de força (com bónus e casa, `match_strength`; D-074, 2026-10-28, medido em 572 jogos: até 12 % o mais forte ainda perde ~1 em 4, a partir daí 12 %; antes [S] 5 %). **Porquê** (`DISCOVERY.md` §3, 516 jogos de todos os clubes): fora, o 4-3-3 B deu 2,33 pontos por jogo contra 1,08 do A com forças parecidas (9 jogos) e 2,88 contra 2,46 sendo mais forte (24 jogos). **[S]** É pouca amostra nas forças parecidas; voltar a medir com mais jogos.

**Sem extremos em forma → 4-4-2 B (dono, 2026-10-14):** o 4-3-3 A precisa de **1 EE e 1 ED** (posição específica) em forma: condição ≥ 80 % (§16), sem lesão nem castigo, no plantel todo (titulares ou banco). Se faltar um dos lados, o **4-4-2 B** (2 PL, sem extremos) conta como certo em vez do 4-3-3 A; outra formação continua a dar aviso (alargado a 2026-10-27: também 5-3-2 e 3-5-2, ver abaixo). Na janela o passo "Onze" fica **verde** com uma nota ao passar o rato ("4-4-2 B aceite: sem ED em forma (…)"). Só quando a regra da força diz 4-3-3 A; contra um mais forte continuam as 5 defesas.

**Sem laterais ou extremos em forma (dono, 2026-10-27, D-072; alarga o parágrafo de cima):** com a regra a pedir um 4-3-3 (adversário **não mais forte**), se um lado não tem ninguém em forma no plantel todo:
- sem **DE ou DD** → servem o **3-4-3** e o **3-5-2** (3 DC, sem laterais);
- sem **EE ou ED** → servem o **4-4-2 B**, o **5-3-2** e o **3-5-2** (2 PL);
- só conta a que não precisa de quem falta: sem laterais **e** sem extremos, só o 3-5-2.
- **Em forma:** condição ≥ 80 %, sem lesão nem castigo. O "a poupar" do §16 **não conta** para decidir se uma formação dá (dono, 2026-11-10, D-101; antes contava ≥ 84 %).
- Na janela: a formação aceite fica **verde** com nota ("3-4-3 aceite: sem DD em forma (James 76 %)"); um 4-3-3 com o lado em falta fica **amarelo** com a sugestão ("Formação 4-3-3 A sem DD em forma (…): serve 3-4-3 ou 3-5-2"). Contra um mais forte continuam as 5 defesas.
- Um lado de laterais **sem ninguém no plantel** conta como sem ninguém em forma: o dono **nunca** cobre um lateral com um DC; põe os centrais a jogar num 3-4-3 ou 3-5-2 (dono, 2026-10-29; substitui a [S] de 2026-10-27 "o dono cobre-o com um DC"). Um lado de extremos sem ninguém conta, como antes.

**Só sugerir formações que o plantel consegue jogar (dono, 2026-10-29; alarga os dois parágrafos de cima a todas as posições):** a formação pedida (no passo "Onze" e no "Se mudares para…" da tática) tem de ter, para cada lugar de **extremo (EE, ED), lateral (DE, DD), MCO e MCD**, um jogador **em forma** dessa posição específica, no plantel todo (titulares ou banco); dois lugares iguais (p. ex. 2 MCO no 3-5-2) pedem dois. Com 5 defesas, também os DC (abaixo). Implementado em `theory/lineup._plan` (D-077). **[S]** Os outros lugares (GR, DC nas 4 defesas, MC, ME, MD, PL) não se verificam: são os que o dono costuma ter de sobra ou cobre de propósito.
- **Em forma** é o mesmo de cima: condição ≥ 80 %, sem lesão nem castigo. Os cansados não contam; os "a poupar" (§16) contam como em forma (D-101).
- *Porquê (D-101):* SV Ried, 2026-11-10, em casa contra o Austria Vienna antes do Rapid fora: o Laimer (83 %, o **único DD**) contava como fora de forma; nenhuma formação de 4 defesas servia e o passo "Onze" ficava amarelo ("devia ser 4-3-3 A, mas…") com o 4-4-2 B, que joga com o Laimer. Poupar fica nas notas do banco e na linha dos cansados.
- O 4-3-3 A precisa de um **MCO**; o 4-3-3 B de um **MCD**. Sem MCO em forma, o **4-3-3 B** conta como certo em vez do A (verde, com nota "4-3-3 B aceite: sem MCO em forma (…)"); sem MCD em forma, fora de casa, o A em vez do B.
- Motivo: na taça contra o LASK Linz (2026-10-29) o pré-jogo pediu o 4-3-3 A ao SV Ried, que não tinha nenhum MCO no plantel.
- **Sem MCO nem MCD em forma** (raro: o dono costuma ter um dos dois): o bot avisa e sugere arranjar um: **mercado** (SALE da posição, §7.6), **olheiro**, ou a carta **"mudar posição"** do inventário (troca de posição universal, §7). **Só sugestão:** comprar, mandar o olheiro e usar itens são escritas (regra 5). Até lá pede uma formação **só com MC no meio** (dono, 2026-10-29): **1.º o 5-2-3 A** (2 MC; se houver as 5 defesas como abaixo e EE e ED em forma; tier A do autor, instruções no §2); **senão o 4-2-4** (2 MC; sem instruções nem dados nossos, o autor "não recomendo em situação alguma", barras [S] no §2).
- **5 defesas** (contra um adversário mais forte, §1): só se pedem com **pelo menos 7 defesas no plantel** (5 titulares + 2 no banco) e, desses, **5 em forma nas posições certas: 3 DC, 1 DE e 1 DD**; os cansados ou a poupar podem ficar no banco (dono, 2026-10-29). Com menos, ficam as formações de 4 ou 3 defesas que o plantel consegue jogar, com a nota "Sem 5 defesas contra um mais forte: …". Entre as 5 defesas, só se pede a que tem os outros lugares cobertos (p. ex. o 5-2-3 precisa de EE e ED em forma; o 5-3-2 de um MCO). **[S]** Claramente mais forte sem poder jogar o 5-2-3: serve qualquer 5 defesas que o plantel consiga jogar (nota "5-4-1 aceite: sem EE em forma (…)").

**Humano que já nos defrontou: conta o que jogou contra nós (dono, 2026-11-10; D-100).** Contra um treinador humano, a formação e o estágio dele são os do seu **último jogo oficial (liga ou taça) contra o nosso clube** nesta liga (`logs/*/jogos`), e não os do relatório do analista. **Porquê:** o Sabah jogou 4-3-3 sem estágio nos outros 20 jogos da época e **5-2-3 com estágio nos 3 contra o Qarabag** (semanas 12, 17 e 24: 3 derrotas, forças sempre a menos de 12 %, o título perdido por 6 pontos); o relatório do analista dizia 4-3-3 sem estágio.
- **Estágio: não se assume** (dono, 2026-11-26, D-123: "o estágio é circunstancial"). O estágio desse jogo só aparece na nota; não entra na força dele. *Histórico:* de 2026-11-10 a 2026-11-26 somava-se o `CampBoostPercentage` (D-100).
- **Contra o 5-2-3 dele → 5-3-2** (contra-ataque, instruções do §2), quando nenhum lado é claramente mais forte (> 12 %, D-074) e o plantel o consegue jogar. É a contra-tática do autor (`OSMPro/_kb/sintese/osmproworld.md`: contra o 5-2-3, o 5-3-2; o 5-2-3 é "fraco contra outras táticas de contra-ataque"). Nós claramente mais fortes: fica o 4-3-3, com **passe** (as 5 defesas dele contam como contra-ataque, D-092); nos registos de toda a liga o 4-3-3 deu 2,00 pts/jogo contra o 5-2-3 nesse caso (10 jogos). Ele claramente mais forte: fica a D-098 (5-2-3 ou 5-4-1).
- O passo "Onze" diz de onde vem: "Contra nós jogou 5-2-3 com estágio (liga, semana 24)".
- **[S]** Nenhum jogo nosso de 5-3-2 contra 5-2-3 ainda: medir na verificação semanal (`vs523`). Só o último jogo contra nós; se o clube mudar de treinador, esse jogo pode já não dizer nada.

**Humano que nunca nos jogou: conta o provável onze (dono, 2026-11-18; D-108).** Sem jogo oficial dele contra nós, a formação que conta é a do **provável onze** (a do cartão, vinda do último jogo dele). Se for **5-2-3** e nenhum lado for claramente mais forte (> 12 %): o "Onze" aceita **o 5-3-2 ou o 4-3-3** (o 5-3-2 primeiro; formação do dono verde com nota). Com um jogo real contra nós, vale só a D-100. Claramente mais forte de qualquer lado: como acima. O provável onze não conta como contra-ataque dele na tática. **Defesas (dono, 2026-11-18; D-109):** para este 5-3-2 chegam 5 defesas em forma (3 DC, 1 DE, 1 DD); os 7 do plantel não são condição aqui, e o banco curto fica amarelo no passo "Banco". **[S]** O 5-3-2 não tem jogos medidos; medir o `vs523` na verificação semanal, incluindo estes jogos (formação provável contra a que jogou).

**Casa pelo relvado (dono, 2026-11-03; D-090):** a vantagem de casa deixa de ser 5 % para todos: o nosso relvado pelo nosso estádio (nível 0–3 → +0/2/4/6 %), o dele pelo relatório do analista (`stadiumPitchBonus`; desta jornada ou o último guardado em `logs/`). Sem nada, 5 % **[S]**.

**"Mais forte" conta os bónus do jogo e a casa (dono, 2026-10-14; `match_strength`):** força = rating da equipa × (1 + bónus %) × 1,05 para quem joga em casa. **Adversário em treino secreto (dono, 2026-11-02):** somam-se-lhe o treino secreto e o estágio. **[S]** O estágio não se vê e pode não existir; a janela diz que é suposição. Porquê: taça de 2026-11-02, a janela via 140 contra 105 e o jogo deu 716 contra 779.
- **Bónus:** os de cada lado somam-se, como o jogo os mostra no círculo ao lado do emblema ("+3 %"). Do dono: sequência de logins (`matchBoost`) + estágio (`CampBoostPercentage`, 25 %) e treino secreto (`SecretBoostPercentage`, 2 %) quando marcados. Do adversário: só os logins, depois da análise e só com treinador humano (como o site); o estágio e o treino secreto dele não se veem.
- **Quanto vale o estágio (dono, 2026-10-24; fechada a 2026-10-25: "não muda nada a nossa teoria").** O dono estranhou que o estágio desse 4-3-3 A fora contra o 1.º com o plantel muito mais forte. Os registos (`DISCOVERY.md` §3, 12 jogos) mostram que o estágio ajuda (8 V, 3 E, 1 D), mas não chegam para dizer quanto: não provam os 25 % e a força do jogo não o inclui. A regra fica como está (o código soma os 25 %) até haver mais jogos com estágio só de um lado; o dono decide a formação nesses jogos.
- **Onze do adversário com um buraco (dono, 2026-10-24):** depois da análise, se o adversário tem **menos de 11 titulares** (um lugar vazio), a força dele é a dos **seus melhores num 4-3-3**, como antes da análise no §16 (pode preencher o lugar antes do jogo). Antes, o buraco fazia o bot tratá-lo como "sem análise" e pedir o 4-3-3 A contra um clube muito mais forte.
- **Onze provável antes da análise (dono, 2026-11-03; substitui o palpite do 4-3-3 abaixo, que fica só sem jogos oficiais, ex.: pré-época):** a força estimada do adversário é a **média do seu onze provável**, e a janela mostra esse onze no campo ao passar o rato no círculo; os dois números batem certo ("tem que bater certo os 2"). Onze provável = os titulares do **último jogo oficial**, salvo se esse onze ficou **mais de 5 % abaixo do melhor dos últimos 5** (estava a poupar jogadores, talvez para nós): então o anterior, e assim por diante. Um titular que **saiu do clube ou está fora** (lesão, castigo) dá o lugar ao **melhor livre do plantel na mesma posição** (a posição do lugar vem da formação desse jogo), marcado "troca". Sem ninguém livre nessa posição, o **melhor livre de qualquer posição**, com a nota do lugar (dono, 2026-11-03, D-088: "não pode dar uma tática de 10"); só fica buraco ("falta 1") se o plantel não tiver 11 disponíveis. **Contra o computador** usa-se sempre o último jogo, sem procurar se poupou (dono, 2026-11-03: "é um bot, não vamos assumir grandes probabilidades"); os cansados não saem. **No campo** cada jogador fica no lado e com o nome do **lugar** da formação (A/B, a do jogo ou a do analista), não da sua própria posição: o jogo numera os lugares por ordem (p. ex. DE, DC, DC, DD) e um DD pode jogar no lugar de DE. Depois da análise, o círculo continua com o número do jogo e o campo mostra o onze real dele. **[S]** 5 % e 5 jogos; a média usa os ratings de hoje.
- **Antes da análise (dono, 2026-10-25; substitui "antes da análise, só 4-3-3 A"):** a força do adversário é **estimada** pelos **seus melhores num 4-3-3** (a mesma conta do §16), sem os bónus de login dele (só se veem depois da análise). A regra da formação usa-a logo: contra um adversário mais forte pede 5 defesas sem ser preciso analisar. **A análise não é obrigatória;** quando é feita, a força passa a ser a do onze real dele, com os bónus que se veem, e o bot relê-a logo. Motivo: o dono pôs o 5-2-3 fora contra um clube claramente mais forte (melhores 92 contra 88) e o cartão pedia o 4-3-3 A só por faltar a análise. **[S]** O palpite do 4-3-3 erra se o adversário não jogar com os melhores (`board/info.opponent_rating`). **Exceção (dono, 2026-11-20, D-115):** fora de casa, contra um **humano** ainda sem análise, com a nossa força **não mais de 5 % acima** da estimativa [S], o **5-2-3** serve também (verde, com nota), porque os bónus de login dele ainda não estão na conta. **Alargada (dono, 2026-12-01, D-125):** fora de casa, com forças parecidas (nenhum lado claramente mais forte, ≤ 12 %), **qualquer 5 defesas** que o plantel consiga jogar (5-2-3, 5-3-2, 5-4-1) serve sempre (verde, com nota "5-3-2 aceite: fora e forças parecidas"). Antes e depois da análise, humano ou computador; chegam 5 defesas em forma (3 DC, 1 DE, 1 DD), como na D-109 (confirmado pelo dono). Contém a D-115.
- **Casa:** +5 % para quem joga em casa; nada em campo neutro.
- **[S] Os 5 % de casa** são a média medida nos 272 jogos (2026-10-13), com o campo de cada estádio lá dentro sem o separar. O campo dá "+X % home advantage" por nível (0/2/4/6 %; FC Van nível 2 = +4 %), mas o estádio dos outros não se lê (403). **Nota para mais tarde:** voltar a medir a vantagem de casa pelos registos dos jogos (`logs/*/jogos`), e ver se bate com os 5 % ou se depende do nível do campo (pelo menos nos jogos do dono, cujo campo se conhece).

- *Histórico:* de 2026-10-13 a 2026-10-14 a margem era **mais de 5 %** (medida na força do jogo dos 272 jogos) e só o 5-3-2 contava. O dono mudou para "só mais forte" porque varia entre as táticas de 5 defesas consoante os jogadores (D-049).
- *Histórico:* até 2026-10-13 a regra era: mais forte → 4-3-3 A; parecido (±2 pontos de rating) ou fora em jogos equilibrados → 4-3-3 B; adversário mais forte por mais de 2 → 5-3-2.
- **Casa e fora:** o local do jogo continua a não entrar na regra. Os dados mostram que jogar em casa vale ~5 % de força (proposta ao dono, por decidir: tratar o adversário como 5 % mais forte fora de casa). **Pouco relevante na prática:** o dono faz as táticas manualmente (não é para automatizar, ver §6 do histórico/cont. 6).
- **Rating da equipa (resolvido):** vem da **média do plantel de 0 a 100 em rating** que o jogo mostra **antes de cada jogo** (não é o preço). Ver §11. Na API: a média do `statAtt`/`statOvr`/`statDef` (o principal de cada posição) dos melhores por posição na formação (`DISCOVERY.md`, 2026-10-13; é a mesma conta do código do site, `getAverageLineupStrength`).

**Confronto direto (dono, 2026-10-08):** um jogo contra um clube que está **a 1 ou 2 lugares** do do dono na classificação, acima ou abaixo. São os jogos que o dono gosta de ver ele próprio nas últimas horas (§6). O quadro marca-os com um símbolo de perigo (D-026).

## 2. Instruções por formação

**Estilo de jogo do 4-3-3 pelo dele, contra humanos (dono, 2026-11-03/04; D-092, substitui a variação de D-091):** os humanos jogam a formação do relatório do analista em 94 % dos jogos (`DISCOVERY.md` §3). Contra um humano: **em contra-ataque ou remate à vista → passe** (a arma do autor contra contra-ataques, Táticas ponto 7; o remate à vista acrescentado pelo dono a 2026-11-04, D-093, OSMPro: "pelas alas (ou passe contra remate à vista e contra-ataque)", `osmproworld.md`, CwovcwUFSA0); **em qualquer outro estilo → alas** (80 % dos 4-3-3 do autor; +0,23 pts/jogo na liga toda). O estilo dele vem do **relatório desta jornada**; sem ele, dos **últimos relatórios** guardados em `logs/*/analista` (dono: "usar os últimos relatórios"): o mais frequente dos últimos 5 **[S]**, empate para o mais recente. O passo só avisa quando o nosso estilo tem de mudar ("Estilo de jogo: X, devia ser Y"); não mostra o estilo dele (dono, 2026-11-05: "não precisa mostrar nada disso"). Sem relatório nenhum, ou contra o computador, fica "passe ou alas". A variação à sorte de D-091 saiu (2026-11-04): nada nos registos mostra os humanos a adaptarem-se à nossa tática.

*Revisto pelo dono a 2026-10-28 (D-073; OSMPro, Táticas ponto 6): "tudo como o autor, desde que não contradiga funcionalidades que temos atualmente". Fontes: `OSMPro/_kb/sintese/taticas.md` §3–§5. Antes o §2 só tinha o 4-3-3 (avançados a apoiar o meio, médios a manter posições, sem fora de jogo) e o 5-3-2 (estilo [S: 30]).*

**O que não muda por ser "como o autor"** (choca com o que já existe): o desarme continua pelo árbitro (§3; o autor ajusta-o à pressão e no 3-4-3 usa normal); as barras do 4-3-3 ficam em 60–80 (o autor vai até 100); a formação continua a ser a do §1 (D-049, D-070, D-072).

| Formação | Plano de jogo | Defesa | Médios | Avançados | Pressão | Estilo | Temporização | Marcação | Fora de jogo |
|---|---|---|---|---|---|---|---|---|---|
| **4-3-3** (A e B) | passe **ou** alas (ver abaixo) | atrás | ajudar a defesa; **neutros** contra 4-5-1 ou remate à vista | atacar; apoiar o meio também serve com avançados defensivos | 60–80 (~75) | 60–80 (~75) | 60–80 (~75) | zona | **não** (D-094, 2026-11-05) |
| **5-3-2** | contra-ataque | atrás | ajudar a defesa | atacar | 20–40 (~30) | pela força (ver abaixo) | 60–80 (~75) | zona | não |
| **5-2-3** | contra-ataque | atrás | ajudar a defesa | atacar (B: apoiar o meio) | 20–40 (~35) | pela força | 60–80 (~75) | zona | não |
| **5-4-1** A | contra-ataque | atrás | ajudar a defesa | atacar; apoiar o meio com avançado defensivo | 20–40 (~30) | pela força | 60–80 (~75) | zona | não |
| **5-4-1** B | remate à vista | atrás | neutros; **ajudar a defesa contra 4-3-3** (D-102) | atacar; apoiar o meio com avançado defensivo | 20–40 (~30) | pela força | 60–80 (~75) | zona | não |
| **4-4-2 B** | passe | atrás | neutros | apoiar o meio | 40–60 (~58) | 60–80 (~65) | 60–80 (~70) | zona | não |
| **4-4-2 B** contra contra-ataque | passe (nunca alas) | atrás | pressionar à frente | atacar | 60–80 (~61) | 40–60 (~49) | 60–80 (~72) | zona | não |
| **3-4-3** | alas | atrás | ajudar a defesa; neutros contra 4-5-1 ou remate à vista | atacar; apoiar o meio com avançados defensivos | 60–80 (~75) | 60–80 (~75) | 60–80 (~75) | zona; **individual** contra 3 avançados | sim |
| **3-5-2** casa | passe | atrás | neutros | atacar ou apoiar o meio | 60–80 (~62) | 40–60 (~55) | 60–80 (~70) | zona | sim |
| **3-5-2** fora | remate à vista | atrás | ajudar a defesa | atacar ou apoiar o meio | 20–40 (~35) | 20–40 (~30) | 60–80 (~70) | zona | sim ou não |
| **4-2-4** [S] | bola longa | atrás | ajudar a defesa | atacar | 80–100 (~85) | 60–80 (~75) | 60–80 (~75) | individual | não |

- **Estilo nas 5 defesas, pela força** (autor: ~40 contra um igual, 10–15 contra um muito melhor): adversário mais forte até 12 % → **20–40 (~35)**; claramente mais forte (> 12 %, D-074, onde só servem o 5-2-3 e o 5-4-1, D-070, D-098) → **0–20 (~15)**. Substitui o [S: 30].
- **4-4-2 B contra contra-ataque** (dono, 2026-10-30, D-079): a tática do autor, lida no ecrã do vídeo (9wEpMh4wUk4): 4 vitórias seguidas, "sempre contra táticas de contra-ataque"; perdeu quando pôs alas por engano. Só depois da análise mostrar o adversário em contra-ataque; antes, ou contra outro estilo, a linha de cima.
- **Avançados defensivos** (autor, 10 vídeos): extremo com ~40 de defesa, PL com ≥ 20. **[S]** Todos os avançados do onze acima disso.
- **Médios e marcação pela formação do adversário:** só se sabe depois da análise (onze dele visível; a formação deduz-se pelas posições). Antes da análise vale a primeira opção (ajudar a defesa; zona).
- **5-4-1 B contra o 4-3-3 dele: médios a ajudar a defesa** (dono, 2026-11-12, D-102). A dica do autor "contra 4-3-3, médios a ajudar a defesa" (`OSMPro/_kb/sintese/dicas.md`, nomeia o 5-4-1) aplicada ao 5-4-1 B, cujos neutros são a montagem base. A formação dele: a do último jogo contra nós (D-100) ou a do relatório desta análise; antes da análise, neutros.
- **Fora de jogo no 4-3-3: nunca** (dono, 2026-11-05, D-094; substitui "sim sendo claramente mais forte, senão sim ou não", do autor). Nos registos dos 4 clubes, claramente mais fortes: sem armadilha 31 vitórias em 31 (0,10 golos sofridos por jogo); com ela 16 vitórias e 3 empates em 19 (0,42), os 3 únicos jogos não ganhos (o último, KV Mechelen 2-2 em casa com 24 % a mais). Até 12 % mais fortes: 2,6 pontos por jogo sem ela (10 jogos) e 1,4 com ela (5). **[S]** Amostra curta; mais fracos, quase sem jogos. As outras formações ficam como estão (sem dados).
- **"Claramente mais forte"** é o do §1 (força do jogo, com bónus e casa, > 12 %, D-074).
- **4-2-4 [S]** (dono, 2026-10-29: "com barras"): só o recurso sem MCO nem MCD (§1). Linha tirada do 4-2-4 B **experimental** do autor (3 vitórias e 1 empate, só em amigáveis; `OSMPro/_kb/notas`): bola longa, médios a proteger a defesa, avançados a atacar, pressão alta, ofensivo, rápido, individual, sem fora de jogo. O "desarme extremo" dele não entra: o desarme continua pelo árbitro (§3). "Defesa atrás" é nossa (o autor não diz). No único jogo a sério (4-2-4 A, bola longa, fora, contra um igual) perdeu 2-1.
- **[S]** 3-5-2 fora: o autor só fala do fora de jogo em casa; servem os dois. 5-4-1 A/B: o autor dá os dois estilos e o bot aceita qualquer 5-4-1 (§1), por isso a regra segue o `formationDetail`.

**Regra dos sliders:** o jogo pede valores fixos; o dono **nunca sai da banda** que define o estilo, mas pode "brincar" dentro dela. O código valida que o valor fica na banda (`Slider`).

**Bandas dos sliders (as três, 0–100):**

| Banda | Pressão | Estilo | Temporização |
|---|---|---|---|
| 0–20 | Não pressionar | Super defensivo | Jogar atrás |
| 20–40 | Equilibrado | Defensivo | Construir de trás para a frente |
| 40–60 | Equilibrado | Neutro | Fazer posse |
| 60–80 | Chegar perto do adversário | Ofensivo | Passes rápidos |
| 80+ | Pressão alta | Tudo ao ataque | Futebol ao primeiro toque |

**Estilo no 4-3-3:** "meio indiferente"; se os **extremos forem muito melhores que o PL** (ponta de lança), joga pelas alas, senão jogo de passe. Implementado como parâmetro `prefer_wings` decidido por quem chama (o código ainda não sabe quem são os extremos).

**[S]** Nas fronteiras entre bandas (20, 40, 60, 80) o dono não especificou a que banda pertence o valor. Os valores por omissão ficam afastados das fronteiras, por isso não afeta.

## 3. Desarme (tackling) — ambas as formações

Sempre o máximo tolerável pelo árbitro. A severidade do árbitro aparece **antes de cada jogo**.

Árbitro: *Muito Rigoroso · Rigoroso · Normal · Brando · Muito Brando*.
Desarme: *Cuidadoso · Normal · Agressivo · Extremo*.

| Árbitro | Desarme |
|---|---|
| Muito Rigoroso | Normal; **Cuidadoso** contra o computador com mais de 30 % de força |
| Rigoroso | Normal *(dono, 2026-11-02: era Agressivo)* |
| Normal, Brando | Agressivo *(regra base; ver "Contexto" abaixo)* |
| Muito Brando | Extremo |

- **Aposta do dono:** com árbitro **Brando**, às vezes arrisca **Extremo** quando **precisa de ganhar** e os plantéis são parecidos. A agressividade parece ajudar a equipa a jogar melhor, mas é um risco. Implementado como `risk_extreme=True`, decidido por quem chama.
- **Contexto (2.ª ronda):** a tabela acima é só a regra base. Num **jogo tranquilo na véspera de um jogo duro**, o dono **não arrisca levar vermelhos** (fica abaixo do máximo). Num **jogo difícil**, talvez use Agressivo. Ou seja, a escolha real depende do jogo seguinte e da dificuldade, não só do árbitro. `choose_tackling` só implementa a regra base; o dono gere isto sozinho.
- *Cuidadoso* só no caso da tabela (dono, 2026-11-02): com essa vantagem ganha-se quase sempre, e um vermelho só pode custar. **[S]** Os 30 % e a amostra (0 vermelhos em 9 jogos) são curtos.
- **Porquê (dono, 2026-11-02):** 12 vermelhos em 41 jogos com árbitros rigorosos, 0 em 61 com os outros, e nenhum ganho visível do Agressivo sobre o Normal (`DISCOVERY.md` §3). **A medir:** verificação por acrescentar em `VERIFICACAO.md`.
- **No jogo (verificado no código do site, 2026-10-13):** o desarme é o campo `style` da tática (0 Cuidadoso, 1 Normal, 2 Agressivo, 3 Extremo); o árbitro do próximo jogo já vem no calendário (`refereeId`) com o seu `strictness` (1 muito rigoroso … 5 muito brando, `DISCOVERY.md`).
- **O que o aviso aceita como certo** (dono, 2026-10-13, §21): muito rigoroso → Normal (Cuidadoso no caso da tabela; aí o Normal fica a amarelo); rigoroso → Normal (2026-11-02); normal → Agressivo; brando e muito brando → Agressivo **ou** Extremo (muito brando: dono, 2026-10-14, "pode ser agressivo, não precisa ser extremo"; antes só Extremo).

## 4. Especialistas (só entre os **titulares**)

| Papel | Regra |
|---|---|
| **Capitão** | O mais **velho**, independentemente do rating. Empate de idade → maior rating |
| **Penáltis** | **Avançado** com mais ataque; um **médio** se tiver **10 ou mais** de ataque acima dele (dono, 2026-10-28; OSMPro Táticas ponto 18: o autor diz 8–12) |
| **Livres** | Qualquer titular com mais ataque |
| **Cantos** | **Médio** com mais ataque; se for o mesmo dos livres, outro médio (abaixo) |

- "Ataque" = estatística de ataque do jogador (`statAtt` no API; confirmado: é o número de ataque do ecrã do jogo, `DISCOVERY.md`).
- "Rating" (no capitão e nos desempates) = *stat principal da posição*: avançado→ataque, médio→overall, defesa e guarda-redes→defesa. **Confirmado** (2026-10-14): é o `statMain` que o próprio jogo usa na força da equipa, e a força calculada assim bate com a do jogo em 3 clubes.
- **Ataque igual (penáltis, livres, cantos; dono, 2026-10-14):** ganha quem tiver **o resto das stats melhor** (overall + defesa). Ex.: Marmoush e Trossard com 111 de ataque; Trossard 73 + 36 contra 65 + 19 → Trossard.
- **[S]** Empates que ainda sobram resolvem-se por maior rating e depois menor id de jogador, para o resultado ser sempre o mesmo.
- Sem titular elegível (ex.: sem avançado) → o código devolve `None` e o chamador decide.
- **Cantos ≠ livres** (dono, 2026-10-28; OSMPro Táticas ponto 17: o jogo não gosta do mesmo jogador nos livres e nos cantos, "não sabia para onde se virar"). Só quando o médio com mais ataque é também o dos livres, os cantos vão para outro médio: o de **maior nota média** (`averagePlayerGrade` do jogo, `DISCOVERY.md` §3) entre os que têm **pelo menos 3 jogos**; com médias a **0,2 ou menos** da melhor, o de **mais defesa** (o autor: o ofensivo pode marcar de canto). **Recém-chegados (dono, 2026-11-02):** um médio com menos de 3 jogos também entra se tiver pelo menos o ataque do escolhido, e ganha o de mais defesa (compra-se e vende-se muito, e quem chega é muitas vezes dos melhores). Nenhum com 3 jogos → o médio seguinte com mais ataque; nenhum outro médio → fica o mesmo. **[S]** Os 3 jogos e os 0,2 são do Claude, aceites pelo dono. **A medir** (dono, 2026-10-29: fica, mas "acho que os nossos resultados eram bons com a teoria antiga"): verificação `cantos` em `VERIFICACAO.md`. Penáltis e livres no mesmo jogador continuam a poder (o autor também). Ninguém fica com as 3 bolas paradas: os cantos nunca vão para o dos livres, e o médio dos penáltis, quando os tem, é o médio com mais ataque.
- **O mesmo jogador pode ter mais de um papel** (dono, 2026-10-12), **mas nunca três** (dono, 2026-11-23; D-118): quando o capitão é também o dos penáltis e o dos livres, **os livres passam para o titular com o 2.º maior ataque** (e os cantos seguem a regra acima com esse novo marcador). **Porquê:** o comentador do fim do jogo queixa-se ("in over his head… divide the responsibilities"): 1 vez em 3 jogos de liga com 3 papéis, 0 em 31 com 2 (`VERIFICACAO.md`, 2026-11-23). É o único trio possível, porque os cantos nunca vão para o dos livres.
- **Automático (dono, 2026-10-12, D-042):** nas **últimas 4 h antes de cada jogo**, em cada passagem, o bot põe certos só os papéis que estão fora da regra (segue as mudanças do onze). Um lesionado ou suspenso sai do onze e por isso dos especialistas (dono). Na checklist do quadro, "Especialistas" fica **amarelo** quando não seguem a regra, mesmo que o jogo os dê como feitos.

## 5. Política de treino

Como a política de transferências **roda o plantel inteiro** várias vezes, o dono treina quase sempre o **melhor jogador de cada posição**, exceto se tiver **30+ anos**.

Implementado em `plan_training` / `pick_trainee`:
- Melhor = maior *rating* da posição (ver §4, confirmado). Treinadores 1–4 são por posição (ATT, MID, DEF, GK).
- Exclui (confirmado pelo dono): lesionados, já em treino, **quem está na lista de transferências (nunca treinar)**, e **idade ≥ 30**: nesse caso não treina o melhor, treina outros.
- Se o melhor tem 30+, usa-se o melhor dos restantes (confirmado).
- **Exceção (dono, 2026-10-04): guarda-redes treinam sempre o melhor, independentemente da idade.** O limite de 30+ aplica-se só a jogadores de campo.
- **Exceção (dono, 2026-10-16): num evento que dá mais progressão aos jogadores velhos** (Golden Oldies: "Higher training progression, when claiming results, for old players"), os de 30+ também são **considerados**, com a mesma regra (rotação, depois a previsão, depois o melhor), enquanto o evento durar pelas datas do calendário, **em todos os eventos futuros com esse efeito** (D-060). **[H]** Não se sabe se a previsão do jogo (`trainingforecasts`) já conta o bónus do evento, nem a partir de que idade o jogo chama "velho"; os registos de cada treino (idade, previsão e ganho) vão dizê-lo.
- **[S]** Jogadores com forecast ≤ 0 (previsão do servidor: nada a ganhar) também são excluídos, quando essa informação existe.
- **Onze de descanso (dono, 2026-11-02):** um titular com alguém melhor da **mesma posição específica** no banco (disponível, não à venda) está só a substituí-lo: o treino vai para o do banco, não para o fraco. Vale também para o treinador universal (§20).
- **Rotação entre titulares (dono, 2026-10-12):** treinar o mesmo jogador outra vez na mesma jornada rende menos e a quebra só desaparece com o jogo (fórum, `DISCOVERY.md` §6b/§6c; nos logs, o Haaland deu +38 na 1.ª sessão depois de um jogo e +11–13 nas seguintes). Por isso cada treino vai para o **titular** (onze, `lineup` 1–11) da posição com **menos sessões nesta jornada**; entre iguais, o melhor. **Desempate (dono, 2026-10-12):** entre iguais, o que tem **mais expectativa de melhorar** (a previsão do jogo, `trainingforecasts`); só depois o melhor. Nos logs, os jogadores de 115 ganham 2–3× menos por treino do que os de 104–110, e a previsão do jogo diz o mesmo (Donnarumma 115 → 13, D. Henderson 104 → 29). A previsão não conta as repetições na jornada: por isso continua primeiro a rotação. Quando todos já treinaram, volta ao melhor e assim por diante. Valem as mesmas exclusões (lesionados, listados, 30+ exceto GR). **[S]** Sem titular elegível na posição (p. ex. todos 30+), a mesma regra no resto do plantel. **[S]** A jornada é o `weekNr` da liga (a última jogada): as sessões contam-se pelas que o bot **viu** nesse PC (as que pôs e as que encontrou a decorrer ou por recolher, as do dono e as do outro PC incluídas; desde 2026-10-12) e pelas que estão a decorrer. Perdem-se só as que o outro PC pôs e recolheu antes de desligar (o jogo não guarda histórico, `DISCOVERY.md` §3). O bot regista em cada treino a previsão do jogo e o progresso ao recolher, para se medir se a rotação compensa.
- **Fora dos eventos não se acabam treinos com boss coins (dono, 2026-10-31; D-081):** um treino a mais por 16 BC não tem ganho medido; o saldo fica guardado. Só nos dois casos de evento abaixo.
- **Treinador universal (5):** só com os itens que vão expirar (§20, D-039). Comprá-lo com boss coins continua fora de âmbito.
- **Início de um evento de treinos (dono, 2026-10-16): acabar com boss coins** os treinos normais (8 h) ainda a correr, em vez de deixar o lugar parado horas ou de não pôr treinos na véspera. Um treino posto antes do evento não encurta (`DISCOVERY.md` §3). Preço do jogo (`bosscoinproducts`, `TrainingBoostCost`): **2 boss coins por hora que falta, arredondada para cima** (3h50 → 8; 20 min → 2; 8 h → 16). Todos os treinos postos antes do evento (os que o bot viu a correr antes de o evento começar, ou com mais tempo por fazer do que um treino do evento), seja qual for o tempo que falte (D-059). **[S]** Só se houver boss coins para o preço; o treinador universal também. O bot procura o evento de 10 em 10 min das 05:30 às 07:00 nos dias de evento de treinos do calendário.
- **Fim de um evento "ao recolher" (dono, 2026-10-19): acabar com boss coins** os treinos que acabariam depois do fim, para ainda receberem o bónus ("é para isso que o bot farma boss coins"). O bónus conta na hora de recolher (`DISCOVERY.md` §6c). Eventos: os que dão mais progressão no treino (Training Camp Mania, Golden Oldies, Extreme Training; **[S]** Stadium Blitz também), não os só de amigáveis. Das **22:30 às 23:00 do último dia** (**[S]** fim às 23:00 de Portugal), os treinos que acabam depois das 22:50, postos antes das 22:30; os postos nessa meia hora ficam a correr. Mesmo preço e mesmas condições do ponto anterior (D-064).

- **Factos medidos (OSMPro Dicas §4, dono 2026-10-24: "adicionar os factos"; `DISCOVERY.md` §3, 630 treinos):** nada muda nas regras acima.
  - **Ganho = previsão do jogo + um extra de sorte** ("treino crítico", `variableTrainingProgression`): +0 (66 %), +10 (17 %), +25 (10 %), +50 (3,7 %) ou **+100, um nível inteiro** (3,7 %). Igual em todos os clubes e repetições; não se escolhe.
  - **Idade:** abaixo de 85 de nota, os de ≤ 21 anos rendem ~27 % mais do que os de 26–29; acima de 100, ~10 %. A nota pesa muito mais. Já está dentro da previsão do jogo, que o bot usa no desempate.
  - **Repetição na jornada:** previsão mediana 25 → 22 → 18 → 11 da 1.ª à 4.ª sessão (confirma a rotação).
  - **Posição:** não muda a evolução nos treinos (OSMPro Competições ponto 3, dono 2026-11-01; `DISCOVERY.md` §3, 700 treinos).
  - **Campo de treinos:** o nível 1 dá **+10 %** na previsão (KV Mechelen, 20 jogadores com a mesma nota, antes e depois, 2026-10-24); o jogo diz +25 % no nível 2 e +50 % no 3. Confirma a ordem do §8 (treinos primeiro).

## 6. Preparação do jogo (checklist)

*Fonte: o dono, 2026-09-27. O jogo tem uma checklist de preparação antes de cada jogo; o dono costuma ter **quase todos os pontos** feitos. Descrição nas palavras dele.*

**Pontos que faz quase sempre:**

| Ponto | Regra / nota do dono |
|---|---|
| **Concluir 4 sessões de treino** | Cada jogador em treino conta como 1 sessão (4 jogadores a treinar = 4 sessões). **Tem de ser feito no dia do jogo.** |
| **Fazer um 11 inicial** | Ter 11 no plantel. Em emergência, sem tempo para o fazer, o **botão de melhorar o onze** do jogo é melhor do que ir com um buraco; **[?]** nunca testado, pode pôr jogadores fora da posição específica (§7.9). Só à mão; o bot não mexe no onze (dono, 2026-11-01; OSMPro Torneios ponto 8). |
| **Selecionar os especialistas** | O jogo **não** verifica se são os melhores segundo a regra do dono (§4). Com 4 quaisquer escolhidos, o ponto fica validado. |
| **Analisar o adversário** | **Grátis**, envia-se o analista, **sem limite**. Contra adversários reais e ligas difíceis, o dono contorna: **na véspera põe a tática errada** para o adversário a analisar, e **depois troca** pela certa. |
| **Tática pronta 30 min antes** | Fazer a tática (e a troca pela certa, acima) **pelo menos 30 min antes do jogo**: o autor do OSMPro diz que depois "pode não entrar". **[H]** Só um vídeo, sem teste (etd8lvj6iL8); noutro, o autor fez a tática 1 minuto antes e ganhou (x-fecXwX-v8). Hábito do dono, nada no bot (dono, 2026-11-01; OSMPro Torneios ponto 1). |
| **Alinhar jogadores em forma** | Jogadores com pouca energia convém trocar; se o indicador **sai do verde** convém trocar. Como o dono roda os jogadores com as transferências, **normalmente não acontece**. |
| **Posicionar os jogadores** | Jogadores corretamente posicionados no 11 inicial. |
| **Preencher o banco de suplentes** | O jogo dá o ponto por cumprido **mesmo com o banco mal preenchido** (ex.: GK no lugar de PL). O dono tenta sempre pôr corretamente, mas nem sempre é possível. |
| **Fazer 1 jogo amigável** | Custa **4 boss coins**. O dono faz **SEMPRE**, e às vezes **mais de 1 por dia**. Funciona um pouco como treino: **sobe as stats de alguns jogadores**. O dono acredita que há jogadores que fazem ~10 por dia para subir o rating (ele não vai a esse extremo). É por isto que precisa de **farmar coins com automação**. |

**Pontos que só faz por vezes (custam muitas coins):**

| Ponto | Custo | Regras e notas do dono |
|---|---|---|
| **Treino secreto** | 3 coins | **6 por época**. Esconde o 11 e as táticas do adversário. Dá **+2%** de melhoria à equipa. Usa alguns por época, normalmente **junto com um estágio**; o dono (2026-11-03) **nunca sozinho**: provoca o estágio do adversário (ver Jogo decisivo, §21). |
| **Estágio** | Progressivo: **10, 20, 50, 100, 200, 500** coins | **Limite de 6 por época.** Sem treino secreto, o adversário é alertado. Caríssimo, mas usa alguns por época. |

**Estágio + treino secreto à última hora (dono, 2026-11-13; regras fechadas 2026-11-27, D-103):** ligar o estágio e o treino secreto nos **últimos 10 minutos** antes do jogo, para o adversário humano não o ver na análise nem ter tempo de responder com o dele. Caso: final da taça do SV Ried contra o Altach (13/11).
- **Luz no pré-jogo, jogo a jogo** (não uma definição: o preço sobe a cada estágio e só vale em certos jogos). Ao clicar, a janela pergunta antes, com o custo: "estágio n.º 3 (50 BC) + treino secreto (3 BC) = 53 BC às 20:41. Ligar?". Só fica acesa com o sim do dono; esse sim é o OK da escrita (regra 5). **Sem teto:** a decisão do preço é do dono, em cada jogo.
- **Sempre os dois juntos** (treino secreto nunca sozinho, §21).
- **A 10 min do jogo** o bot liga primeiro o treino secreto e depois o estágio, lê o jogo para confirmar que ficaram marcados e escreve no registo ("Estágio + secreto: <clube>, 20:41, 53 BC").
- **Se o preço subir** depois do sim (p. ex. outro estágio feito à mão nesse clube), o bot não liga e avisa. Nunca gasta mais do que o dono aceitou.
- **Se falhar:** tenta de minuto a minuto até 1 min antes do jogo; depois avisa "Estágio não ligado".
- **A luz vale só para o próximo jogo** e apaga-se depois dele.
- **Tática:** o bot não mexe na tática. Com a luz acesa, o dono deixa já a tática do "depois do estágio"; a sugestão de formação do pré-jogo ("Onze") conta já com o nosso estágio.
- **Fora do teto diário de boss coins** (§ teto): cada estágio já foi aceite pelo dono.
- **[?] Por verificar:** o pedido que liga cada um vem do código do site (hipótese até o 1.º estágio do bot correr bem, `DISCOVERY.md` §3); que o jogo o aceita a 10 min do jogo (só reportado pelo dono).

*Notas nossas (não são regras do dono):*
- A exigência de **4 sessões de treino concluídas no dia do jogo** liga-se diretamente à automação de treinos (§5): a recolha e a recolocação automáticas têm de garantir que as 4 sessões terminam nesse dia. O prior art viu treinos de 2 h; o dono diz que as sessões duram 8 h (§12.1), e que se podem encurtar com vídeos.
- **Amigáveis em quantidade (dono, 2026-10-08; posta de lado em 2026-10-09):** o dono fez **10 amigáveis (40 boss coins)** e o valor do plantel subiu só **~1,5–2 M**; não compensa. Fica o registo:
  - Só se pode jogar **1 amigável contra cada clube da liga por jornada**; escolhe-se o adversário. Na prática ~**25 por equipa** por jornada (depende do número de clubes da liga).
  - **Não cansam nem lesionam** jogadores.
  - Limite diário do jogo: o dono acha que **não há** (por verificar).
  - Por decidir: quantos por dia, que clube primeiro, reserva mínima de boss coins. O pedido que inicia um amigável **nunca foi observado** (regra 7; escrita nova, pede OK pela regra 5).
  - Conta: 2 equipas × ~25 × 4 coins = ~200 boss coins por jornada; o bot ganha ~140 por dia com 18 h a correr (8 vídeos/h vistos no `bot.log`).
- **Amigável e análise do adversário à última hora (dono, 2026-10-08; pedido de automação, ainda não construído):**
  - Quando faltarem **4 horas para o próximo jogo** de uma equipa, se ainda não houver **amigável feito** para esse jogo, o bot faz **1**. A **análise do adversário** (envia o analista; é grátis) só quando faltarem **2 horas** (dono, 2026-10-29; antes 4 h), se o dono ainda não a tiver feito.
  - **Não fazer mais cedo:** nos confrontos diretos o dono gosta de verificar ele próprio nas últimas horas; as 4 h dão-lhe esse tempo, e o bot só cobre o que ele não fez.
  - **Adversário do amigável (dono, 2026-10-08):** é **indiferente**. O jogo sugere 1 (há 1 lugar recomendado), mas pode escolher-se qualquer clube. O que importa é haver **pelo menos 1 amigável antes de cada jogo**. Não tem nada a ver com o próximo adversário, nem com liga ou taça: serve **qualquer clube** da liga (o jogo só deixa 1 amigável contra cada clube por jornada). **Exceto o próximo adversário oficial:** o jogo recusa-o (400, 5 vezes em 5, 13–17/10); o bot já não o pede (OK do dono, 2026-10-18).
  - **Só a análise** usa o próximo adversário: o analista vai ao clube do próximo jogo oficial (foi o que o site fez quando o dono analisou à mão).
  - **O analista pela liga toda** (dono, 2026-10-28; OSMPro Série ponto 5, "faz o teste, e se funcionar constrói"): o site deixa analisar qualquer clube, **um de cada vez** (1 h; 15 min no Super Staff). Quando não tem mais nada, o analista de cada clube do dono vai passando pelos **outros clubes da liga, uma vez por jornada**: primeiro os adversários das jornadas seguintes (**não** o próximo, cuja análise fica para o fim, mais perto do jogo), depois os restantes pela classificação. **Quando (dono, 2026-10-29, depois do conflito desse dia: a volta à liga ocupou o analista quando o dono quis analisar o Anderlecht):** a volta começa **mal acaba o jogo** e corre **até o próximo adversário estar analisado** (à mão pelo dono ou pelo bot); **a partir daí não vai a mais clube nenhum** até ao jogo, para a análise do adversário ser sempre a última (hipótese do dono: analisar outro clube depois do adversário "perde" a análise dele; não verificada). Passado o jogo, recomeça. Se o dono não a fizer, o bot analisa o adversário **2 h antes do jogo** e para; por isso a volta só manda o analista a um clube se acabar até 10 min antes dessas 2 h. Com o analista de volta à liga, o dono pode ter de esperar até 1 h (o que falta desse clube) para analisar à mão; ou **acaba essa análise com boss coins (~2, dono) e manda logo o analista ao adversário** (dono, 2026-10-29: é assim que quer fazer). O bot só volta a passar quando acabaria a análise do outro clube, vê o adversário feito e já não manda mais nenhum; o relatório desse clube, levantado pelo dono, não fica em `logs/<PC>/analista`. Com o adversário em treino secreto (sem análise possível), a volta continua até às 2 h antes do jogo. Só conta como análise do adversário a que foi **ao adversário**: o bot já não confia só no visto do passo do jogo (2026-10-28), e manda o analista a menos que nesta jornada já tenha ido um ao próximo adversário (pelo bot ou à mão). Se o jogo não deixar (passo desativado, p. ex. **treino secreto do adversário**: dono, 2026-10-28), não tenta. **Menos vezes e a horas diferentes (dono, 2026-11-15; D-106):** cada outro clube **no máximo 1 vez a cada 3 jornadas** (pelos registos `logs/*/analista`, de qualquer PC; numa época nova pode voltar logo), e a volta começa **0 a 6 h depois do jogo**, uma hora que muda de jornada para jornada. **[S]** 3 jornadas e 6 h. **Porquê:** um treinador da liga do KV Mechelen queixou-se de ser analisado 14 vezes em 16 dias, sempre de madrugada (parece um robô); ir só ao próximo adversário perdia os dados da liga. O próximo adversário continua igual. Cada relatório de outro clube fica em `logs/<PC>/analista/` (estilo de jogo, desarme, marcação, fora de jogo, formação, campo, estágio, onze), para estudar a liga toda (p. ex. o ponto 7 das Táticas). Grátis; não traz as barras nem as instruções por linha.
  - **"Feito" (dono, 2026-10-08):** pelo menos 1 amigável **desde o último jogo dessa equipa**. Se o dono já fez um para este jogo, o bot não faz outro.
  - **Todas as equipas (dono, 2026-10-08):** vale para todas as equipas da conta, em qualquer liga, de 1 a 4 (há 4 lugares). Regra geral do projeto, não só desta: nada é fixo a clubes ou ligas.
  - **Para mais tarde (dono, 2026-10-08):** se isto funcionar bem, talvez **5 amigáveis por dia**. Não construir agora.
  - **4 amigáveis por dia (dono, 2026-10-11):** o bot passa a fazer **4 amigáveis** por equipa antes de cada jogo (em vez de 1), e a checklist da janela mostra **"Amigáveis (1)", "(2)"… até "(4)"**; o ponto fica verde **logo com o 1.º** (como no jogo), mas o bot faz os 4 na mesma. Substitui o "1 amigável" acima.
    - **[S]** Contam os amigáveis **desde o último jogo da equipa** (os do dono incluídos; **só os que o clube pediu**, jogados em casa: um rival que joga um amigável contra o clube não conta, como na checklist do próprio jogo; dono, 2026-11-24, D-119); o bot faz os que faltarem até 4, na mesma janela das **4 h antes do jogo**, contra clubes diferentes, ao acaso (o jogo só deixa 1 por clube por jornada), com uma pausa de alguns segundos entre eles.
    - **[S]** Sem boss coins para todos: faz os que der (4 cada) e avisa.
  - **Amigáveis distribuídos pelo dia (dono, 2026-10-12):** os 4 amigáveis **podem ser distribuídos pelo dia**; já não esperam pela janela das 4 h. **[S]** O 1.º faz-se a partir de **16 h** antes do jogo, o 2.º a partir de **12 h**, o 3.º de **8 h** e o 4.º de **4 h**; se o PC esteve desligado, faz logo os que estão em atraso. Contam os do dono. Substitui a janela das 4 h só para os amigáveis.
  - **8 amigáveis no Intense Friendlies (dono, 2026-10-12):** enquanto decorre um evento **Intense Friendlies** (calendário do fórum, D-038; "Extra Training Progression with every Friendly"), a jornada leva **8 amigáveis** em vez de 4, **com registo** de cada um (progresso dos jogadores antes e depois, e o evento) "para ver se compensa". O dono: "é indiferente quando os amigáveis são feitos, desde que antes do jogo"; a jornada acaba no jogo. **[S]** Horas: o k-ésimo a partir de 16, 14, 12, 10, 8, 6, 4 e 2 h antes do jogo; um que só caberia depois do fim do evento faz-se até 1 h antes de o evento acabar (o bónus só conta durante o evento); o evento acaba às 23:00 de Portugal do último dia (`DISCOVERY.md` §6c), logo até às 22:00. O dono (2026-10-26): "em dias de evento, 8 amigáveis; sem ser evento, 4". **[S]** Reconhece-se o evento pelo nome ("Intense Friendlies"); os outros eventos com amigáveis (Training Camp Mania, Extreme Training) ficam com 4.
  - **Pré-época (dono, 2026-10-15):** na pré-época as equipas têm o **mesmo tratamento**: os **4 amigáveis fazem-se todos os dias**, não só antes do 1.º jogo do campeonato. **[S]** O "dia" acaba à hora do 1.º jogo do campeonato (1 jogo por dia, §19), e as horas dos amigáveis contam-se a partir daí (16, 12, 8 e 4 h antes). Contam por jornada (`weekNr`), que na pré-época muda todos os dias (−3, −2, −1, 0). **[S]** A jornada muda a essa mesma hora (não verificado). O analista continua a ir só ao jogo a sério.
  - **Trainingcamp Terror: também 8 amigáveis** (dono, 2026-10-28; OSMPro Série ponto 1): segundo o fórum oficial é o único evento em que cada amigável rende **mais** do que o anterior (o autor do OSMPro: +150–195 M de plantel num dia). Se e quando aparecer no calendário, o bot faz **o dobro** (8, como no Intense Friendlies) e cada um fica registado com o evento (`logs/*/amigaveis`) para **medir** se cresce mesmo. **[S]** Reconhecido pelo nome do calendário do fórum.
  - **Número de amigáveis por clube (dono, 2026-11-24, D-120):** "os vídeos estão a dar": nas Definições, em vez de só ligar/desligar, escolhe-se **quantos amigáveis por jornada** em cada clube, **de 0 a 8** (0 = desligado; por omissão 4, como até aqui). Nos eventos de amigáveis (Intense Friendlies, Trainingcamp Terror) faz **o dobro** (até 16; o jogo só deixa 1 por clube da liga, por isso numa liga pequena acaba antes). Substitui o "4" fixo acima (o "8" dos eventos passa a ser o dobro do número escolhido).
  - **Por omissão, 1 (dono, 2026-11-29, D-124):** um clube sem número escolhido (p. ex. um clube novo) faz **1 amigável por jornada** (2 num evento), não 4: "valores por omissão é 1 sempre". Substitui o "por omissão 4" da linha acima.
    - **[S]** Horas: os N espalham-se por igual de **16 h a 4 h** antes do jogo (N = 4 dá as 16/12/8/4 h de sempre; N = 1 faz-se às 16 h); nos eventos os 2N espalham-se de **16 h a 2 h** (2N = 8 dá as 16/14/…/2 h de sempre), com a mesma margem de 1 h antes do fim do evento.
  - **Dias sem jogo do clube (dono, 2026-10-24; teste, D-067):** numa jornada em que o clube não joga (liga com número ímpar de clubes, ou jornada sem jogos), trata-se o dia **como na pré-época**: os amigáveis (4, ou 8 num Intense Friendlies) fazem-se nesse dia, até à hora do jogo seguinte. **[?]** O dono acha que a jornada sem jogo também repõe a descida dos amigáveis (como o juro, que acha que também é pago); por medir nos registos `amigaveis/` (o rendimento do 1.º do dia seguinte).
  - **Transfer Madness (dono, 2026-10-12):** para já nada; o dono vê o evento na janela e decide.
  - **Analista (dono, 2026-10-12; 2 h desde 2026-10-29):** **enviar** ao adversário do próximo jogo só nas últimas **2 h** antes dele. **Levantar:** assim que estiver pronto, **a qualquer hora**, recolhe-se.
  - **Observado e autorizado (2026-10-08, D-025):** pedidos em `DISCOVERY.md` §3. Construído em `prematch/policy.py` e `game/prematch.py`:
    - "Feito" é o que diz a checklist do jogo (`matchpreparation`). A análise só conta lá depois da hora do analista; por isso um analista já enviado nesta jornada também conta (o dono contava que passasse a 1/1 sozinha; **não passa**: é preciso **levantar o analista** quando acaba, `DISCOVERY.md` §3, observado a 2026-10-09).
    - **[S]** O adversário do amigável é **ao acaso** entre os clubes da liga ainda sem amigável nesta jornada (o dono diz que é indiferente; ao acaso evita um padrão de máquina). Se o jogo recusar, tenta outro (até 3).
    - **[S]** Sem boss coins para o amigável (4): só avisa. Se não for claro quem é o próximo adversário: a análise fica por fazer, com aviso. **O dono (2026-10-08): uma jornada nunca tem 2 jogos.** No calendário de uma equipa, a jornada 14 tinha um jogo de taça (`matchType` 1) no lugar do da liga. Por isso esta proteção não deve disparar; fica só para dados inesperados.
- Treino secreto e estágio são decisões de gasto do dono (coins, limites por época); não parecem candidatos a automatizar. **Exceção pedida pelo dono (2026-11-13, regras 2026-11-27):** estágio + treino secreto à última hora, com a luz acesa por ele jogo a jogo (acima, D-103). O **amigável** é diferente: custa só 4 boss coins e o dono **faz sempre** — se um dia se automatizar algo da checklist, é candidato (mas só se o dono o pedir).
- Pontos onde o jogo **não valida a qualidade** (especialistas, banco) são justamente onde a regra do dono acrescenta valor: só ele sabe se estão certos.

## 7. Transferências e gestão de plantel *(fechada pelo dono em 2026-09-27)*

**Resumo (síntese nossa; o detalhe e as palavras do dono estão em 7.1–7.7):**
1. Plantel de 18: 11 titulares + banco fixo de 7 (2 ATT, 2 MID, 2 DEF, 1 GK), mais **1 jogador fraco por posição** que permite rodar os suplentes.
2. **Vende** os suplentes (sem ordem), pedindo o **preço máximo**; se o máximo passar de **150 M€** (dono, 2026-10-26; antes 100 M€), pede **75% do máximo**. Os bots compram sempre.
3. **Compra** só jogadores do **jogo**, de preferência com a etiqueta **"SALE"**; **nunca** de utilizadores. Sem "SALE" compra só se a posição for urgente; olheiro só em emergência.
4. Muitas vezes compra vários "SALE" para suplentes e **lista-os logo ao preço máximo**. O objetivo é **ir rodando** o plantel.
5. Limites do jogo: **4 slots** de venda (6 em eventos) e um **mínimo por posição** (por confirmar).
6. Quer ser **avisado** quando aparecem "SALE" novos que melhorem posições fracas do 11 (§7.7).

*Fonte: o dono, 2026-09-27. Descreve como funciona quando tem "um plantel forte (quase sempre)".*

### 7.1 Estrutura do plantel: 18 jogadores

| Posição | Titulares | Suplentes | Total |
|---|---|---|---|
| Atacantes (ATT) | 3: **1 EE, 1 ED, 1 PL** | 2 | 5 |
| Médios (MID) | 3 | 2 | 5 |
| Defesas (DEF) | 4 | 2 | 6 |
| Guarda-redes (GK) | 1 | 1 | 2 |
| **Total** | **11** | **7** | **18** |

- Corresponde a um 4-3-3 (3+3+4+1 = 11 titulares) mais 7 suplentes.
- Também cobre o 5-3-2: 6 defesas (5 titulares), 5 médios (3), 5 atacantes (2).
- EE = extremo esquerdo, ED = extremo direito, PL = ponta de lança.
- **Banco de suplentes do jogo (confirmado pelo dono):** tem sempre a mesma estrutura, **7 lugares: 2 ATT, 2 MID, 2 DEF, 1 GK**. Isto é o que a checklist de preparação (§6) espera no banco.
- Se o plantel for **só** estes jogadores, são **18**.

### 7.2 Mínimo de jogadores por posição (regra do jogo, **confirmado**)

O jogo obriga a um **mínimo de jogadores por posição** no plantel. Confirmado no jogo, posição a posição:

| Posição | Mínimo (palpite) | Confirmado |
|---|---|---|
| ATT | 3 | **Sim (2026-09-27):** com 4 atacantes, o jogo **não deixa listar 2 ao mesmo tempo** (ficaria em 2) — confirma mínimo de **3** |
| MID | 4 | **Sim (2026-09-27):** com 5 médios, o jogo só deixa listar 1 de cada vez (2 deixaria em 3) — confirma mínimo de **4** |
| DEF | 4 | **Sim (2026-09-27):** com 7 defesas (depois de vender 1), o jogo não deixa listar 4 — confirma mínimo de **4** |
| GK | 2 | **Sim (2026-09-27):** confirmado pelo dono com certeza |
| **Total** | **13** | |

Os 4 mínimos ficam **confirmados**, batendo certo com o palpite inicial (13 no total).
- A estrutura de 18 fica acima do mínimo em todas as posições, exceto GK (exatamente no mínimo).
- Relevante para rodar o plantel por transferências: limita quantos jogadores de cada posição podem estar fora ao mesmo tempo.

### 7.3 Slots de transferência e rotação *(rascunho — o dono disse que não se está a explicar bem)*

Palavras do dono, sem interpretação:
- Existem **4 slots de transferência**. Em certas alturas do jogo abrem **6 slots** (eventos mensais ou algo do género).
- Precisa de ter **3 titulares**, **suplentes à venda** e **1 jogador de rating baixíssimo** para permitir a rotação.
- Mesmo com um plantel de **média 100+**, mantém **um jogador de ~60 em cada posição** para rodar os suplentes das vendas.

**Interpretação nossa, por confirmar** (o dono ainda não a validou):
- O jogador de ~60 por posição serve de "enchimento": permite pôr os suplentes reais à venda (e vendê-los) sem quebrar o mínimo por posição (§7.2) nem deixar o banco (§7.1) por preencher.
- **Resolvido (7.4–7.6):** um slot é um lugar na lista de venda (**4 jogadores à venda ao mesmo tempo**, 6 em eventos). O ciclo da rotação está descrito em 7.5, 7.6 e no resumo no topo da secção 7.

### 7.4 Exemplo real: plantel atual do dono *(capturas de ecrã, 2026-09-27)*

O dono pode pôr **4 jogadores de cada vez** na lista de transferências. No plantel abaixo diz que **venderia** os jogadores marcados com ➜. Camisola colorida no ecrã = titular; camisola cinzenta/branca = não titular.

| Pos | Titulares | Suplentes a vender ➜ | "Enchimento" (rating mais baixo) |
|---|---|---|---|
| **ATT** (6) | Jogador 1 PL 26a **103** · Jogador 2 EE 25a 90 · Jogador 3 ED 34a 91 | ➜ Jogador 4 ED 26a 85 (13,5M) · ➜ Jogador 5 EE 30a 84 (12,0M) | Jogador 6 PL 25a **69** (2,6M) |
| **MID** (5) | Jogador 7 MC 27a **96** · Jogador 8 MC 23a 91 · Jogador 9 MCD 31a 88 | ➜ Jogador 10 MC 25a 90 (18,4M) | Jogador 11 MCD 29a **73** (3,8M) |
| **DEF** (8) | Jogador 12 DC 28a 95 · Jogador 13 DD 26a 92 · Jogador 14 DE 28a 86 · Jogador 15 DC 35a 90 | ➜ Jogador 16 DC 32a 89 (10,5M) · ➜ Jogador 17 DC 26a 87 (10,1M) · ➜ Jogador 18 DC 28a 84 (7,9M) | Jogador 19 DC 35a **69** (1,5M) |
| **GK** | *(não mostrado nas capturas)* | | |

Observações:
- **Cada posição tem exatamente um "enchimento"** (o mais barato e de menor rating), tal como o dono descreveu: 3 titulares + 2 suplentes à venda + 1 jogador fraco = **6 atacantes**. Nos médios, um dos dois suplentes é o enchimento (Jogador 11) e o outro é o que se vende (Jogador 10).
- Depois das vendas ficariam: **ATT 4** (mínimo palpitado: 3) · **MID 4** (mínimo: 4) · **DEF 5** (mínimo: 4). Nos médios ficaria **exatamente no mínimo palpitado (4)**, o que é coerente com o palpite do dono.
- Os jogadores a vender são os **não titulares de maior valor** de cada posição.
- **Motivo de manter o jogador fraco:** o dono **já não se lembra bem**, mas "fazia muito sentido na altura". Fica em aberto. Hipóteses (nossas, não confirmadas): cobre a vaga do banco e o mínimo por posição enquanto os suplentes reais estão à venda, sem perder dinheiro (vale quase nada).
- **Ícone de setas verde/vermelha = já está na lista de transferências** (confirmado pelo dono). Os 6 jogadores marcados já estão à venda, o que corresponde a **6 slots neste momento** (evento; confirmado pelo dono, voltam a 4 dentro de umas horas).
- **Ordem de venda (resolvido):** vende os suplentes **sem ordem particular** (§7.5).
- **Discos vermelho/amarelo = jogador em treino** (confirmado). Em treino nas capturas: **Jogador 1 (ATT), Jogador 7 (MID), Jogador 8 (MID), Jogador 12 (DEF)** = 4 treinos. Dois médios só é possível porque o dono usou o **treinador universal** (normalmente cada treinador é de uma posição). Nenhum jogador em treino está à venda, coerente com a regra "nunca treinar listados" (§5).

**O que as capturas confirmam sobre os dados** (visto no ecrã do jogo, ainda não na API):
- O número a **negrito** de cada jogador é o do seu papel: **Ata** nos avançados, **Med** nos médios, **Def** nos defesas. Confirma a suposição [S] de que o "rating" é a stat principal da posição.
- Colunas visíveis: Pos, Estado (ex.: cartão amarelo), Idade, Nac, **Ata / Def / Med**, **Con / Mor** (barras de condição e moral), Golos, **Valor**.
- Posições finas visíveis: PL, EE, ED, MC, MCD, DC, DD, DE.
- Indicadores na linha do jogador: cartão amarelo (Estado), disco vermelho/amarelo (em treino), ícone de setas (na lista de transferências), camisola colorida (titular).

### 7.5 Vender: que jogadores e a que preço

- **Que jogadores:** os **suplentes**, **sem ordem particular** ("meio indiferente").
- **Preço pedido** (palavras do dono):
  - Se o **preço máximo** do jogador for **acima de 150 M€**, pede só **75% do preço máximo**.
  - Se for **até 150 M€**, pede **SEMPRE o máximo** (2,5 × o valor), por cada jogador.
  - **Limiar subido de 100 para 150 M€ (dono, 2026-10-26; OSMPro Dicas, dúvida do limiar):** nos registos, outros utilizadores venderam a 100 % acima de 100 M (9 vendas, até 167 M), e entre 100 e 150 M a 100 % demorou o mesmo que os 75 % do dono (~37 h contra 31–50 h), perdendo estes ~30 M por jogador; acima de 150 M a 100 % ficou parado dias (`DISCOVERY.md` §3). **[S]** Amostras pequenas (13 anúncios a 100 % entre 100 e 150 M); voltar a medir. *Antes:* 75 % acima de 100 M€.
- **O jogo acaba por vender os jogadores a bots, independentemente do preço** (afirmação do dono). Por isso pedir o máximo não atrasa a venda.
- **Os 75% são do preço máximo permitido** (não do valor de mercado). Exemplo do dono: o preço máximo do Jogador 1 é **111 M€** (o dono foi ver ao jogo), por isso pediria 75% disso ≈ **83,25 M€** (com o limiar de 100 M€; com o de 150 M€ pede os 111 M€).
- **Motivo (experiência do dono):** acima de 100 M€ (agora 150 M€, medido) fica **muito mais difícil vender pelo preço máximo**.
- **É probabilidade, não um limite (dono, 2026-10-12):** em dezenas de épocas, os jogadores caros **acabam sempre por se vender**; fora dos eventos só demoram mais (dados em `DISCOVERY.md` §3).
- **Tempos medidos (126 vendas nos registos, 2026-10-21):** tudo o que foi posto a 100 % vendeu; demora mais quanto mais caro. Mediana: < 5 M **5 h**; 5–15 M **11 h**; 15–50 M **18 h**; 50–100 M **46 h**; > 100 M a 75 % **18 h** (só 2). Confirma a regra acima: baixar entre 50 e 100 M não compensa (a 75 % perde-se ~60 % do lucro para ganhar ~1 dia).
- **Relistar quem subiu de preço (dono, 2026-11-03, D-085):** se o preço certo de um jogador à venda (o máximo, ou 75 % dele acima de 150 M, calculado com o valor de agora) ficar **pelo menos 2 %** acima do anúncio, o bot tira-o e põe-no de novo a esse preço. Menos de 2 % é a variação normal do valor (~0,5 %). Se o preço certo descer, não mexe.
- ~~**Aviso "parado na lista"** (dono, 2026-10-22)~~ **retirado (dono, 2026-11-05):** não pedia nenhuma ação; com o preço sempre ao máximo, todos acabam por vender (244 vendas registadas, a mais lenta ~7 dias). Rodar os suplentes pelas vagas da lista também foi posto de parte: tirar da lista deita fora o tempo já esperado.

**Compras e lucro (medido, 2026-10-21; registo pedido pelo dono, 2026-10-22):**
- As compras estão no histórico da liga (`logs/<PC>/transferencias/<liga>.json`): 117 compras, 64 já revendidas, **nenhuma com prejuízo**; compra a 1,44 × o valor e venda a 2,50 × (medianas).
- **Lucro por dia no plantel:** compra < 5 M → 2,1 M/dia; **5–15 M → 15 M/dia; 15–50 M → 16 M/dia**; > 50 M → 8,7 M/dia (vendem devagar e os de máximo > 100 M vão a 75 %). O ponto ótimo para revenda é comprar entre 5 e 50 M, o que a faixa SALE já procura (§7.7).
- O registo do dia passa a ter **"Compra: Nome (clube) comprado por P (r × o valor), de Clube"** quando entra no plantel um jogador comprado (os do pacote ou da formação não têm compra e não aparecem), e a linha **"Venda:"** junta **"; lucro +X em Y"** (desde a compra) quando a compra está no histórico da liga.
- **Multiplicador confirmado (2026-09-27): ≈2,5×.** Pontos de dados (valor → preço máximo):
  - Jogador 1: 44,0 M€ → 111 M€ = **2,52×**
  - Jogador 18: 7,9 M€ → 20,0 M€ = **2,53×**
  - Jogador 5: 12,0 M€ → 30,2 M€ = **2,52×**
  - Jogador 2: 19,2 M€ → 48,1 M€ = **2,51×**
  - 4 exemplos, todos entre 2,51× e 2,53× — coerente com o prior art (`PRIOR_ART.md`, que reporta ~2,5× noutra liga). Multiplicador = **2,5×** para efeitos práticos.
  - Consequência: o limiar de 150 M€ de preço máximo (§7.5, regra dos 75%; antes 100 M€ ≈ 40 M€) corresponde a valor de mercado ≈ **60 M€**.
- O preço máximo é um valor que o jogo mostra ao listar o jogador; onde se lê na API é desconhecido.

### 7.6 Comprar: só jogadores "SALE"

Palavras do dono:
- **Dá SEMPRE preferência** a jogadores que aparecem com a etiqueta **"SALE"** na lista de transferências.
- **NUNCA comprar jogadores de outros jogadores (utilizadores).** Assume que toda a gente vende pelo preço máximo, por isso esses jogadores estão **super inflacionados**.
- **Escolher sempre jogadores marcados "SALE"** na lista de transferências.

Leitura nossa: na prática, só se compra o que tem a etiqueta "SALE".

**Respostas do dono (2.ª ronda):**
- **"SALE"** = etiqueta **azul** "SALE" no canto do preço. Os jogadores "SALE" são **mais baratos que o costume**; o dono **não sabe dizer quanto** (desconto por medir).
- **Jogadores vendidos por utilizadores** são **muito caros para o rating**.
- **Se nenhum "SALE" serve:** "aí entra na necessidade". Se precisa **urgentemente** de uma posição, **compra**; se não, **espera**. O objetivo é **ir rodando** o plantel.
- **Escolha entre "SALE":** depende do **plantel e do dinheiro**. **Às vezes compra vários "SALE" diretamente como suplentes e põe-nos logo na lista de transferências ao preço máximo.**

**Como se distingue, na lista do mercado** (captura do dono, 2026-09-27):
- **Jogador de utilizador:** o **nome do clube aparece a azul** (ligação) e por baixo, em cinzento itálico, o **nome do vendedor**. Ex.: Jogador 21 (Clube C, vendedor "utilizador A") e Jogador 22 (Clube D, vendedor "utilizador B").
- **Jogador do jogo/bots:** clube em texto normal, **sem nome de vendedor**.
- **"SALE":** fita azul no canto superior direito da célula do preço (Doué 47,2 M€ e Jogador 23 37,6 M€ na captura).
- **Jogadores "World Legends":** linhas douradas com distintivo; não são o foco da estratégia do dono (dado nosso, não dito por ele).
- Colunas do mercado: bandeira, nome, Pos, Idade, Clube, **Ata / Def / Med**, preço.

**Exemplo do dono, com números da captura** (jogadores de utilizador vs. do jogo, preço parecido):

| Jogador | Vendedor | Pos | Ata | Preço |
|---|---|---|---|---|
| Jogador 21 | **utilizador** (utilizador A) | PL | **88** | 39,1 M€ |
| Jogador 20 | jogo | PL | **94** | 39,0 M€ |
| Jogador 22 | **utilizador** (utilizador B) | EE | **90** | 37,0 M€ |
| Jogador 23 (SALE) | jogo | ED | **96** | 37,6 M€ |

Pelo mesmo preço, o do jogo tem **+6 de rating** que o de utilizador (PL) e o "SALE" **+6** (EE/ED).
- **Com necessidade e sem "SALE" (confirmado):** compra um jogador **da posição, do jogo, sem etiqueta "SALE"**. **Nunca** de utilizador.
- **Jogadores Legend** (na lista de transferências, linhas douradas): o dono **evita sempre comprar**. Cada compra custa o **dinheiro do jogador + cerca de 50 boss coins** por ser Legend.
- **Inform players:** custam o **dinheiro + cerca de 5 boss coins**; o dono acha **mais aceitável** (compra-os se fizer sentido, sem regra fixa dita).
- **Olheiro (scout):** permite escolher **nacionalidade, idade e posição**. O dono **só o usa em emergência**: **custa boss coins** e **o olheiro demora muito tempo** a chegar; **"não são bons negócios"**. Já o usou várias vezes em emergências (dono, 2026-10-25). **Dica de emergência** (dono, 2026-11-02; OSMPro Curiosidades ponto 4): com filtros apertados (posição, nacionalidade, liga, idade e nota de um jogador conhecido), se só ele encaixar, vem de certeza; o autor trouxe assim um velho de nota 104. Serve para tapar um buraco, não para revender. *Para o futuro, sem decisão:* numa versão muito mais automatizada (o bot a mexer no onze e nas transferências, que o dono não sabe se alguma vez quer), o olheiro também se podia automatizar; por agora nada (OSMPro Dicas §11).
- **Ofertas especiais** (dono, 2026-10-28; OSMPro Série ponto 9, dica, sem nada no bot): um jogador **ao valor real + até ~50 boss coins** pode compensar (o autor: "como um olheiro de 100+, mas o jogador vem ao valor real"); ofertas de **milhares** de boss coins (1 000–4 000; 1 500 ≈ 15 €) não. O dono decide quando aparecer. **[?]** Onde aparecem e como se leem: nunca observado.

### 7.7 Mercado: jogadores novos desaparecem depressa

- Em **ligas com muitos jogadores**, nas **horas em que aparecem jogadores novos** na lista de transferências, eles são **logo comprados** por outros.
- **Ao contrário, numa liga com poucos treinadores** (dono, 2026-10-16: o Qarabag, com 2 treinadores reais), há tempo: pode esperar-se que o preço de um anúncio do jogo desça antes de comprar.
- **Automação desejada pelo dono** (não urgente): ser **notificado quando aparecem jogadores novos** na lista de transferências, para poder comprar a tempo. Ver `PROJECT_BRIEF.md`.
- **Horas / frequência de renovação da lista:** o dono **não sabe** (sabe que há horas em que aparecem novos). **Medido (2026-11-01, `DISCOVERY.md` §3):** a lista renova-se **quando alguém da liga vende a um bot**: em 2 de cada 3 dessas vendas entram anúncios novos nos 2 minutos seguintes. Nada no bot, que já lê o mercado de 3 em 3 min (dono, opção a; OSMPro Torneios ponto 4).
- **Alertar sobre (dono):** jogadores **"SALE"** e de **posições de que precisa**, entendendo por "precisa" as posições com **ratings abaixo da média no 11 inicial**.
- **Forma do alerta (confirmada pelo dono):** é um **aviso** para ele ir **espreitar**; a decisão de comprar é dele. Exemplo dele: *"Há 5 jogadores com tag "SALE" novos! Tens um DC de 79 no plantel, e existem DC's com mais rating à venda!"*
  - Ou seja: (1) quantos "SALE" novos apareceram; (2) para as posições em que o plantel tem um titular fraco, compara o rating dele com os "SALE" disponíveis nessa posição e diz se há melhores.
- **Horas certas:** mais tarde, com análise de dados, quando o dono souber a hora ao certo; por agora vai verificando "mais ou menos".
- **Titular "fraco" (resolvido, 2026-09-27):** **ambos os critérios contam** — é "fraco" quem for o **mais baixo da sua posição** entre os titulares, **ou** quem estiver **abaixo da média do 11** (não precisa de ser os dois ao mesmo tempo).
- **Compras para o cartão do clube (dono, 2026-10-14, depois de ver o rival do Qarabag comprar ao valor):** um SALE interessa para **reforçar** e também para **revender** (§7 ponto 4: comprar SALE e listar logo ao máximo). Sem mínimo de lucro (os números de 14/10 mostraram que quase todos dão lucro; o que filtra é o dinheiro):
  - **Estratégia de compra (dono, 2026-10-15, substitui os critérios de 14/10: vaga livre e ordem pelo lucro):** o dono tem **sempre as vagas cheias** ("toda a estratégia é ter sempre jogadores à venda"), por isso a pergunta é com que jogador encher a próxima vaga que vagar. Proposta do Claude a partir dos registos (`DISCOVERY.md` §3), aceite pelo dono:
    1. Vagas de venda sempre cheias.
    2. **Revenda:** jogadores do jogo, **com ou sem SALE**, de **valor 10–60 M** (revendem entre 25 e 150 M; primeiro os de **24–60 M**, que rendem mais por vaga: dono, 2026-11-02, Curiosidades ponto 5, `DISCOVERY.md` §3; antes 10–40 M), que cabem em **conta + poupança**; os **mais baratos face ao valor** primeiro (o que uma vaga rende por dia anda com isso; com o mesmo preço/valor, o de maior lucro). Põe-se logo à venda ao máximo.
    3. Para revender, nada acima de 60 M de valor (preço máximo de 150 M, §7.5); **nas últimas 8 jornadas não se sugere nenhuma revenda** (**[S]** 8; o dinheiro que sobra perde-se); ~~a janela avisa se o saldo chegar para um reforço ("90 M parados a 4 jornadas do fim: …", dono, 2026-11-02)~~ **aviso retirado (dono, 2026-12-01: "não gosto do aviso do dinheiro parado")**; os do dono acima de 150 M continuam a 75 % (2026-10-26; antes 100 M).
    4. **Reforço:** rating maior do que o titular mais baixo da **mesma posição geral** (ATA/MED/DEF/GR), de qualquer valor, se couber no dinheiro; sem pressa, esperar 3–4 dias (o preço desce ~4 %/dia); de preferência jovens.
  - **Só SALE (dono, 2026-10-20, substitui o "com ou sem SALE" do ponto 2):** o cartão só sugere jogadores com a etiqueta "SALE" (≤ 1,5 × valor), e mostra a **posição específica** (EE, MC, DC…) em vez da geral (ATA/MED/DEF), a mesma pela qual o reforço compara (§7.9). O suplente continua a ser escolhido pela posição geral, mas também mostra a específica, incluindo no hover dos cansados (§16), para não ter de abrir a lista de transferências no jogo.
  - **Sem teto e também de treinadores (dono, 2026-11-25, D-122, substitui o "Só SALE" acima):** o cartão mostra sempre os **mais baratos face ao valor**, com ou sem SALE e **sem teto** (1,6×, 1,9×…); entram também jogadores à venda por **outros treinadores** (marcados "treinador"; exceção ao "nunca de utilizadores" do §7.6, só para estas sugestões), nunca os do próprio clube. Os limites são os mesmos: cabe no dinheiro; revenda, reforço ou suplente; a mesma ordem. Continua a mostrar a posição específica. O hover dos cansados (§16) continua só com SALE do jogo.
  - **No cartão (dono, 2026-10-15):** a faixa mostra **a melhor hipótese** (a 1.ª pela ordem acima, revenda ou reforço) e o hover **as 5 melhores** (dono, 2026-11-30; antes 3). **Ao clicar** na faixa abre-se **o mercado todo que cabe no dinheiro** (conta + poupança; do jogo e de treinadores, nunca os do clube; mais baratos face ao valor primeiro), não só as sugestões, para o dono explorar (dono, 2026-11-30: no FK Sloga, com 9,7 M, as sugestões eram 5 e 4 eram GR). Filtros por posição geral (Todos, GR, DEF, MED, ATA; só as que têm algum); as marcas da regra (reforço, suplente, pechincha, treinador) ficam na linha. A etiqueta "SALE" só aparece se a melhor a tiver (≤ 1,5×).
  - **Lucro estimado** = preço máximo de revenda − preço; máximo ≈ **2,5 × valor** (**[H]**: as vendas de 14/10 saíram a 2,48–2,49×), **75 %** disso acima de 150 M (§7 ponto 2; antes 100 M).
  - **Pechincha:** preço ≤ **1,25 × valor**, marcado à parte (dono, 2026-10-15; era 1,1×, que nunca aparecia: o jogo vende a partir de ~1,19× e baixa os preços dia a dia, `DISCOVERY.md` §3).
  - **Registo (dono, 2026-10-15):** além dos SALE, o bot guarda todos os anúncios do jogo (`logs/<PC>/transferencias/jogo/`): quando aparecem e saem, com o primeiro e o último preço.
  - **"?" no lucro** quando a liga **não vende ao máximo**: nenhuma venda de um clube da liga a ≥ 2,4× o valor nas transferências dos últimos 3 dias (Espanha, 12–13/10, `DISCOVERY.md`).
  - Só avisa; comprar continua a ser do dono (regra 5).

### 7.8 Guarda-redes, moedas e o porquê do jogador fraco

**Esclarecimentos do dono (2026-09-27):**
- **Guarda-redes:** o "fraco" é o **2.º GK**. Exemplo dele: tem um GK de 100 e um de 60; aparece um de 105 → compra-o, e fica com 3; **põe o de 100 à venda** ao ter os 3; quando vende, **volta a ficar com 2** (105 + 60). Ou seja, nos GK são sempre **2** (titular + o fraco), com 3 só de passagem.
- **Prints:** eram do plantel do Clube A, onde os jogadores mais baixos já tinham esses ratings (69, 73, 69), por isso não são "60". O ~60 é uma ordem de grandeza.
- **Duas moedas** (confirmado): **dinheiro do clube (M€)** para transferências; **boss coins** para amigáveis, treino secreto, estágio e olheiro.
- **Slots:** neste momento **6**, e vão voltar a **4** dentro de umas horas.
- Camisola laranja ou azul = titular (laranja = titular em treino); cinzenta/branca = não titular (confirmado).

**Porque manter o jogador fraco — análise nossa, NÃO confirmada** (o dono já não se lembra do motivo e pediu a nossa opinião). Com os mínimos palpitados (§7.2), depois de vender os suplentes listados:

| Pos | Titulares | Sem o fraco | Mínimo palpitado | Com o fraco |
|---|---|---|---|---|
| ATT | 3 | 3 (no limite) | 3 | 4 |
| MID | 3 | **3 (abaixo)** | 4 | 4 |
| DEF | 4 | 4 (no limite) | 4 | 5 |
| GK | 1 | **1 (abaixo)** | 2 | 2 |

Razões plausíveis:
1. **Mínimo por posição:** nos MID e GK, sem o fraco não se cumpre o mínimo palpitado; nos ATT e DEF fica-se exatamente no limite, sem margem.
2. **Cobertura de lesões e suspensões:** sem reserva na posição, uma baixa obriga a jogar fora de posição. Nas capturas há 3 titulares com cartão amarelo (Jogador 8, Jogador 12, Jogador 15).
3. **Custo quase nulo:** vale 1,5–3,8 M€ nas capturas. Um suplente bom parado prende dinheiro que pode estar em compras.

**Palpite do dono (mais provável, ainda sem certeza): o motivo é não ter dinheiro parado** (razão 3). Ou seja, o jogador fraco é a forma mais barata de preencher o plantel sem prender capital em jogadores que não estão a render.

**Opinião nossa:** faz sentido mantê-lo. Sem ele a rotação **poderia** funcionar em ATT e DEF (no limite), mas em MID e GK depende de os mínimos serem os palpitados, e sem margem nenhuma para lesões.
- **Confirmado (2026-09-27):** os mínimos reais batem certo com os palpitados (ATT 3, MID 4, DEF 4, GK 2 — ver §7.2), e o jogo **bloqueia mesmo listar para venda** quando isso deixaria a posição abaixo do mínimo (testado em ATT/MID/DEF). A análise acima confirma-se: sem o jogador fraco, MID e GK ficariam exatamente no mínimo, sem margem para lesões/suspensões.

- **Ataque dos defesas** (OSMPro Táticas ponto 15; dono, 2026-10-28): o autor pede laterais com ≥ 35–40 de ataque e centrais com ≥ 15–20. O dono já tem esse cuidado à mão; o bot não avisa nem compara por isso. *Para o futuro, sem decisão:* se as transferências forem automatizadas, **pode** ser um critério a ter em conta.

### 7.9 Trocas no 11: a posição específica conta *(dono, 2026-10-16)*

- Só se troca um titular por outro da **mesma posição específica** (p. ex. MC por MC). Um MCO não substitui diretamente um MC; para isso é preciso gastar uma **troca de posição universal** (item do inventário).
- Essa troca fica para **emergência** (p. ex. vendeu-se o titular antes do jogo e não há negócio a fazer). Contra um adversário fraco, e com o objetivo da liga quase cumprido, aceita-se jogar com o titular mais fraco em vez de gastar a troca.
- **Reforçar primeiro onde o titular está abaixo da média da equipa** (dono, 2026-10-16): um GR de 79 numa equipa de média ~73 não precisa de reforço, mesmo que haja um GR melhor barato.
- Quer ter o titular à venda **vendido antes do jogo**: o dinheiro paga o suplente que falta (no caso, um ATA para o banco), e a gestão dos médios vê-se depois.
- **No cartão de compras** (D-058, confirmado pelo dono a 2026-10-16): um jogador do jogo é **reforço** se for melhor do que o titular mais fraco **da mesma posição específica**, e só onde esse titular está **abaixo da média do 11**. Um titular **à venda** conta como quem entraria para o lugar dele: o melhor do resto do plantel na mesma posição específica que não esteja também à venda; sem ninguém, o lugar fica aberto (qualquer um é reforço). A média é a do 11 assim. **[S]** A condição física não entra (um suplente cansado conta como se estivesse em forma).
- **Lugar vazio no 11** (dono, 2026-10-18, FC Van com o DC vendido e o lugar 3 vazio): o passo "Onze" fica amarelo com "Lugar 3 do 11 vazio (DC)", com a posição que a formação pede. Para os reforços, o lugar conta como quem o ocuparia (a mesma regra do titular à venda); cada jogador do banco só cobre um lugar.
- **No máximo 1 suplente no cartão** (dono, 2026-11-02: as 3 sugestões iam todas para a mesma posição). Um **GR** só é pedido quando há menos de 2 disponíveis (lesão ou castigo): o jogo obriga a 2 no plantel, e um GR cansado continua a cobrir. Um **titular com alguém melhor da mesma posição específica no banco** conta como esse jogador: está só a descansá-lo, e o lugar não é para reforçar.
- **Posição sem suplente** (dono, 2026-10-18): uma **posição geral** do 11 (GR, DEF, MED, ATA; escolha do dono, porque pela específica havia 2–7 posições sem suplente por clube) sem ninguém fora dele que a cubra (disponível, não à venda e **com condição ≥ 80**) recebe sugestões de **suplente** dessa posição, qualquer que seja o rating, e vêm **primeiro** no cartão. **[S]** Não tem de ser pechincha: o mais barato face ao valor (o dono não respondeu; escolha do Claude, por ser uma necessidade).

## 8. Estádio

*Fonte: o dono, 2026-09-27.*

Há **3 componentes** a melhorar, cada um com **níveis 0, 1, 2 e 3**:

| Componente | O que dá |
|---|---|
| **Treinos** | **+% de melhoria a cada treino** |
| **Campo** | **+% de melhoria geral da equipa antes do jogo** |
| **Capacidade** | **Aumenta a receita** |

- **Ordem do dono (atualizada 2026-10-25, OSMPro Dicas §12):** **Treinos até ao nível 1**, **Campo até ao nível 1** (do 0 para o 1 é um só ciclo de 18 h em cada um), depois **Treinos até ao máximo**, **Campo até ao máximo** e **por fim a Capacidade**. **Porquê:** com um clube médio há mais jogos equilibrados, e o Campo no nível 1 dá logo +2 % em casa por só mais 18 h; a seguir os Treinos têm prioridade, porque contam todos os dias em todos os jogadores. *Antes:* Treinos até ao máximo, depois Campo, depois Capacidade.
- **Custo:** em **dinheiro do clube** (não são boss coins). **Varia por liga e por nível** (dono, 2026-10-25): no início falava-se de "cerca de 200k"; medido pelo bot: **481 249** (campo de treinos, nível 1 → 2, 2026-10-25, `DISCOVERY.md` §3).
- **Melhoramentos por nível (fechado, 2026-09-27, número exato não é necessário):** do nível 0 para o 1 é **só 1 melhoramento**. Do 1 para 2 e do 2 para 3 são mais, e o número **varia por clube/liga** (Clube A 2→3: 11; clube pequeno na outra liga 2→3: 7), provavelmente pelo nível da liga — mas o dono considera **irrelevante para a automação**: a regra que importa é a **ordem de prioridade** (Treinos ao máximo → depois Campo → depois Capacidade, ver acima), que já não depende de saber quantos melhoramentos cada passo leva.
- **Duração total:** normalmente leva **quase uma época** a levar os 3 componentes ao máximo.
- Liga-se à automação de treinos (§5): o nível de Treinos aumenta o ganho de cada sessão.
- **Eventos de estádio a 4 h: acelerar com boss coins** (dono, 2026-10-28, D-075; "nestas fases talvez compense usar boss coins mais à larga, dentro do aceitável"). Nos eventos em que a obra do estádio leva 4 h (Top Facilities, Stadium Blitz), acelerar custa ~4 boss coins por ciclo (1 por hora que falta, `DISCOVERY.md` §3), contra ~18 num dia normal. O bot acelera, recolhe e põe a seguinte, pela ordem acima, até **40 boss coins por evento** (o dono: "talvez 40"). O dinheiro do clube não trava (saldo e poupança são o mesmo dinheiro, §13). **[S]** Repartido pelos clubes à vez (um ciclo em cada, depois o seguinte), logo que o evento começa; só obras postas já com a duração do evento; fora destes eventos, nunca.

## 9. Patrocinadores

*Fonte: o dono, 2026-09-27.*

- Dão **dinheiro residual**, "tipo **200k**", que **vai subindo ao longo da época**.
- **4 slots**, com **contratos de cerca de 2 ou 3 jogos**.
- É preciso **renovar no fim do contrato de cada slot**.
- **Os ~200k são por jogo, por slot** (confirmado). Conta nossa: com os 4 slots cheios e valores parecidos seriam cerca de 800k por jogo (não confirmado).
- **Ao renovar** aparecem **várias hipóteses, mas é só isco ("bait")**: ninguém escolheria uma hipótese pior, ou seja, há sempre uma opção claramente melhor e é essa que se escolhe.
- **Moeda (resolvido, 2026-09-27): dinheiro do clube**, confirmado pelo dono — 200k em boss coins não faria sentido para um valor residual deste tipo.

## 10. Médico e advogado

*Fonte: o dono, 2026-09-27.*

- **Médico:** cura lesões. Se a lesão for de **2 ou 3 dias**, pode curar **de uma vez** ("1x"), mas **nem sempre** funciona.
- **Advogado:** baixa uma suspensão de **vários jogos para 1 jogo**. **Não remove a suspensão por completo:** fica **sempre no mínimo 1 jogo**.
- **Custo e moeda (resolvido, 2026-09-27): usar não gasta nada.** Ambos **demoram 8 horas** a fazer efeito de graça; **boss coins só são gastos se se quiser saltar a espera** ("skip"), tal como os vídeos de treino (§12.1) — mesma lógica, moeda diferente (aqui é sempre boss coins para o skip, não vídeos).
- **Uso:** o dono usa **sempre** (médico e advogado) — faz sentido, já que o uso base é grátis.
- **[?]** Valor exato do skip em boss coins: não indicado, por confirmar se algum dia interessar.

## 11. Análise do adversário e objetivo da época

*Fonte: o dono, 2026-09-27.*

**Antes de cada jogo**, além de enviar o analista (§6), o dono:
1. Vai ver a **tática do adversário nos últimos jogos**.
2. Vai à **"lista de treinadores"** ver se o adversário **esteve online nos últimos dias**.
3. Vai ao **"valor do plantel"** e olha para o **"valor médio por jogador"**, que lhe dá **uma boa ideia do valor (força) do plantel**.

**Objetivo da época:** terminar **sempre com o maior "valor médio por jogador"**. Segundo o dono, **tem acontecido** com esta estratégia.

- O dono usa o **valor médio por jogador** como leitura de quão valioso é o plantel do adversário.
- **Corrigido pelo dono:** o critério de "mais forte / mais fraco" **não** é o valor médio por jogador. Antes de cada jogo o jogo mostra uma **média do plantel de 0 a 100 em rating (não em preço)**, e **é essa a referência** para saber se o adversário é mais forte ou mais fraco (§1).
- **"Valor médio por jogador"** = dinheiro (preço), conta o **plantel todo**. Mesmo com os jogadores fracos (§7.8), o dono costuma ficar **sempre com o plantel mais forte**.
- O objetivo é ter o maior **da liga**, "porque resulta em mais jogos ganhos".
- **Duas métricas diferentes:** *valor médio por jogador* (preço, plantel todo; objetivo de fim de época e leitura do adversário) e *média do plantel 0–100* (rating; mostrada antes de cada jogo; usada para escolher a formação).

## 12. Vídeos promocionais: o que o jogo oferece

*Fonte: o dono, 2026-09-27. Em curso: o dono ainda pode acrescentar mais usos.*

### 12.1 Treinos

- Ver **1 vídeo retira 2 horas** ao tempo de um treino.
- **Máximo de 4 vídeos por ciclo de 3 horas** (não por hora — ver confirmação abaixo) → dá para retirar **8 horas** (4 × 2 h), **distribuídas** por vários jogadores ou **todas ao mesmo jogador**.
- Na prática, 4 vídeos num jogador **acabam-lhe a sessão de treino**, que dura **8 horas**.
- **A duração varia com o momento do jogo.** Normalmente 8 h, mas **em certas alturas os treinos baixam para 2 h por jogador**: as mesmas alturas em que as transferências permitem **6 slots em vez de 4** (§7.8). É provavelmente o que o prior art (`PRIOR_ART.md`) observou (7200 s = 2 h). **Ler a duração real no jogo, nunca fixá-la no código.** O dono diz que é **por isso que automatizar vai ser bom**: com sessões de 2 h há muito mais recolhas e recolocações a fazer.
- **Regra do bot para os vídeos de treino (dono, 2026-10-05): uniformizar.** Cada vídeo vai para a sessão com mais tempo em falta (entre os 4 treinos de cada clube, e entre os clubes), para todos acabarem por volta da mesma hora.
- Liga-se à checklist (§6): as **4 sessões de treino têm de estar concluídas no dia do jogo**; os vídeos são o que permite encurtá-las.
- **Limites separados** (confirmado): o teto dos vídeos de treino é **independente** do teto dos vídeos da loja (boss coins).
- **Renovação (resolvido, 2026-09-27): não é de hora a hora.** Depois dos 4 vídeos, o próprio jogo diz: *"Atingiste o número máximo de vídeos que podes ver aqui. Regressa dentro de **3 horas** para veres um novo vídeo!"* Ou seja, o ciclo de treino é **4 vídeos por 3 horas**, não 4 por 1h como os vídeos da loja (§12.2). Confirmado por captura de ecrã do dono.

### 12.2 Loja: vídeos que dão boss coins

- Na loja, ver vídeos **dá boss coins**.
- **Limite confirmado (2026-09-27): 9 vídeos**, não 10 — corrige o palpite inicial do dono e a leitura do prior art (que reportava um `threshold` de 10 noutro contexto/liga; ver `PRIOR_ART.md`).
- **Tempo de espera confirmado: 1 hora.** Ao atingir o limite, o jogo pára a secção durante 1h (o dono não distinguiu se é fixo ou conta do último vídeo, mas o valor de 1h fica confirmado).
- **[?]** Continua por confirmar se, ao ver os 9 vídeos, há **recompensa extra** (o dono tinha mencionado isso para o limite antigo de "10"; por reconfirmar com o número certo).
- **Cada vídeo dá 1 boss coin** (confirmado pelo dono).
- **Treinos primeiro (dono, 2026-10-14):** entre dois vídeos da loja, se um treino já acabou, o bot pára a série, recolhe e põe os treinos, e vê o resto dos vídeos na passagem seguinte (a janela da loja continua aberta). Nos eventos de treinos de 2 h, uma série de ~20 min custava muito.
- **Conta (atualizada):** 9 vídeos = 9 boss coins por ciclo de 1 hora (mais a possível recompensa extra, por confirmar). Um amigável custa 4 (§6), ou seja, um ciclo paga mais de 2 amigáveis.

### 12.3 Finanças/poupança: vídeos de dinheiro

- Uma vez a cada **24 horas** (o dono acha; não tem a certeza), há **3 vídeos** que dão **dinheiro do clube residual**:
  1. **1.º vídeo:** cerca de **300k**
  2. **2.º vídeo:** cerca de **600k**
  3. **3.º vídeo:** **3 boss coins**

## 13. Finanças e poupança

*Fonte: o dono, 2026-09-27.*

- O dinheiro pode ser **trocado entre os fundos do clube e a poupança**.
- A **poupança rende "juro"**, oferecido **no final do jogo do dia**.
- Por isso **convém ter sempre todo o dinheiro na poupança** e não nos fundos do clube.
- **Só se pode transferir tudo de uma vez**, não parte: por exemplo, não dá para "transferir 10 milhões dos meus 50 para a poupança". É tudo ou nada.
- Notas nossas (não ditas pelo dono): como é tudo ou nada, **qualquer compra obriga a tirar todo o dinheiro da poupança**; convém voltar a depositar o que sobra o mais depressa possível, sobretudo antes do jogo do dia (é aí que o juro conta). O prior art reporta um endpoint que devolve saldo e poupança em separado (`PRIOR_ART.md`).
- **Enviar e depositar** na poupança funcionam **da mesma forma: sempre tudo** (confirmado).
- **Taxa do juro (confirmada, 2026-09-27): 2% por dia de jogo.** Três exemplos do dono, em dois clubes/ligas diferentes:
  - Clube A: 5,45 M€ → 109k (2,00%)
  - Clube A (outro dia): 26,6 M€ → 534k (2,01%)
  - Clube B (outra liga): 3,8 M€ → 76k (2,00%)
- **Depósito automático (dono, 2026-10-12):** **pouco antes de cada jogo**, o bot deposita na poupança tudo o que estiver nos fundos (patrocinadores, vendas), para o juro do fim do jogo contar. O dono pediu 2 min antes; ficou **5 min** (o bot acorda a essa hora e deposita antes de tudo o resto) e qualquer passagem nos últimos **15 min** também deposita, porque uma série de vídeos pode atrasar o acordar. Mais cedo não: o dono pode ainda tirar o dinheiro para comprar. Sem mínimo. Se o jogo recusar, não insiste até ao dia de jogo seguinte.
- **Pré-época (dono, 2026-10-15):** o dono acha que o juro também é pago na pré-época, no fim de cada dia, mesmo sem jogo. O bot deposita **5 min antes da hora do 1.º jogo do campeonato, em cada dia da pré-época** (a mesma regra dos 15 min). **[H]** Juro na pré-época: por confirmar, comparando a poupança antes e depois dessa hora.
- **Dias sem jogo do clube (dono, 2026-10-24; teste, D-067):** o bot deposita também antes da hora do jogo seguinte nesse dia, e regista uma vez por dia o dinheiro do clube pouco antes do fim do dia (`logs/<PC>/poupanca/`). **[?]** Se a poupança sobe ~2 % na noite sem jogo, o juro é pago sem jogo.
- Consequência (nossa): a 2% por dia, dinheiro nos fundos do clube "custa" 2% por dia em juro perdido (50 M parados = 1 M/dia). Reforça o palpite do dono sobre o jogador fraco (§7.8): dinheiro preso num suplente valioso também não rende juro.

## 14. Notas de implementação (nossas)

- Tudo é **determinístico** → funções puras `(estado do jogo) → decisão`, testáveis sem tocar no jogo (44 testes).
- Os especialistas mudam sempre que o plantel muda (compras, vendas, lesões, aniversários) → boa candidata a automatizar mesmo com tática manual.
- Os endpoints para **ler/escrever** tática e especialistas são **desconhecidos** (o prior art só viu chaves `TeamTactic_{liga}_{equipa}` no localStorage). Ver `PRIOR_ART.md` §"Por verificar".
- **Eventos do jogo (dono, 2026-10-14):** as definições de cada liga lêem-se de hora a hora e, entre as 05:30 e as 07:00, de 10 em 10 min, para saber a que horas os eventos começam (`events.check_every`). Uma mudança fica no registo com as duas leituras entre as quais aconteceu.

## 15. Estádio e patrocinadores

*Fonte: o dono, 2026-10-07.*

**Estádio**
- ~~Não há "recolher": uma melhoria acaba e a seguinte **põe-se a correr**, nada mais.~~ **Errado (medido em 2026-10-24, `DISCOVERY.md` §3):** uma melhoria acabada só conta depois de **recolhida**; pôr a seguinte antes perde-a. O bot recolhe as acabadas e só depois põe a seguinte (D-066). Acelerar com boss coins até ao fim conta logo, sem recolher.
- **Ordem das partes:** campo de treinos até ao 1 → campo até ao 1 → campo de treinos até ao máximo → campo até ao máximo → capacidade (§8, 2026-10-25). **[H]** Ao trocar de parte a meio de um nível, os ciclos já feitos da outra parte parecem ficar guardados (`cycleProgress` é de cada parte); por confirmar quando acontecer.
- **Duração de uma melhoria (dono, 2026-10-09):** **18 h** normalmente; nos **eventos** do estádio, **4 h**. Há eventos destes para outras coisas também (p. ex. treinos). Visto nos registos: campo, 3 melhorias seguidas de 18h00. **[S]** As outras partes (treinos, capacidade) duram o mesmo. O jogo só dá a hora em que a melhoria acaba; o quadro calcula o início como "fim − 18 h" (ou "fim − 4 h" se a viu começar num evento) e, quando não dá para saber, mostra só o tempo.
- **Em todas as equipas**, sempre que houver dinheiro.
- Se não houver dinheiro nos fundos, ver a **poupança**: se tiver, tirar tudo (§13: é tudo ou nada), pagar a melhoria e **voltar a depositar o que sobra** o mais depressa possível.
- Se **nem com a poupança** chega, **não faz nada** (nem tira a poupança).
  - **Como o bot faz (aceite pelo dono, 2026-10-08):** o jogo não dá o preço da melhoria (`GET stadium` não o tem), por isso o bot não sabe de antemão se chega. Faz assim: tenta com os fundos; se o jogo recusar, tira a poupança e tenta outra vez; se recusar de novo, **deposita tudo** (a poupança é tudo ou nada, por isso o dinheiro que já estava nos fundos também vai) e só volta a tentar quando o total (fundos + poupança) subir. O dono: **fundos a 0 nunca são problema.**
- O dinheiro pode aparecer de repente (p. ex. **um jogador vendido**): por isso o bot **volta a verificar o saldo e a poupança** regularmente, não só quando um temporizador acaba.
- Cada melhoria é um temporizador (`DISCOVERY.md` §3): o bot acorda quando acaba.

**Patrocinadores**
- Quatro espaços (slots). Cada espaço livre recebe a proposta que paga **mais por ronda** (`sponsorRevenueForTeam`, que já inclui o bónus); em empate, o contrato mais curto.
- **Sempre a melhor para cada espaço** (dono, 2026-10-07): o mesmo patrocinador pode repetir-se; se o jogo recusar uma proposta nesse espaço, usa-se a seguinte melhor. Não há espaços bloqueados, só preenchidos ou vazios. O ecrã mostra 4 propostas por espaço; a API devolve 12.

## 16. Condição física dos titulares

*Fonte: o dono, 2026-10-07.*

- A condição (`fitness`, %) mostra-se a **amarelo abaixo de 80** (79 amarelo, 80 verde).
- Um **titular** (onze) com a condição a amarelo **convém ser trocado 1 jogo para descansar**.
- O bot **só avisa** (quadro e registo, uma vez por jogador até recuperar); não troca ninguém, porque o onze e a tática são do dono.
- Só contam os titulares (`lineup` 1 a 11) e não lesionados; o banco não interessa. O limiar do vermelho está por apurar.
- **Sem suplente** (dono, 2026-10-13): quando um titular cansado não tem quem o substitua na posição, o dono compra outro para o descansar (§19, compras). A linha dos cansados diz `(sem suplente DEF)` e, ao passar o rato, mostra até 3 jogadores do **SALE** dessa posição que caibam no dinheiro do clube. **Só sugestão:** comprar é uma escrita nova (regra 5).
  - **[S]** Suplente = um jogador da mesma posição (ATA/MED/DEF/GR) que não está no onze e não está lesionado nem castigado, seja qual for a condição.
  - **[S]** Dinheiro do clube = o mesmo total do cartão (conta + poupança).
- **Poupar antes de um jogo importante** (dono, 2026-10-22; ideia a partir do OSMPro, Dicas: Wb43-ZjbXw8, GvYVpCHb-SA): um titular ainda verde que, se jogar o **próximo** jogo, chegaria ao **seguinte** abaixo de 80 avisa na linha dos cansados: "Kane 83%: se jogar contra o Elche, chega a ~79% contra o Real Madrid". Só quando o próximo **não** é importante e o seguinte **é**; só olha um jogo à frente (dono).
  - **Jogo importante** (dono): (a) adversário **mais forte** (a força do onze de cada um, com a vantagem de casa, a conta do §1) **ou** (b) **confronto direto** (≤ 2 lugares na tabela, §1). Porquê os dois: contra um mais forte precisa-se do onze inteiro para ter hipóteses; contra um rival direto os pontos contam a dobrar (os que ganhamos e os que ele perde).
  - **Revisto (dono, 2026-10-29; substitui as duas linhas de cima no que toca a poupar):** (1) o **confronto direto** só conta como importante se o rival tiver também **pelo menos 95 %** da nossa força **[S: 95 %]**; um rival direto muito mais fraco não é importante. (2) Só se poupa **para o jogo mais difícil:** o seguinte tem de ser importante **e** pelo menos **5 % mais difícil** do que o próximo (a força do adversário a dividir pela nossa, com a casa, a conta do §1; maior = mais difícil). Os 5 % são a vantagem de casa e cobrem o erro das estimativas antes da análise (dono, 2026-10-29). Também quando os dois são importantes. Código `theory/fitness.important_match`, `spare_for` (D-078). Vale para tudo o que usa "a poupar" (linha dos cansados, banco); a formação do §1 deixou de usar (dono, 2026-11-10, D-101). O símbolo de perigo do confronto direto na janela (§1) não muda.
  - *Porquê:* SV Ried (5.º, 96), 2026-10-29: amanhã o Rapid Vienna (2.º, 95, em casa), depois o Rheindorf Altach (3.º, 88, fora). O Altach contava como importante só por estar a 2 lugares; o Rapid, a 3 lugares e um pouco mais fraco, não. O bot sugeria poupar o N. Paz (82 %) no jogo mais difícil para o mais fácil. Com a casa a contar, o Rapid em casa tem 94 % da nossa força e o Altach fora 96 % (ainda importante pelos 95 %): sem margem, o bot continuava a poupar o Paz por 2 pontos; daí os 5 %.
  - *Dica de torneio, sem regra (dono, 2026-11-01; OSMPro Torneios ponto 5):* em calendários apertados o autor poupava fora para ter a equipa fresca em casa e no mata-mata (x-fecXwX-v8). Fica a regra acima; a casa já entra na dificuldade.
  - **Eliminatória por sortear** (dono, 2026-11-16; Betis, último jogo do grupo da Taça dos Vencedores, 2.º lugar já garantido): depois do último jogo de uma fase, o jogo seguinte só aparece no calendário com os dois clubes a 0 (`homeTeamId`/`awayTeamId` = 0, os oitavos da taça), por isso o bot não via o "jogo seguinte" e calava-se. Passa a contar como **jogo seguinte importante, adversário por sortear**: **[S]** é eliminatória (§6: justifica mais preparação) e a dificuldade é desconhecida, por isso vale o ramo sem dificuldades de cima (avisa se o **próximo** jogo não for importante). Só quando o clube **ainda pode passar** o grupo **[S]**: passam os 2 primeiros (16 clubes nos "Round of 16", 8 grupos de 4; deduzido, não visto) e conta-se que está fora quando 2 ou mais do grupo já têm mais pontos do que ele pode chegar a ter. Só a **1.ª mão** (a 2.ª tem a 1.ª no meio e o adversário já se vê). Texto: "van Dijk 81%: se jogar contra o Konyaspor, chega a ~77% contra o adversário dos oitavos-de-final (por sortear)".
  - **Moral baixa** (dono, 2026-10-28; OSMPro Série ponto 7: o autor viu a moral cair para 91/86 depois de uma derrota): na mesma linha dos cansados, "⚠ Moral baixa: X 75" para os titulares com moral **abaixo de 80** **[S]**. Raro: nos registos, 6 em 1 445 leituras dos titulares do dono (mediana 100). Só avisa.
  - **Queda por jogo: 4 pontos** (medido, 2026-10-22: 208 casos de titulares que jogaram dois jogos seguidos, ~24 h entre eles; mediana −4, entre 0 e −6; 100 → 95–96, 90 → 86). **[S]** Vale para jogos diários; com 2 dias entre jogos recupera mais. **[S]** Os bónus do jogo (estágio, logins) não entram na força do jogo seguinte, porque ainda não se sabem. **[S]** O onze dos outros só se vê depois da análise: a força do adversário é a dos **11 melhores dele num 4-3-3**. Opções do SALE = os jogadores do jogo com a fita "SALE" na lista de transferências da liga (§7.6), da posição em falta, preço ≤ dinheiro, os de melhor rating primeiro.

## 17. Recompensas diárias: início de sessão, missões e vídeos acumulados

*Fonte: o dono, 2026-10-07. Pedidos observados com `inspect-writes` (`DISCOVERY.md` §3).*

**Missões por fazer à mão (dono, 2026-10-25):** no topo da janela, ao lado de "Missões N/3", o bot avisa "Por fazer: …" das missões do dia que só o dono faz (comprar, vender, olheiro, pôr na lista: `progressType` ≥ 1000), e nas **últimas 3 h** do dia de qualquer missão por fazer. Sem as 3 missões não há prémio do dia (perdido a 17, 22 e 24/10). Trocar a missão com um vídeo foi visto e posto de lado: troca por outra, não a dá como feita.

**Previsão de um jogo real (dono, 2026-10-25: "melhor que perder as coins sempre"):** sempre que há um jogo aberto para prever e não há previsão feita, o bot prevê **1-1** **[S]** (o resultado exato mais comum no futebol; o prémio só vem com o resultado exato). Depois do jogo, com o resultado, fecha a previsão como o site (certa: os prémios entram; errada: só limpa), para a seguinte abrir. Prémios vistos: 3, 5 e 10 boss coins, 1 M de fundos, itens de posição.

**Prémio de fim de época (dono, 2026-10-25: "se eu me esquecer o bot levanta"):** reclamar o de cada época acabada ainda por reclamar (boss coins).

**Início de sessão** (uma vez por dia, quando `user/dailylogin` diz `isClaimable`)
- Reclamar. O site gasta a recompensa logo na carteira certa; o bot faz o mesmo: **energia** → carteira de energia; **boss coins** → carteira de boss coins (o dono: "vão para a carteira, não há nada a ver").
- Qualquer outra recompensa (p. ex. o saco do dia 21): reclamar e **deixar no inventário**, sem gastar. **[S]** O pedido que a gasta nunca foi observado.
- **Janela "Unclaimed Energy"** (energia por reclamar, p. ex. depois do prémio das missões; aparece no browser dos vídeos e tapa o jogo): carregar **sempre em Claim**; a energia vai para a carteira de energia (dono, 2026-10-09: "dá claim sempre"; D-028).
- **Janela das boss coins por reclamar** ("Boss Coins não reclamadas", vista pelo dono a 2026-10-15): igual, **Claim**; as boss coins vão para a carteira (D-055). No browser dos vídeos o título é "**Unclaimed Boss Coins**", com um botão **Claim** (visto na captura de 2026-10-15 16:08, PC do trabalho); o bot aceita esse título e variantes.

**Missões**
- As **3 missões diárias** (as que têm `order`) reclamam-se quando o progresso chega ao objetivo (`threshold`, do catálogo `missions`). O bot já treina jogadores, por isso são as que se cumprem sozinhas.
- Depois de reclamar as 3, abre-se a **recompensa do dia**: a missão sem `order` cujo `sourceType` é **o dia de hoje** da semana (calculado a partir de `endDateTime`: semana de 7 dias, que mudam às 04:00 UTC). As dos dias seguintes também aparecem na lista, mas **nunca se reclamam antes do dia delas**; no máximo uma por dia. O jogo pergunta "guardar" ou "usar já": o bot escolhe **sempre guardar**, ou seja, reclama e **nunca gasta** o prémio (fica no inventário). Se o jogo recusar o pedido, o bot não insiste nesse prémio até ser reiniciado.
- Só se reclama o que o próprio quadro de missões do jogo mostra como disponível.
- **Missão acabada à mão (dono, 2026-10-31):** a leitura do quadro (de 3 em 3 min) que vir uma das 3 diárias pronta a reclamar acorda o bot para uma passagem já, sem esperar pelo próximo evento (até ~6 min, porque a leitura das missões pode ter 5 min). O prémio do dia não acorda: com o inventário cheio fica aberto e pediria uma passagem a cada leitura; é reclamado na mesma passagem da 3.ª missão.
- **Dinheiro no inventário (dono, 2026-10-15): "claim sim, usar não".** O que é só dinheiro (**boss coins** e **dinheiro do clube**, p. ex. a recompensa do dia das missões) vai logo para a carteira, como o "Claim" do jogo; os outros itens (trocas de posição, treino +100, treinador universal) ficam no inventário para o dono usar. O dinheiro do clube vai para o clube com **menos dinheiro** (fundos + poupança) nesse momento (escolha do dono). Antes ficava tudo no inventário e o jogo mostrava "Boss Coins não reclamadas".

**Vídeos acumulados (troca de posição)**
- A cada 10 vídeos (contador `RewardedVideoCounterPositionModifier`), quando `isClaimable`, reclamar: o item ("Switch") vai para o **inventário** e **não se usa**. O contador é alimentado pelos vídeos que o bot já vê.

**Limites do jogo (regra geral)**
- O inventário tem um limite por item (`inventoryLimit`, catálogos `actionrewards` e `rewards`). O bot **não reclama** se o item ficasse acima do limite.
- Nunca se usam os itens do inventário (isso exige escolhas: jogador, posição...). É decisão do dono. **Exceção (D-039):** os que vão expirar usam-se 4 h antes (§20).
- O bot respeita o jogo: sem pedidos repetidos para o que o jogo recusou.

### Registo dos boss coins (dono, 2026-10-28: "onde foram os boss coins")

- A cada leitura da carteira (a do quadro, de 3 em 3 min), a diferença desde a anterior divide-se pelo que o bot fez: **vídeos da loja**, **recompensas** (início de sessão, missões e vídeos acumulados, inventário, sacos, prémio de fim de época), **amigáveis**, **treinos acabados**, **estádio**; o que sobra é **fora do bot** (o dono à mão no jogo, p. ex. o olheiro, ou algo que o bot não regista). Uma linha em `logs/<PC>/carteira/` sempre que o saldo muda; uma vez por dia, no log do dia, o resumo do dia anterior: "Boss coins (2026-10-28): +80 vídeos da loja · −56 amigáveis · −40 estádio · −15 fora do bot · saldo 3 275".
- **[S]** Dois PCs com o bot ao mesmo tempo veem os gastos um do outro como "fora do bot". Uma leitura entre um gasto e o seu registo mostra-o como "fora do bot" e a seguinte desfaz: o total do dia está certo.
- **Ponto de partida (dono, 2026-11-24; D-121):** quando o bot liga, o saldo lido é o ponto de partida; o que mudou antes disso não conta. Mostra-se saldo agora − saldo ao ligar (negativo se se gastou mais do que se ganhou).
- Por fazer (dono, "mais tarde"): dizer **o quê** foi o "fora do bot" (olheiro, estágio…), depois de ver que leituras do jogo mostram cada coisa (regra 7).

## 18. Médico e advogado

*Fonte: o dono, 2026-10-09. Pedidos em `DISCOVERY.md` §3 (médico observado; advogado e levantamentos por analogia, aceite pelo dono).*

- **De graça**, com um timer de 8 h; no fim **levanta-se** (como um treino). **Sem vídeo** para encurtar no PC.
- **Médico:** **todos** os lesionados (onze, banco ou fora), **logo** que se lesionam. Pode usar-se **várias vezes por jornada** (às vezes tira 1 jogo, às vezes 4). Com 2 lesionados ao mesmo tempo, tenta os dois; se o jogo só deixar 1, o outro espera.
  - **Ordem (dono, 2026-11-03, D-087; OSMPro Outros ponto 4):** primeiro quem tem **menos jogos fora** (um tratamento tira quase sempre 1, às vezes 2: pode chegar para jogar), por último os **dispensáveis**. Dispensável = à venda, ou fora do onze e do banco (dono: "as duas coisas"); a 2.ª parte não se lê, porque o jogo tira do onze e do banco todo o lesionado (`DISCOVERY.md`), e por isso conta só quem está à venda. **[S]** Empate: a ordem em que o jogo os lista.
- **Advogado:** a mesma lógica para os suspensos, mas **só 1 vez por jornada** por jogador. **Só com 2 ou mais jogos de suspensão:** com 1 jogo o jogo não deixa pôr no advogado (dono, 2026-10-09; coerente com §10, o advogado baixa para 1 jogo). O quadro mostra na mesma o suspenso.
- Uma falha aqui nunca encrava as outras tarefas do bot; o quadro mostra a mudança logo a seguir (D-026).

## 19. Plano de época: criar a liga e ganhar distância cedo

*Fonte: o dono, 2026-10-12 (conversa sobre ganhar mais jogos e campeonatos; a conta das boss coins está em `WORKLOG.md`, 2026-10-12).*

- **Como o dono escolhe agora (dono, 2026-10-25; na prática substitui "criar a liga"):** não tem criado ligas ("não tem feito sentido"). Entra numa **liga cheia de treinadores humanos**, num **clube médio** que ainda tenha **pelo menos 2 dias de pré-época**, com um **plantel com muitos jogadores**. Prefere trabalhar a equipa desde a pré-época. *Alternativa vista no OSMPro (Dicas §6), não usada:* pegar num clube a meio da época perto do objetivo para fechar um país; o dono acha que em meia época subia facilmente até ao objetivo (p. ex. 13.º), mas não muda a estratégia nem o bot.
- **Atualização anual das ligas** (dono, 2026-10-28; OSMPro Atualizações ponto 6): todos os anos em **julho–agosto** o jogo atualiza, em 2–3 passagens, os objetivos dos clubes, as notas dos jogadores (pela época real) e os plantéis (transferências reais); as ligas pequenas podem ficar anos sem atualizar. Notas e valores dos plantéis do dono mudam sem treino. Lembrete na rotina semanal (`docs/VERIFICACAO.md`): em julho–agosto, ver nos registos dos jogos quem mudou de nota e de valor. Próxima: ~julho de 2027.
- **Ligas sem itens** (dono, 2026-10-28; OSMPro Atualizações ponto 4, 2023): o criador pode tirar os itens à época; uma liga assim **só entra por convite** (não abre ao público) e **dá menos boss coins no fim**. Evitar um convite para uma destas se houver alternativa. As ligas abertas que o dono escolhe têm sempre itens.
- **Criar a liga** (o plano de 2026-10-12, hoje pouco usado). Cada criação custa entre **~200 e ~350 boss coins**, conforme a liga (dono, 2026-10-25: há ligas de 200).
- **Começar logo com o clube de maior valor do plantel** da liga (ao criar a liga, o jogo deixa escolher o clube). Como as automações tornam tudo mais eficiente (treinos, amigáveis, vídeos, poupança), quanto mais cedo o plantel for o melhor, **mais depressa ganha distância** para os outros.
- **Estágios: até 3 por época** (10 + 20 + 50 = 80 coins). Os 3 seguintes (100, 200, 500) são exponencialmente mais caros; com a distância ganha cedo, deixam de ser precisos.
- Conta do dono: com ~190 boss coins por dia, a liga (~350), os 3 estágios (80) e os amigáveis (≈28 coins por dia por equipa) dá para **4 equipas**.

*Mais respostas do dono, 2026-10-13:*

- **Objetivo de longo prazo: domínio mundial.** Conquistas em todos os países, pela **ordem alfabética** dos países. **O jogo conta o país com qualquer uma das 3** (campeonato, taça ou objetivo da época, numa liga "Major"; verificado no código do site em 2026-10-14, `DISCOVERY.md`). **Um país fica feito com uma das 3; não se fazem as 3** (dono, 2026-11-01; OSMPro Feitos ponto 1; substitui a regra antiga "só feito quando não falta nada"). Para fechar um país depressa, serve entrar numa liga já avançada, num clube livre acima do objetivo (OSMPro).
- **Fechar todas as conquistas do jogo** (dono, 2026-10-30): além do domínio mundial, quer, ao longo do tempo, fechar todas as conquistas (`users/{id}/achievementprogresses`; a 2026-10-30, 45 de 68). Sem nada no bot, nem ordem ou regra decidida.
  - *O que o dono disse (2026-10-30):* **Founder:** ainda não criou nenhuma liga (o Qarabag foi um clube "indisponível" de ~120 boss coins numa liga existente, e só entrou 1 treinador real); criará uma a seu tempo, só para a conquista. **Winners Cup:** acha que é a competição para que algumas épocas dão bilhete; talvez Bélgica e Espanha dêem, e ainda não sabe se joga (quase 1 mês). **[?]** O que é e se conta como torneio. **VIP League, torneios, Lendas:** a seu tempo. **Loyalty e Club Legend:** repete alguns clubes no fim. **Top-100:** conta lá chegar com o domínio mundial.
- **Que clube escolher** ao criar a liga: em regra o de **maior valor e mais jogadores**, sobretudo nas ligas que o dono não acompanha. Pode escolher outro **muito perto do melhor** por gosto pessoal. Não é obrigatoriamente o de melhor onze. *Em observação (dono, 2026-10-14: "vamos indo vamos vendo"; regra igual por agora):* o objetivo da época não segue a força do plantel (`DISCOVERY.md`) e o país conta com o objetivo; um clube com mais folga entre objetivo e força pode ser mais seguro do que o mais forte (o mais forte pode ter objetivo 1.º).
- **Estágios: só em momentos cruciais**, como eliminatórias da taça contra adversários difíceis. Não há calendário fixo.
- **Quando criar a liga seguinte:** quando apetecer ao dono, sem regra. Sinal de que pode valer a pena: o campeonato atual a acalmar (equipas desistem, mais jogos contra bots, plantéis mais caros, transferências mais lentas).
- **Mercado no arranque:** vender os piores até ficar só com o necessário (**onze + banco**); depois, rodar como se faz agora (§7).
- **Prioridade da época: as 3 conquistas** (campeonato, taça e objetivo), sem uma acima das outras: com o bot, a teoria e o melhor clube, o dono conta ganhar tudo.
- **Taça:** jogos a uma mão, no máximo 4 (oitavos, quartos, meias, final).
- **Objetivo da época:** o clube diz no início um lugar (p. ex. 7.º, 3.º); acabar nesse lugar ou acima cumpre. Com um clube cujo objetivo é o 1.º, não ganhar o campeonato é falhar a época.
- **Todos os países**, mesmo os de ligas fracas (o objetivo é 100 % do mundo). **[?]** Ordem alfabética provavelmente em português, como o jogo os mostra em português.
- **Banco:** 2 atacantes, 2 médios, 2 defesas e 1 guarda-redes, mais alguma folga para ir rodando as vendas. Os piores vendem-se **sempre ao preço máximo** (§7).
- **Fim da época:** o dono fica **sempre até a liga acabar**. Se falhar uma conquista, não dá para ficar: a época termina e é preciso criar uma liga nova nesse país.
- **Poupar coins quando a época está segura** (dono, 2026-10-13, a partir de uma ideia do Claude): no fim da época muitos treinadores já desistiram e há muitos clubes com bots, por isso faz sentido poupar. Fazer **só 1 amigável** em vez de 4 quando: há **+10 pontos** sobre os adversários, e/ou não há mais jogos importantes até ao fim da época, ou o plantel do dono vale **muito mais** do que o dos outros.
  - **[S] Proposta do Claude, por confirmar:** a decisão é por jogo; o jogo perigoso (confronto direto, como o alarme da janela, ou taça contra plantel mais forte) tem sempre os 4.
  - *Respostas do dono (2026-10-13):* os pontos de avanço contam-se **sobre o 2.º** (com a liga criada e o melhor clube, o dono conta ir sempre em 1.º). O número 10 foi "por alto": **[?]** a calibrar com a diferença real nas ligas atuais. **Taça: igual ao campeonato** (o modo poupança também se aplica). **Intense Friendlies:** sem certeza; numa fase adiantada, já a dominar, talvez **2 amigáveis por dia** em vez de 8; depende sempre da fase da época **[?]**. **[?]** "Plantel muito maior": sem resposta ainda.
  - *Dados para calibrar (leitura de 2026-10-13, ligas em que o dono entrou, não criadas):* liga de 20 clubes, 16 de 38 jogos feitos: dono em 2.º a 1 ponto do 1.º; o seu plantel é o mais valioso, 1,20× o 2.º. Liga de 12 clubes, 14 de 22 jogos: dono em 3.º, a 7 pontos do 1.º; o seu plantel é só o 6.º em valor (o 1.º vale 1,10× o 2.º). Nas duas, os planteis do topo estão perto uns dos outros (1,1–1,2×): **um limite de 1,5× quase nunca disparava**, e +10 pontos não acontece em nenhuma.
  - **[S] Proposta do Claude (2026-10-13), em vez dos 10 fixos:** poupar quando o **avanço sobre o 2.º for igual ou maior do que o número de jogos de campeonato que faltam** (com 10 por jogar, 10 pontos; com 4, 4). Acompanha a fase da época, como o dono pediu; matematicamente campeão é avanço maior do que 3 × jogos que faltam.
  - **Em aberto por decisão do dono (2026-10-13):** discutir de novo no futuro, de preferência com números de uma liga criada por ele. Por decidir: a regra dos pontos (10 fixos ou "avanço ≥ jogos que faltam"), a condição do plantel muito maior (que valor, ou sai) e o Intense Friendlies (2 por dia?). Nada a construir até lá.
- **Passagem para o torneio de campeões:** o dono acha que **tudo** desaparece (dinheiro e poupança) e que todos recomeçam iguais. **[?]** Para analisar no fim de uma época com bilhete.
- **Competições sem evolução (dono, 2026-11-01; OSMPro Competições ponto 5):** antes de entrar numa competição de plantéis iguais, sem treino, amigáveis ou mercado, o dono avisa, e decide-se nessa altura como desligar o bot nesse clube. Hoje o bot não distingue o tipo de liga.
- **Compras:** conforme a necessidade. Se só há um jogador numa posição e está a ficar cansado, compra-se outro para o descansar. Com tudo tranquilo, compra-se o mais valioso que o dinheiro permita, de preferência no SALE (nem sempre há).
- **Nada passa de uma liga para a outra.** Exceção: no fim da liga às vezes ganha-se um **bilhete para um torneio de campeões**. O dono costuma jogá-lo; aí passa o plantel e quase tudo, mas **não conta para o domínio mundial**. Na passagem para o torneio convém ter tudo em jogadores, porque o dinheiro desaparece (ver "Passagem para o torneio de campeões" abaixo).
- **Duração:** sempre 1 jogo por dia: 4 dias de pré-época, depois o campeonato e a taça, e o último dia. O tamanho da liga é o do país (não se escolhe).
- **Taça:** a preparação é a mesma do campeonato, mas um jogo a eliminar justifica um estágio mais facilmente. Se o jogo da taça for contra um bot muito fraco e houver a seguir um jogo difícil do campeonato contra um adversário direto, pode poupar titulares na taça.
- **Várias equipas:** o jogo dá **4 lugares** por conta. A partir de agora, ligas criadas pelo dono, um país de cada vez pela ordem alfabética; às vezes também um torneio de campeões.
- **Na janela (dono, 2026-10-13):**
  - *Força da equipa* num círculo (o número do jogo, `DISCOVERY.md`): a do clube do dono sempre; a do adversário **também antes da análise**, estimada (o onze provável dele, §1, no campo ao passar o rato, dono 2026-11-03; antes os melhores num 4-3-3), e **atualizada** com o onze real dele depois da análise (dono, 2026-10-25; antes só aparecia depois da análise). **[S]** Cores: a do clube do dono azul (neutra); a do adversário comparada com a nossa: verde se for 2 ou mais abaixo, vermelho se for 2 ou mais acima, amarelo se estiverem a menos de 2.
  - *Hover no lugar do campeonato:* os 3 primeiros com os pontos (se o clube estiver abaixo do 3.º: os 2 primeiros e o clube) e o objetivo da época ("Objetivo: 4.º ou acima"). Com o título **matematicamente garantido**, o cabeçalho diz "Campeões" em vez de "1.º Campeonato". **[S]** Garantido = em 1.º e o 2.º não consegue chegar aos nossos pontos nem ganhando todos os jogos de campeonato que lhe faltam (o empate não conta como garantido: o critério de desempate do jogo não é conhecido).
  - *Hover no valor do plantel (dono, 2026-10-15):* a tabela do jogo por valor do plantel (clube, valor, jogadores, valor médio por jogador) à volta do clube: em **1.º, os 2 de baixo**; senão **1 acima e 1 abaixo** (em último, só o de cima). Sem o nome do treinador (o bot não o lê).
  - *Formato dos dois hovers (dono, 2026-10-15):* tabelas como as do jogo, com os nomes das colunas por cima e o nosso clube destacado. Campeonato: **# · Clube · J · DG · Pts** e o objetivo por baixo; valor do plantel: **# · Clube · Valor · Jogadores · Média**.
  - *Cores e objetivo (dono, 2026-10-15):* a linha do nosso clube numa faixa da **cor do clube** (meio transparente). Ao lado do objetivo, o **certo verde** se o lugar atual o cumpre (nesse lugar ou acima) e o **"!" amarelo** se está abaixo; sem marca na pré-época (`weekNr` < 1), porque a tabela ainda não conta. O hover do adversário passa a linhas: nome, valor do plantel, jogadores, média.
  - *Círculos cheios (dono, 2026-10-15):* um círculo cheio (treino pronto, médico/advogado/treinador universal pronto, parte do estádio no máximo) fica na **cor do clube**, um pouco mais forte do que a dos temporizadores a correr (que é a cor do clube meio apagada). Antes ficava sempre verde, fosse qual fosse o clube. O amarelo de "à espera" mantém-se, porque pede atenção. **[S]** "Um pouco mais forte" = 70 % da cor do clube (o temporizador tem 50 %).
- **Criar a liga:** o dono ainda nunca criou uma; vai ser **pública**. O jogo deixa escolher o número de clubes, pública ou privada e convidar amigos. O custo varia com o número de clubes/jornadas e talvez com a popularidade da liga.

## 20. Inventário: usar o que vai expirar

*Fonte: o dono, 2026-10-12 ("há itens que eu perco porque me esqueço"; perder = expirar sem usar). Pedidos em `DISCOVERY.md` §3 (lidos no código da web; o 1.º uso do treinador universal feito e visto a 2026-10-12). Substitui, para estes itens, o "nunca se usam itens" do §17 (D-039).*

- **Que itens:** só os que **expiram** (o jogo dá-lhes prazo, 7 dias depois de entrarem): **treinadores universais** (24 h, 48 h) e **sacos** (p. ex. o do início de sessão). As **trocas de posição** e a **progressão** não expiram: continuam **manuais**, nunca as usa o bot.
- **Quando:** **4 h antes de expirar** (o dono: "3 ou 4 horas"), o bot usa o item sozinho. **24 h antes**, a janela avisa junto ao ícone do inventário.
- **Treinador universal: que equipa.** É por equipa (dura 24/48 h a contar da ativação). Vai para a equipa com **mais a ganhar**: a de maior previsão do jogo para o treinador universal (`forecastUniversal`) entre os jogadores que ele pode treinar (regra abaixo); empate → a de **pior plantel** (o dono: "ou a que tiver em pior lugar/pior plantel"; em geral coincidem, porque os de rating mais baixo ganham mais por treino). **[S]** Uma equipa com um treinador universal já ativo não recebe outro; se nenhuma estiver livre, o bot avisa e o item expira. **[S]** Só nas ligas que deixam usar itens (`consumablesAllowed`).
- **Treinador universal: quem treina** (dono: "concordo"): a regra do §5 mas **de qualquer posição**: titular, menos sessões nesta jornada, maior previsão para o treinador universal; fora quem já treina, está à venda, lesionado ou tem 30+ (GR de qualquer idade). Sessões de 6 h (`TrainingUniversalSession`); quando uma acaba e é recolhida, entra outro, enquanto o treinador estiver ativo. **[S]** Sem titular possível, o resto do plantel com as mesmas exclusões. No 1.º uso (2026-10-12, escolha do Claude com o OK do dono): um defesa titular de 24 anos da equipa 1 (a outra equipa não tinha titular possível: todos a treinar, à venda ou 30+).
- **Pacotes de jogadores** (dono, 2026-11-02; OSMPro Curiosidades ponto 3): o bot **não os abre**, porque a escolha do clube é do dono. Só escreve no registo, uma vez, quando vê um pacote no inventário, com o prazo; para confirmar os 6 dias do autor e o aviso da janela.
- **Sacos:** abrir 4 h antes de expirar. O que sai fica no inventário (se expirar, entra nesta mesma regra); os **boss coins** que saem vão logo para a carteira, como faz o site.
- **Janela:** o ícone do inventário do jogo na barra de cima, **à direita**, junto ao estado do bot, **sem número**; um ponto amarelo quando algo expira em menos de 24 h; ao passar o rato, **só os itens que expiram**, com o tempo em dias e horas ("1 dia e 13 horas") (dono, 2026-10-12, depois da 0.11.6). O treinador universal ativo aparece como um círculo **ao lado do médico e do advogado** (não na linha dos treinos, para não estragar o quadro).


## 21. Avisos do pré-jogo: banco, onze e especialistas

*Fonte: o dono, 2026-10-13, depois de ver o empate em que um suplente fraco entrou por lesão. O bot **só avisa**: o onze, o banco e a tática são do dono.*

**Jogo decisivo, regra atual (dono, 2026-11-03; D-089):** o lembrete só aparece (1) se se sabe que o adversário está reforçado (estágio no relatório do analista, ou treino secreto, que anda com o estágio), (2) em 1.º contra 2.º na liga, ou (3) na taça com ele mais forte no dia. O texto abaixo, de 2026-11-02, fica como histórico.

**Jogo decisivo** (dono, 2026-11-02): com o próximo jogo contra um **treinador humano**, rival direto (±2 lugares) ou na taça, a janela lembra o estágio e o treino secreto por marcar, com a força dos dois lados. **Não sempre (dono, 2026-11-02):** só quando ele é pelo menos tão forte no dia (força do jogo, com a casa e os bónus conhecidos) ou se sabe que está reforçado (treino secreto, porque o jogo não deixa analisar; estágio, se o relatório do analista o mostrar). Antes da análise a força dele é a estimativa e o estágio não se vê. Só lembra; comprar é do dono.
**Treino secreto só com estágio (dono, 2026-11-03):** "Não gosto da ideia de fazer o treino secreto sem estágio. Pode provocar o estágio dele por medo": o adversário vê que não te pode analisar e marca estágio. Por isso os dois vão juntos, nunca o treino secreto sozinho para tapar uma diferença pequena. Caso que levantou a questão: SV Ried fora, 5.º contra 6.º, jornada 12 de 22, 106 contra 108 no dia (a diferença era só a casa dele); nem estágio nem treino secreto.

Na checklist do cartão, o passo fica **amarelo** quando o jogo o dá como feito mas algo está fora da regra, e o **hover diz o quê**. Um passo que o jogo não dá como feito (por ex. onze com menos de 11, posição sem suplente) continua sem verde, como já estava.

**Banco** (o jogo põe a entrar, numa lesão, o 1.º suplente da posição na ordem do banco):
- **Lugares do banco por posição** (dono, 2026-10-16; visto nos 3 clubes): **12 GR, 13 DEF, 14 MED, 15 ATA, 16 DEF, 17 MED, 18 ATA**. Um jogador num lugar de outra posição é dito como tal: "Tens um defesa a suplente do ataque: Akanni 51". Pode ser de propósito (no FC Van, sem avançados para o banco nem à venda, o dono pôs lá um defesa); o passo fica amarelo, com esta frase.
- **Ordem dentro da posição:** nos lugares dessa posição, um suplente com rating pior à frente de um melhor (ex.: "Akanni 51 entra antes de Ndicka 107"). Quem está num lugar de outra posição não entra nesta comparação. Avisa **sempre**, mesmo que o melhor esteja cansado: na lesão entra quem está à frente.
- **Suplente melhor do que um titular** da mesma posição (ex.: "Marmoush 110 no banco, Diomande 102 a jogar"). **Não avisa se o suplente estiver cansado** (condição a amarelo, §16): está no banco de propósito.
  - **A poupar** (dono, 2026-10-27): quando o próximo jogo **não** é importante e o seguinte **é** (§16), um suplente com 80 a 83 % também não avisa (se jogasse, chegava amarelo ao importante); o passo fica **verde** com a nota "Cubarsí a poupar para o Real Madrid (82 % → 78 %)". Com 84 % ou mais continua a avisar (chega verde: devia jogar).
  - **Só contra titulares da mesma posição específica** (dono, 2026-10-14): um PL só com o PL, um extremo só com os extremos. O jogo diz que "os jogadores rendem mais na sua posição específica" (o ponto "Posiciona os jogadores" da checklist fica por fazer com um jogador fora dela), embora as barras de força do onze não mudem com a troca. A **ordem** do banco continua pela posição geral (é assim que o jogo escolhe numa lesão).
- Rating = o principal da posição (ATA ataque, MED overall, DEF e GR defesa; confirmado, §4). Lesionados e castigados não contam.

**Onze (tática):**
- **Desarme vs árbitro do próximo jogo**, pela tabela do §3 com o que o dono aceita.
- **Idade do onze** (dono, 2026-10-22; OSMPro, Dicas: EfHyzY6C5AI, 7da7tn75LAI): pelo menos **3 titulares com mais de 26 anos e 3 com menos de 26**; um onze demasiado jovem tem bónus negativo e o jogo avisa. Fora disso, **nota** (passo verde com ⓘ; dono, 2026-10-27, antes amarelo): "Onze com só 2 jogadores acima de 26 anos" (o jogo dá bónus negativo a um onze demasiado jovem). **[S]** O lado contrário (onze demasiado velho) avisa igual, com "abaixo de 26"; o autor só fala do jovem. Os 4 onzes do dono cumpriam no dia (5/4, 6/5, 4/5, 5/6).
- **Formação** (§1): com o adversário mais forte (antes da análise pela estimativa, depois pelo onze real dele; dono, 2026-10-25) (qualquer margem, com bónus e casa, §1) pede **5 defesas** e aceita qualquer uma (5-3-2, 5-2-3, 5-4-1; D-049); com o adversário claramente mais forte (> 12 %, D-074) o **5-2-3** ou o **5-4-1** ("devia ser 5-2-3 ou 5-4-1 (adversário claramente mais forte)"; D-070, D-098). Em casa o 4-3-3 B também serve (verde, nota "4-3-3 B aceite: em casa a regra é o 4-3-3 A"; dono, 2026-10-26; antes ficava amarelo); fora é o B que se pede e o A fica amarelo, exceto sendo claramente mais forte (dono, 2026-10-25).

**Posições** (dono, 2026-10-14): o jogo conta quantos titulares estão no lugar da sua posição específica (9/11 = 2 fora). O hover diz **quem**: "Messi (ED) a jogar a PL". **Sempre a posição específica certa, sem margem** (dono, 2026-10-28; OSMPro Táticas ponto 14): a margem de +4–5 pontos do autor para jogar fora de posição não entra; o dono nunca põe ninguém fora da posição, por isso o hover não sugere substituto. O mapa de cada lugar de cada formação vem do código do próprio jogo (`theory/lineup.places`). Nomes: GR, DE, DC, DD, MDC, MC, MO, ME, MD, EE, PL, ED.

**Titular à venda** (dono, 2026-10-28, "parece-me bem e importante"; OSMPro Série ponto 2 e Torneios: o motor de transferências pode vendê-lo minutos antes do jogo e o lugar fica vazio): **a qualquer hora** (dono, 2026-10-29, "a toda a hora"; antes só nas 4 h antes do jogo, e os amigáveis do Mechelen jogaram com 10 nesse dia), um titular na lista de transferências deixa o "Onze" **amarelo** com "X: Titular à venda" (texto do dono). Nada nos amigáveis (dono: "não acho relevante"). O dono decide se o tira da venda; o bot não mexe na lista. Não muda a regra do §7.9 (o dono pode querer vendê-lo antes do jogo): é só para não ser apanhado de surpresa.

**Centrais** (dono, 2026-10-28; OSMPro Táticas ponto 19, o autor em 3 vídeos de 5 defesas): com **3 centrais**, o melhor no meio e o 2.º do lado do lateral mais fraco (menos defesa); com **2 centrais** **[S]** (extensão do Claude, aceite pelo dono), o melhor do lado do lateral mais fraco. Laterais iguais: nada sobre o lado. Só **nota** no "Onze" (verde com ⓘ): "Gabriel 103 devia ser o central do meio", "… devia jogar do lado do DD (lateral mais fraco)". O onze é do dono; o bot não mexe. **[S]** Os lugares da defesa vão da esquerda para a direita (DE primeiro, DD no fim, como na página do onze do jogo). Código: `theory/lineup.centre_notes`.

**Especialistas:** como já estava (D-042), amarelo fora da regra (§4); o hover passa a dizer que papel está errado e quem a regra pede. **Capitão com menos de 30 anos** (dono, 2026-10-28; OSMPro Táticas ponto 16, o autor: "abaixo de 30 não há bónus de capitão"): **nota** (verde com ⓘ), só "Capitão X com menos de 30 anos". A regra do §4 não muda (continua o mais velho do onze). **[S]** O bónus a partir dos 30 é do autor; o jogo não o mostra.

**Tática** (dono, 2026-10-28, D-073): uma bola nova a seguir ao "Onze", que não vem da checklist do jogo. Lê a tática do jogo (`teamtactics`, só leitura) e julga-a pelo §2 **para a formação que está posta**; se o "Onze" estiver amarelo, o hover junta as barras e instruções da formação sugerida ("se mudares para 3-4-3: …"). Verde: plano de jogo, defesa, médios, avançados, marcação, fora de jogo e desarme certos e as 3 barras dentro da banda. Amarela: hover em tabela, uma linha por campo, "Campo · Está · Devia ser" (ex. "Pressão · 45 · 60–80 (~75)"). O **desarme passa do "Onze" para aqui**. Formação sem regra no §2: bola cinzenta, "sem regra para o X". Amigáveis: não (dono). Nunca escreve na tática. Código: `theory/tactics.instructions` (§2), `theory/lineup.tactic_check`, `gui/window.tip_tactic`. Os números de cada opção estão em `DISCOVERY.md` §3 (verificados com o dono, 2026-10-28); o hover usa os nomes do jogo ("Jogo de passe", "Atacar apenas"…).

**Treino secreto e estágio na janela** (dono, 2026-10-14): por baixo dos 8 passos, no fim da lista, com os ícones do próprio jogo (o escudo com cadeado e a tenda). **Marcado** para o próximo jogo: texto **verde** e ícone a cores com um anel verde. **Não marcado**: texto **cinzento** e ícone a cinzento. Sem jogo nesta jornada (o jogo não deixa marcar): igual a não marcado, e o hover diz porquê. Só mostra: comprar continua a ser decisão do dono (§6).

## 22. Experiência do treinador (XP, `skillRating`)

*Fonte: o dono, 2026-10-17 ("estou stuck nos 397-398k, não entendo porque não subo"). Só registo para estudar; o bot não muda nada por causa disto. Factos em `DISCOVERY.md` §3.*

- **O que se regista:** depois de cada jornada, uma linha por jogo do dono (liga ou taça) em `logs/<PC>/xp/`: resultado, adversário humano (com o rating) ou CPU, o rating total da conta, o saldo nessa liga (`leagueSkillRating`) e quanto mudaram desde a leitura anterior, os bónus da jornada e o nível (falta para o seguinte). `osmbot xp` mostra a tabela e a média da variação por resultado e tipo de adversário.
- **[S]** A variação de um jogo é a do saldo **dessa liga** (o total mistura as ligas). Só conta para as médias quando a leitura anterior foi a jornada anterior (`jornadas` 1).
- **[S]** Os amigáveis não contam para o rating (não se registam).
- **[?]** Como o jogo calcula o rating (quanto dá uma vitória, quanto tira uma derrota, se depende do rating do adversário): sem fonte pública; o registo é para o descobrir.
- **Medido (2026-10-28, 31 jogos; OSMPro Série ponto 11):** variação na liga, vitória contra o CPU **+23** (sempre igual), contra um humano **+240 a +840** (média +841 em 5), empate contra humano ~+50 a +75, **derrota contra um humano −706** (3). Uma derrota com um humano apaga **~30 vitórias contra o CPU**: o XP depende sobretudo de não perder com humanos. O OSMPro (relato de um subscritor) dizia vitória ~+4, derrota ~−1 000, empate ~+150. Continua a medir-se na verificação semanal (`xp`, `docs/VERIFICACAO.md`).
- **Bónus de "não favorito" confirmado** (2026-10-28; OSMPro Atualizações ponto 1, 2020–21): vitória contra um humano com **menos** rating do que o dono **+239** (sempre ~igual, 4 jogos), com **mais** rating **+376** (1); derrota contra humanos com mais rating **−693 a −721** no nível 9 (o autor dizia ~−1 500 nos níveis 9–10 em 2021: ou mudou, ou depende do adversário). Os prémios de fim de época vêm na mesma leitura que o jogo (+2 220 da liga e +652 da taça num jogo de +244, dono) e não contam na medição.

## 23. Relatórios dos jogos (o que diz o comentador)

*Fonte: o dono, 2026-10-25 ("é super útil ler o relatório do jogo"; "guardar TODOS os relatórios relativos a todos os jogos que fazemos"; "temos que analisar ocasionalmente para apurar conclusões"). Factos em `DISCOVERY.md` §3; decisão D-068.*

- **O que se guarda:** de cada jogo dos clubes do dono (liga, taça e amigáveis), todos os comentários do apresentador e do comentador, em `logs/<PC>/relatorios/`. O veredito do comentador no fim (o destaque e a dica, como o jogo os mostra) vai também para o registo do dia ("Relatório: …"). Só leitura.
- **Porque tem de ser logo:** o jogo só dá o relatório enquanto o jogo está na jornada à mostra; na jornada seguinte já não responde. O bot lê-os em cada passagem.
- **Análise de tempos a tempos (pedido do dono):** juntar as dicas e ver o que repetem: desarme por árbitro (o comentador pede muitas vezes mais duro), estilo contra adversários mais fracos ("Why the defensive Style?"), especialistas elogiados ou criticados, finalização. Daí podem sair afinações à teoria, só com OK do dono. O bot não muda nada sozinho por causa das dicas.
- **Julgar pelos remates, não só pelo resultado (dono, 2026-10-26; OSMPro Táticas §1):** o OSM tem muita sorte, por isso cada dica e cada tática julgam-se também pela estatística do jogo: **remates** (e posse) de cada lado, cruzando o relatório com `logs/<PC>/jogos/` (`estatisticas`). Medido: quem remata mais ganha 77 %, mais do que o mais forte (67 %; `DISCOVERY.md` §3). Uma derrota a rematar mais conta como azar, não como tática errada; uma vitória a rematar menos, como sorte. **[S]** Só nos jogos de liga e taça: os amigáveis não guardam remates.

## 24. Definições do cliente: o que o bot faz, onde e quanto gasta (D-104, 2026-11-13)

Não são regras do jogo: são escolhas de quem usa o bot (o dono hoje, os clientes amanhã), que podem discordar das regras e das automações das secções anteriores. **Tudo ligado por omissão**; o que não está escrito na `config.json` conta como ligado.

- **Por clube** (`Definições → Clubes e automações…`, bloco `clubes`, chave `<leagueId>_<teamId>`): **Clube ativo** (desligado, o bot não escreve nesse clube; a janela continua a lê-lo) e, para cada automação, ligada ou desligada: `treino` (recolher e pôr a treinar, §5), `amigavel` (§6), `analise` (§6, 2 h antes), `analista_liga` (§6, volta pelos outros clubes), `especialistas` (§4, 4 h antes), `medico` (médico e advogado, §10), `poupanca` (§13), `estadio` (§8), `patrocinadores` (§9), `relistar` (§7) e `boost` (boss coins dos eventos, §5 e §8).
- **Da conta** (bloco `conta`): `videos` (§12), `recompensas` e `previsoes` (§17), `inventario` (§20).
- **Teto de boss coins por dia** (`conta.teto_boss_coins_dia`, 0 ou em falta = sem teto): **um só para a conta** (a carteira é uma), conta o que o bot gastou hoje em **amigáveis, treinos acabados e estádio** (§17) e, antes de cada gasto, não faz o que o passaria; avisa uma vez por dia. **[S]** Só vê o que este PC gastou. O estágio e o treino secreto à última hora (D-103) não contam: cada um é aceite pelo dono.
- **Quando se aplica:** no início do ciclo seguinte do bot (o dono, 2026-11-13). **Não** desliga o que o jogo faz sozinho, nem a leitura da janela.
- **O que nunca se desliga por regra:** nada; o dono aceitou que o cliente possa desligar até o treino (ficará um bot sem sentido, mas a escolha é dele).
- **Por decidir:** os 3 modos (desligado / só avisa / faz sozinho) e deixar o cliente mudar as regras de jogo (formações, desarme…); o limite de clubes ativos virá da licença (D-056).
