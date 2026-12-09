# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-PT/1.1.0/); versões segundo [SemVer](https://semver.org/lang/pt-BR/) (`0.x` até à primeira versão vendida, que será a `1.0.0`).

Este ficheiro é o **histórico de versões, para quem lê o repo**. O diário interno de cada sessão de trabalho está em [`docs/WORKLOG.md`](docs/WORKLOG.md).

## [0.23.0] — 2026-12-09

O nível e a experiência (XP) do treinador na janela, com todo o histórico.

### Adicionado
- **Nível e XP na barra de cima**, ao lado do inventário: o escudo do nível tirado do próprio jogo, a XP da conta e uma barra com o progresso dentro do nível. Ao passar o rato: quanto falta para o nível seguinte e cada jogo dos últimos 7 dias com o que mexeu na XP (verde/vermelho) e a soma. Um clique abre a janela da XP.
- **Ver → Experiência (XP):** o gráfico da XP jogo a jogo, com os níveis a tracejado; todos os jogos registados com os bónus; quanto vale cada resultado contra humanos e contra a CPU (sem os bónus de fim de época); e todas as épocas do Armário de troféus, com os pontos de cada uma (já com as derrotas e o bónus de fim de época), o total da conta depois dela e a XP lida nesse dia. O total fecha na XP de hoje, com uma linha para as ligas a decorrer e outra para os pontos perdidos fora do histórico.
- O bot guarda as épocas em `logs/<PC>/xp/epocas.json` depois de cada jornada com jogos.

## [0.22.6] — 2026-12-01

A faixa SALE aparece sempre, em todos os clubes.

### Alterado
- **Faixa SALE:** já não desaparece quando a regra não escolhe ninguém (pedido do dono: só aparecia num dos 4 clubes). Diz "Nenhum SALE pela regra · N no mercado que cabem no dinheiro"; ao passar o rato mostra os 5 mais baratos face ao valor (× valor) e ao clicar todo o mercado que cabe no dinheiro, por posição. Sem dinheiro para ninguém: "Nenhum cabe no dinheiro"; se o mercado não se leu: "Mercado não lido".

## [0.22.5] — 2026-12-01

Sai o aviso do dinheiro parado.

### Removido
- **Aviso de dinheiro parado:** nas últimas 8 jornadas a janela já não diz "N M parados a X jornadas do fim: … reforça …" (pedido do dono). Continua a não sugerir revendas nessas jornadas.

## [0.22.4] — 2026-12-01

O aviso das 5 defesas fora diz o que falta, em vez de pedir o 4-3-3 A.

### Corrigido
- **Passo "Onze" (D-125):** fora, com forças parecidas, uma formação de 5 defesas que o plantel não consegue jogar (p. ex. o 5-2-3 B, que leva 2 MDC, sem nenhum MDC no plantel) dizia "devia ser 4-3-3 A". Agora diz o que falta e quais servem ("Formação 5-2-3 B sem MDC no plantel: serve 5-3-2 A ou …"), e a Tática mostra as instruções da primeira delas.

## [0.22.3] — 2026-12-01

Fora de casa, com forças parecidas, o pré-jogo aceita as 5 defesas.

### Alterado
- **Passo "Onze" (D-125):** num jogo fora em que nenhum lado é claramente mais forte (até 12 %), qualquer formação de 5 defesas que o plantel consiga jogar (5-3-2, 5-2-3, 5-4-1) fica verde, com a nota "aceite: fora e forças parecidas". Vale antes e depois da análise, contra humanos e contra o computador, e chegam 5 defesas em forma (3 DC, 1 DE, 1 DD). Antes só o 5-2-3 servia, contra humanos ainda sem análise e até +5 % (D-115), e as 5 defesas pediam 7 defesas no plantel.

## [0.22.2] — 2026-11-30

Ao clicar na faixa azul das compras vês o mercado todo que cabe no dinheiro, por posição, e não só as sugestões.

### Alterado
- **Mercado no cartão:** o clique na faixa azul abre **todos os jogadores à venda que cabem no dinheiro** (conta + poupança; do jogo e de treinadores, nunca os teus), os mais baratos face ao valor primeiro, com os filtros Todos · GR · DEF · MED · ATA. As sugestões da regra continuam marcadas na linha (reforço, suplente, pechincha, treinador). Antes só mostrava as sugestões, que num clube com pouco dinheiro podiam ser 5, quase todas guarda-redes.
- **Número de sugestões:** o "+N" no canto da faixa passa a ser o número real (antes parava em +39).

## [0.22.1] — 2026-11-30

A faixa azul das compras mostra mais jogadores e deixa filtrar por posição.

### Alterado
- **Compras no cartão:** ao passar o rato na faixa azul aparecem as **5** melhores (antes 3). **Ao clicar** abre-se a lista toda (até 40), com botões Todos · GR · DEF · MED · ATA e quantos há em cada um. Só aparecem as posições com algum à venda. Fecha ao clicar fora.

## [0.22.0] — 2026-11-29

Estágio e treino secreto à última hora quando acendes a luz no pré-jogo, a bandeira do país de cada liga no cartão, e 1 amigável por omissão.

### Adicionado
- **Estágio + treino secreto a 10 min do jogo (D-103):** no pré-jogo de cada clube há uma luz. Ao clicar, o bot diz quanto custa; se aceitares, a luz fica verde e o bot marca o treino secreto e depois o estágio a 10 min do jogo (tenta de minuto a minuto até 1 min antes), confirma pela carteira e apaga a luz. Com a luz acesa, a força do "Onze" já conta o nosso estágio. Fica registado em `logs/<PC>/estagios` e, na carteira, como "estágio" (fora do teto diário).
- **Bandeira do país** no cartão de cada clube, antes do lugar no campeonato, com o nome do país ao passar o rato (as bandeiras vêm do servidor do jogo e ficam guardadas). A Taça dos Vencedores não tem bandeira.

### Alterado
- **Amigáveis por omissão (D-124):** um clube sem número escolhido (p. ex. um clube novo) faz **1 amigável por jornada** (2 nos eventos de amigáveis), em vez de 4 (8). O número que escolheste em cada clube continua a mandar.
- **Força do adversário (D-123):** o estágio que um humano usou no último jogo contra nós já não entra na força dele; só o que se vê.
- **Linha do tempo:** um evento a decorrer fica na hora em que acaba (com o tempo que falta), em vez de ficar sempre em "já".

## [0.21.0] — 2026-11-25

Escolhes quantos amigáveis o bot faz em cada clube, as mudanças nas Definições contam logo e o cartão de compras mostra sempre as mais baratas, com ou sem "SALE".

### Adicionado
- **Amigáveis por clube (D-120):** em Definições → Clubes e automações…, uma caixa com os amigáveis por jornada de cada clube, de 0 ("não") a 8, por omissão 4. Nos eventos de amigáveis (Intense Friendlies, Trainingcamp Terror) faz o dobro. Ficam espalhados de 16 h a 4 h antes do jogo (no evento, de 16 h a 2 h). O sim/não antigo lê-se como 4 ou 0.

### Alterado
- **Compras no cartão (D-122):** a melhor compra e as 3 ao passar o rato são sempre as mais baratas face ao valor, com ou sem "SALE" e sem teto (1,6×, 1,9×…). Entram também jogadores à venda por outros treinadores, marcados "treinador", mas nunca os do teu clube. Os limites são os mesmos: cabe no dinheiro (conta + poupança) e serve para revenda, reforço ou suplente. A fita azul "SALE" só aparece quando a melhor é do jogo e está a 1,5× ou menos.
- **As Definições contam logo:** ao fechar Definições → Clubes e automações… com alguma mudança, a janela redesenha e, com o bot a trabalhar, faz uma passagem já, em vez de esperar pela seguinte.
- **Boss coins ao ligar (D-121):** o saldo quando o bot liga é o ponto de partida. O que mudou com o bot desligado já não aparece como gasto do dia (fica só uma linha no registo).

## [0.20.1] — 2026-11-24

Correções à regra: os amigáveis que um rival joga contra ti já não tiram lugar aos teus, o capitão deixa de ficar com os 3 papéis e o 5-2-3 fora de casa vale também quando o plantel não tem médio defensivo.

### Alterado
- **Amigáveis (D-119):** para os 4 da jornada (8 no Intense Friendlies) só contam os que o clube pede, como na checklist do próprio jogo. Antes, um rival que jogava um amigável contra ti contava, e o bot fazia menos um. O "Amigáveis (n)" do cartão e a linha do tempo contam da mesma forma.
- **Especialistas (D-118):** quando o capitão é também o dos penáltis e o dos livres, os livres passam para o titular com o 2.º maior ataque (o comentador queixa-se de um jogador com 3 papéis). Os cantos seguem a regra de sempre com o novo marcador.
- **5-2-3 fora de casa (D-117):** a exceção da D-115 (humano sem análise, forças parecidas) vale também quando o plantel não tem médio defensivo para o 4-3-3 B. Antes, nesse caso, o aviso voltava a pedir o 4-3-3 A.

### Adicionado
- **Verificação semanal `vendaliga`:** tempo de venda acima de 150 M em todas as ligas, a partir dos registos do motor de transferências (só para quem desenvolve; `tools/verificar_teoria.py`).

## [0.20.0] — 2026-11-20

O bot passa a falar contigo no Telegram: avisa o que importa e fecha-se à distância com `/parar`. A formação fora de casa contra um humano ainda por analisar aceita também o 5-2-3, e os vídeos ficam menos expostos às falhas do Google.

### Adicionado
- **Notificações no Telegram (D-110):** Definições → Telegram… guia-te (criar o teu bot, colar o token, carregar em Start, mensagem de teste) e escolhes o que receber: jogo passado (sem resultado), pré-jogo a 1 h se houver algo laranja ou por marcar, vendas, o adversário com estágio ou treino secreto e os erros que param o bot. O token fica só neste PC.
- **`/parar <PC>` e `/estado` (D-116):** do telemóvel, `/parar PCTrabalho` fecha o bot como o "Sair" do ícone junto ao relógio (acaba o passo em curso) e `/estado` diz o que cada PC está a fazer. Um só bot para vários PCs: cada PC só obedece ao seu nome, que escolhes em Definições → Telegram… → "Nome deste PC". Só lê mensagens do teu chat; comandos com mais de 2 min são ignorados.
- **Registos dos vídeos e da checklist (D-113):** o que o bot tentou, o que o Google deu e o que ficou por fazer, para estudar as falhas.
- **Carteira (D-114):** as transferências ficam separadas e as boss coins na janela mostram o saldo líquido; a análise de outro clube grava o motivo da recusa do jogo.

### Alterado
- **5-2-3 fora de casa (D-115):** contra um humano ainda sem análise, com forças parecidas (a tua não mais de 5 % acima), o 5-2-3 serve também, porque os bónus de login dele só se veem depois da análise.
- **Humano que nunca nos jogou (D-108, D-109):** conta o provável onze dele; contra o 5-2-3 aceita o 5-3-2 ou o 4-3-3, e o 5-3-2 só pede 5 defesas em forma, não 7 no plantel.
- **Vídeos (D-111, D-112, D-113):** o browser guarda os cookies dos anúncios entre vídeos; sem vídeos a passar, os amigáveis e o boost ficam desligados nos botões e fechar já não espera pelos vídeos.

## [0.19.1] — 2026-11-16

O "a poupar" avisa também antes de uma eliminatória por sortear, o analista incomoda menos os outros treinadores, e entram nas notas as mudanças de formação e tática das últimas duas semanas, que a 0.19.0 já trazia.

### Adicionado
- **"A poupar" antes dos oitavos da Taça dos Vencedores:** no último jogo do grupo o jogo seguinte (a 1.ª mão do playoff) ainda não tem adversário e o bot não via o jogo a seguir, por isso não avisava. Passa a contar como **jogo seguinte importante, adversário por sortear**, e a janela avisa, por exemplo, "van Dijk 81%: se jogar contra o Konyaspor, chega a ~77% contra o adversário dos oitavos-de-final (por sortear)". Só avisa se o clube ainda pode ficar nos 2 primeiros do grupo (suposição: passam os 2 primeiros) e só para a 1.ª mão.

### Alterado
- **Analista pela liga (D-106):** cada outro clube recebe o analista no máximo 1 vez a cada 3 jornadas, a começar 0 a 6 h depois do jogo e a uma hora que muda com a jornada (antes, um treinador foi analisado 14 vezes em 16 dias, sempre de madrugada). O próximo adversário fica igual: analisado 2 h antes se não o fizeres tu.
- **"Próximo evento":** a barra de cima diz "Próximo evento" até às 06:00 do 1.º dia, em vez de "Evento agora" desde as 00:00.
- **Formação contra um humano (D-100):** conta o que ele jogou contra nós, não o relatório do analista; contra o 5-2-3 dele a regra pede o 5-3-2 (nenhum lado claramente mais forte), o estágio dele entra na força e há uma nota no passo Onze.
- **"A poupar" já não decide a formação (D-101):** quem está a 80–83 % para o jogo importante seguinte conta como em forma no passo Onze e no "Se mudares para…".
- **5-4-1 B contra o 4-3-3 dele (D-102):** depois da análise, ou pelo que jogou contra nós, os médios ajudam a defesa.
- **Clube relido ao passar o rato (D-099):** no pré-jogo e na linha das vagas, no máximo de 10 em 10 s por clube; já não volta atrás com a leitura antiga do bot.

## [0.19.0] — 2026-11-13

O cliente passa a configurar o bot: o que ele faz, em que clubes e quanto gasta. Mais 4 medições na verificação semanal.

### Adicionado
- **Definições → Clubes e automações…:** uma grelha com um interruptor por clube e por automação (recolher e treinar, amigáveis, análise do adversário, analista pelos outros clubes da liga, especialistas, médico e advogado, poupança, estádio, patrocinadores, relistar, boss coins dos eventos). **Tudo vem ligado**, por isso nada muda para quem não mexe. Cada clique fica guardado na hora e o bot lê-o no início do ciclo seguinte. Com "Clube ativo" desligado o bot não escreve nesse clube (a janela continua a mostrá-lo) e as outras caixas dele ficam cinzentas, com as escolhas guardadas.
- **Conta (todos os clubes):** interruptores para os vídeos (loja, treino e dinheiro), as recompensas (início de sessão, missões, vídeos acumulados), as previsões e o prémio de fim de época, e os itens que vão expirar.
- **Teto de boss coins por dia:** botões rápidos (sem teto, 50, 100, 200, 500) e uma barra deslizante. Conta o que o bot gastou hoje em amigáveis, treinos acabados e estádio e, antes de cada gasto, não faz o que passaria o teto (avisa uma vez por dia no registo). É um só para a conta, porque a carteira é uma só; só conta o que este PC gastou.
- **Cartão a cinzento:** o cartão de um clube desativado fica a preto e branco, com "· desativado" a seguir ao nome, e volta ao normal logo que se religa.
- **Verificação semanal, 4 medições novas** (`tools/verificar_teoria.py`): `vermelhos` (desarme × vermelhos, com os teus clubes e os outros da liga), `intense` (8 amigáveis do Intense Friendlies contra 4), `descida` (cada amigável do dia rende menos do que o anterior) e `venda150` (vendas acima de 150 M, que se faziam à mão; lê as linhas "Venda:" dos registos).

### Alterado
- **Barra de menus:** passa de 5 menus para 3: **Bot**, **Ver** (com o que estava em Ajuda: Pasta dos logs e Capturas das falhas) e **Definições** (Clubes e automações, Idioma / Language, Fixar a coluna da direita e Sobre o OSMbot).
- **Fixar a coluna da direita:** a janela cresce pela largura da coluna ao fixar e encolhe de volta ao desafixar, para os clubes ficarem do mesmo tamanho (maximizada, os cartões cedem, como antes).

### Corrigido
- **Verificação `vermelhos`:** a 1.ª versão dava "não bate" por comparar clubes de forças muito diferentes; só entram jogos com forças a ±15 %.
- Um clube desativado, ou sem o treino ligado, deixava a espera do ciclo sempre a zero (o bot acordava sem parar); agora só conta os clubes em que o bot treina.

## [0.18.2] — 2026-11-09

A Taça dos Vencedores no cartão, o 5-4-1 contra um adversário claramente mais forte e um falso "treino secreto" corrigido.

### Adicionado
- **Taça dos Vencedores no cartão:** o emblema da taça (a imagem do jogo) antes do nome do clube; o lugar no grupo ("4.º Grupo C", com a tabela só do grupo ao passar o rato) em vez do lugar no campeonato; **"Playoff"** em vez de "Taça" ("fase de grupos" até ao playoff, depois a ronda ou "eliminado na fase de grupos"); "· PLAYOFF" na faixa do jogo; no calendário, as jornadas do playoff ainda por sortear em vez de "folga"; no fim, o grupo e o playoff (sem bilhete).

### Alterado
- **Contra um adversário claramente mais forte** (mais de 12 %) servem o **5-2-3 e o 5-4-1** (antes só o 5-2-3); o 5-3-2 e o 4-3-3 continuam a amarelo.

### Corrigido
- **Falso "treino secreto":** quando o jogo não deixa analisar por não haver jogo nesta jornada (p. ex. na pré-época), o cartão dizia que o adversário estava em treino secreto e contava-lhe um estágio (+25 %). Agora só quando o jogo diz que é treino secreto.
- **Eliminatórias a duas mãos:** a ronda só fica decidida depois da 2.ª mão (pelos golos das duas); antes, perder a 1.ª mão aparecia como "eliminado".

## [0.18.1] — 2026-11-06

O bloco "Fim de época" deixa de piscar.

### Corrigido
- **"Fim de época" a piscar:** o cartão é redesenhado a cada segundo (por causa das contagens) e o bloco dos troféus e do bilhete era refeito de cada vez, por isso aparecia e desaparecia. Agora só é refeito quando muda alguma coisa.

## [0.18.0] — 2026-11-06

O fim da época aparece no cartão do clube: os troféus e o bilhete para a Taça dos Vencedores.

### Adicionado
- **Fim de época no cartão:** quando um clube joga a última jornada e já não tem jogos da taça, a coluna do pré-jogo passa a **"Fim de época"**. Mostra os troféus com as imagens do jogo (campeão da liga, com os pontos; vencedor da taça, com o resultado da final; o troféu vazio quando não ganhou, com a posição ou a fase em que saiu) e, se o clube ganhou um, o **bilhete para a Taça dos Vencedores** com a imagem do jogo e o dia e a hora em que expira. Participar faz-se no jogo; o bot não toca no bilhete.
- **Bilhete na época nova:** depois de a época virar, enquanto o bilhete não expira, fica uma linha no cartão a lembrar ("Bilhete para a Taça dos Vencedores: expira a …").
- O bot lê os bilhetes do jogo (`user/tickets`, só leitura) a cada leitura do quadro.

## [0.17.1] — 2026-11-06

A janela Ver → Dados refeita: mais simples, contada em vitórias, com toda a informação à distância de um clique.

### Alterado
- **Ver → Dados, contada em vitórias:** sai o EV ("+0,xx") e o lado A contra lado B. Cada linha diz agora "ganhaste 45 de 55, normal 36, 9 a mais": o normal é quantas vitórias a força das duas equipas dava. Barra verde = vitórias, traço branco = o normal; esbatido com menos de 15 jogos. Por omissão mostra os teus clubes, com uma frase de resumo no topo.
- **Um cartão por campo:** separador **A minha tática** (formação, estilo de jogo, desarme, marcação, fora de jogo, mentalidade, pressão, temporização, instruções por linha, casa ou fora) e **O adversário** (dificuldade, treinador humano ou computador, e a formação, estilo, desarme, marcação e fora de jogo dele). Cada cartão mostra os 5 valores com mais jogos; "mais N" mostra o resto. **Um clique numa linha** abre os números dessa escolha: vitórias, empates e derrotas contra o normal, golos, remates, posse, força das equipas, média do onze e adversários humanos. O separador **Jogos** lista os jogos.
- **Filtros em pastilhas:** clube, período, **dificuldade** (vs muito mais forte, vs mais forte, vs parecido, vs mais fraco, vs muito mais fraco), **adversário** (humano ou computador, um dos teus clubes ou outros, e a tática dele) e "+ Filtro" (liga, liga ou taça, casa ou fora, e a tua tática). A pastilha acende e diz o que está escolhido; "Limpar" volta ao início. Mantém o fundo do estádio.

### Removido
- As tabelas "Padrões" e "Confrontos": os cartões e o filtro do adversário mostram o mesmo.

## [0.17.0] — 2026-11-06

Uma janela nova para estudar os jogos registados, e o 4-3-3 deixa de usar a armadilha do fora de jogo.

### Adicionado
- **Ver → Dados:** janela no aspeto do quadro para estudar os jogos registados. Lado A contra lado B (o adversário), cada um com filtros: quem (todos, os teus clubes, os outros ou um clube), treinador humano ou computador, formação, estilo de jogo, desarme, marcação e fora de jogo; no lado A também mentalidade, pressão, temporização e instruções por linha (só nos teus jogos). Filtros comuns: liga, período, liga ou taça, casa ou fora, diferença de força. Mostra a barra vitória/empate/derrota esperada pela força dos dois plantéis contra a que aconteceu, o **EV** (pontos por jogo acima do esperado), golos, remates, posse, força do jogo e média do onze dos dois lados, e três tabelas: padrões, confrontos e jogos. Mostra sempre quantos jogos há por trás de cada número. Só lê os registos deste PC; nunca fala com o jogo.
- **Treinador de cada clube nos registos:** cada jogo da jornada guarda se cada lado tinha treinador humano, para separar treinador contra treinador, contra o computador, etc.
- **Verificação semanal** com 4 medições novas: `armadilha` (a regra nova), `vs5def` (contra 5 defesas), `casanossa` (os teus clubes em casa e fora) e `extremo` (desarme extremo nos outros clubes, pelos relatórios do analista).

### Alterado
- **4-3-3 sem fora de jogo, sempre:** o passo "Tática" avisa "Fora de jogo: Sim, devia ser Não". Nos registos, sendo claramente mais fortes: sem a armadilha 31 vitórias em 31; com ela 3 empates em 19, os únicos jogos não ganhos. As outras formações não mudam.

## [0.16.4] — 2026-11-05

Menos texto no cartão: saem duas linhas que não pediam nenhuma ação.

### Removido
- **"Estilo de jogo dele" no passo "Tática":** a tática continua a seguir o estilo do adversário, mas o passo só avisa quando o teu estilo tem de mudar.
- **Aviso "à venda há…"** no cartão do clube: não pedia nenhuma ação. Com a regra de vender sempre ao máximo, os jogadores acabam por vender (nas 244 vendas registadas, a mais lenta demorou ~7 dias, sem baixar o preço).

## [0.16.3] — 2026-11-04

A tática contra humanos passa a seguir a do adversário, em vez de variar à sorte.

### Alterado
- **Estilo de jogo do 4-3-3 contra humanos:** pelo estilo dele, lido no relatório do analista: **passe** se ele joga em contra-ataque, **alas** nos outros casos. Sem análise desta jornada, conta o estilo mais frequente nos últimos 5 relatórios guardados dele. O passo "Tática" diz de onde veio ("Estilo de jogo dele: Jogar pelas alas (últimos 5 relatórios)"). Contra o computador não muda (passe ou alas). Medido: os humanos jogam a formação do relatório em 94 % dos jogos.

### Removido
- **Variar a tática contra humanos** (da 0.16.2): sugeria à sorte o outro estilo e as barras ~10 ao lado, e podia dar o pior (alas contra contra-ataque). Nada nos registos mostra os humanos a adaptarem-se à nossa tática.

## [0.16.2] — 2026-11-03

Menos previsível contra humanos, a casa pelo relvado de cada clube e o aviso de jogo decisivo só quando pesa.

### Adicionado
- **Variar a tática contra humanos:** com a tática igual à do último jogo, o passo "Tática" sugere outra dentro da regra: o outro estilo de jogo (ex.: passe ↔ alas) e cada barra uns 10 pontos ao lado. O analista dele deixa de ver sempre o mesmo. Só sugestão.

### Alterado
- **Vantagem de casa:** deixa de ser 5 % para todos. Conta o relvado de quem joga em casa: o teu pelo estádio (+0/2/4/6 %), o do adversário pelo relatório do analista (o desta jornada ou o último guardado). Sem nenhum, 5 %.
- **Aviso de jogo decisivo:** só aparece quando se sabe que o adversário está reforçado (estágio ou treino secreto), em 1.º contra 2.º, ou na taça contra quem é mais forte no dia. Já não aparece só por ser um rival a 2 lugares.

## [0.16.1] — 2026-11-03

Onze provável do adversário sempre com 11 e com cada jogador no seu lugar, e o médico por ordem.

### Alterado
- **Médico:** com mais do que um lesionado, vai primeiro quem tem menos jogos fora (um tratamento tira quase sempre 1 jogo, e pode chegar para voltar a jogar); quem está à venda vai no fim. Todos continuam a ir.
- **Onze provável do adversário:** sem ninguém livre na posição de quem saiu, entra o melhor livre de qualquer posição, com a nota para esse lugar; já não fica com 10 ("falta 1"). Contra o computador é sempre o onze do último jogo.

### Corrigido
- **Campo do onze:** cada jogador aparece no lado e com o nome do lugar da formação, não da sua própria posição (antes saíam defesas como "DD, DC, DE, DC" e ataques com dois EE). O título diz a variante da formação ("4-4-2 A"). Vale para o teu onze, para o provável do adversário e para o real depois da análise.
- **Campo:** o MCD do 4-5-1 já não sai do centro, e dois médios lado a lado já não ficam na diagonal.

## [0.16.0] — 2026-11-03

Os jogadores que sobem de preço à venda voltam à lista ao preço novo, e o onze provável do adversário no círculo da força.

### Adicionado
- **Relistar ao preço novo:** quando um jogador à venda sobe de valor e o preço certo (o máximo, ou 75 % dele acima de 150 M) fica pelo menos 2 % acima do anúncio, o bot tira-o da lista e põe-no de novo a esse preço. É de graça. Se o jogo não o deixar voltar à lista, o registo avisa para o pores à venda à mão.
- **Onze do adversário no campo:** ao passar o rato no círculo da força do adversário aparece o onze dele no campo: antes da análise, o provável (o do último jogo, ou de um anterior se nesse poupou jogadores; quem saiu ou está fora é trocado pelo melhor livre na posição, marcado "troca"); depois da análise, o real.

### Alterado
- **Força do adversário antes da análise:** passa a ser a média do onze provável, igual à do campo. Os melhores dele num 4-3-3 ficam só para quando ainda não há jogos.
- **Aviso "à venda há muito tempo":** só com mais do triplo do tempo normal para o preço e pelo menos 24 h na lista (antes, o dobro, que apanhava 1 em cada 5 vendas normais).

### Corrigido
- **Balões:** o título já não se cola à primeira linha (ex.: "AdvogadoNome").
- **Campo:** dois médios ao centro, um à frente do outro (como num 4-2-4), ficam lado a lado em vez de um por cima do outro.

## [0.15.3] — 2026-11-02

Menos vermelhos com árbitros rigorosos, e a força certa contra quem está em treino secreto.

### Alterado
- **Desarme:** com árbitro rigoroso, o certo passa a ser Normal em vez de Agressivo. Com árbitro muito rigoroso continua Normal, ou Cuidadoso contra o computador com mais de 30 % de força.

### Corrigido
- **Adversário em treino secreto:** a força dele passa a contar o treino secreto e o estágio, para a comparação não dar uma vantagem que não existe. O estágio é uma suposição, e a janela diz isso.

## [0.15.2] — 2026-11-02

Reforços recém-chegados nos cantos, aviso de jogo decisivo só quando pesa, e o meio-campo certo no campo.

### Alterado
- **Cantos:** quando o médio com mais ataque já bate os livres, um médio com menos de 3 jogos também entra na escolha, se tiver pelo menos o ataque do escolhido; ganha o de mais defesa.
- **Aviso de jogo decisivo:** deixa de pedir sempre o estágio e o treino secreto. Só aparece quando o adversário é pelo menos tão forte no dia, ou se sabe que está reforçado.

### Corrigido
- **Onze no campo:** o MCO fica um pouco à frente do meio-campo e o MCD um pouco atrás, com esses nomes; no losango ficam os dois ao centro.

## [0.15.1] — 2026-11-02

Volta o botão de maximizar, e o onze num campo ao passar o rato.

### Adicionado
- **Onze no campo:** ao passar o rato pelo círculo da força do clube, abre um campo com os titulares na formação, cada um com a nota, o nome e a posição. A cor compara-o com a média do onze; a condição só aparece abaixo de 80.

### Corrigido
- **Maximizar (Windows):** o botão de maximizar faltava depois de encolher a janela, porque a janela de arranque tem tamanho fixo. Maximizada, a janela também deixa de tapar a barra de tarefas.

## [0.15.0] — 2026-11-02

Janela maior e mais limpa, cartão de compras corrigido e dois avisos novos.

### Adicionado
- **Janela maximizada:** abre grande, sem ser ecrã inteiro, e lembra-se de como a deixaste.
- **Coluna da direita recolhível:** as boss coins e a timeline ficam numa aba fina na borda e abrem por cima dos clubes ao passar o rato. Para as ter sempre abertas: Ver → Fixar a coluna da direita.
- **Barra da época:** em vez de só "J34/48", um bloco por jornada de liga, verde, amarelo ou vermelho conforme o resultado, com o calendário ao passar o rato.
- **Aviso de dinheiro parado:** nas últimas 8 jornadas, se o saldo chegar para um reforço do onze, a janela diz quem comprar.
- **Aviso de jogo decisivo:** contra um treinador humano, rival direto ou na taça, lembra o estágio e o treino secreto por marcar, com a força dos dois lados.
- **Pacotes de jogadores no registo:** o bot escreve quando vê um pacote no inventário e qual o prazo. Nunca os abre.

### Alterado
- **Sugestões de compra:** primeiro os reforços e as revendas de valor 24–60 M, que rendem mais por vaga de venda; nas últimas 8 jornadas não sugere revendas.

### Corrigido
- **Cartão de compras:** uma posição sem suplente já não ocupa as 3 sugestões, só 1. Um GR só é pedido com menos de 2 disponíveis, porque o jogo obriga a ter 2. Um titular a substituir alguém melhor no banco já não conta como lugar fraco.
- **Onze de descanso:** os treinos, incluindo o treinador universal, vão para o melhor do banco e não para o fraco que o substitui.

### Documentação
- `THEORY.md` §5, §7.6, §7.7, §7.9, §19, §20 e §21; `DECISIONS.md` D-082; medições em `DISCOVERY.md`; sínteses OSMPro Competições, Feitos e Curiosidades fechadas.

## [0.14.15] — 2026-10-31

A missão acabada à mão é reclamada em poucos minutos.

### Corrigido
- **Missões feitas à mão:** a leitura do quadro, de 3 em 3 minutos, acorda o bot quando vê uma missão diária pronta a reclamar. Antes esperava pela passagem seguinte (até ~45 min) e, perto do novo dia, a missão podia perder-se com o prémio do dia. Só com a janela aberta.

### Documentação
- `THEORY.md` §5 e §17; `DECISIONS.md` D-080 e D-081 (boss coins em treinos só nos eventos).

## [0.14.14] — 2026-10-31

4-4-2 B do autor contra equipas em contra-ataque.

### Alterado
- **4-4-2 B contra contra-ataque:** com a análise a mostrar o adversário em contra-ataque, o passo "Tática" pede pressão ~61, estilo ~49, temporização ~72, médios a pressionar à frente e avançados a atacar. Antes da análise, ou contra outro estilo, fica a linha habitual.

### Verificação
- Duas medições semanais novas: a contra-tática pela formação do adversário rende mais (`tabela`) e o que resulta contra o 5-2-3 sendo mais forte (`vs523`).

### Documentação
- `THEORY.md` §2 e §19; `DECISIONS.md` D-079; `DISCOVERY.md` (o valor duplica a cada ~10 pontos de nota; ciclos do estádio).

## [0.14.13] — 2026-10-30

Poupar titulares só para o jogo mais difícil.

### Corrigido
- **Poupar para o jogo errado:** o bot sugeria poupar um titular num jogo difícil só porque o seguinte era contra um rival direto, mesmo muito mais fraco.

### Alterado
- **Rival direto:** só conta como jogo importante com pelo menos **95 %** da tua força; um adversário mais forte conta sempre.
- **Poupar:** só quando o jogo seguinte é importante **e pelo menos 5 % mais difícil** do que o próximo, com a vantagem de casa a contar. Vale para a linha dos cansados, o banco e a formação.

### Documentação
- `THEORY.md` §16; `DECISIONS.md` D-078.

## [0.14.12] — 2026-10-29

O pré-jogo só sugere formações que o teu plantel consegue jogar.

### Corrigido
- **Formação sem MCO:** o "Onze" pedia o 4-3-3 A mesmo sem nenhum MCO no plantel. Agora sem MCO em forma pede o **4-3-3 B**; fora de casa, sem MCD em forma, o **4-3-3 A**.

### Alterado
- **Só formações que dá para jogar:** cada lugar de extremo, lateral, MCO e MCD precisa de um jogador em forma no plantel (cansados e a poupar para um jogo importante não contam). Um lado sem lateral no plantel conta como em falta (já não se assume um DC a cobrir).
- **Sem MCO nem MCD:** pede o **5-2-3 A** e, se não der, o **4-2-4**, com o aviso para arranjares um (mercado, olheiro ou carta "mudar posição"; só sugestão).
- **5 defesas** contra um adversário mais forte só com **7 defesas no plantel** e 3 DC, DE e DD em forma; sem isso ficam as de 4 ou 3 defesas, com uma nota. Entre as 5 defesas, só as que o plantel consegue jogar.

### Adicionado
- **4-2-4:** instruções e barras no passo "Tática" (bola longa, marcação individual, pressão 80–100; tiradas do 4-2-4 B experimental do OSMPro, a confirmar).

### Documentação
- `THEORY.md` §1 e §2; `DECISIONS.md` D-077.

## [0.14.11] — 2026-10-29

O analista deixa de ocupar o lugar da tua análise do adversário; o aviso de titular à venda aparece a toda a hora.

### Alterado
- **Analista:** a volta pelos outros clubes da liga começa quando acaba o jogo e para quando o próximo adversário fica analisado (por ti ou pelo bot); a partir daí não vai a mais nenhum clube até ao jogo, e a análise do adversário é sempre a última. Se não a fizeres, o bot analisa o adversário **2 h antes do jogo** (antes eram 4 h). Para analisar à mão com o analista noutro clube, acaba essa análise com boss coins e manda-o logo ao adversário.
- **Titular à venda:** o aviso no "Onze" aparece a qualquer hora, não só nas 4 h antes do jogo (o motor de transferências pode vendê-lo entre jogos e os amigáveis ficam com 10).

### Adicionado
- **Especialistas de cada jogo** no registo dos jogos, e a verificação semanal `cantos`: mede se os cantos num médio diferente do dos livres dão melhor resultado do que um só jogador nos dois.

### Documentação
- `THEORY.md` §4, §6 e §21; `DECISIONS.md` D-076; `VERIFICACAO.md` (`cantos`).

## [0.14.10] — 2026-10-29

O passo "Análise" do pré-jogo deixa de mostrar um relógio ou "por levantar" que não são do próximo adversário.

### Corrigido
- **Análise no pré-jogo:** o passo só conta o analista mandado ao próximo adversário. Antes, o analista a passar pelos outros clubes da liga aparecia como se fosse a análise do adversário (relógio e depois "por levantar").

### Alterado
- **Adversário em treino secreto:** o jogo não deixa analisar, e o passo passa a cinzento com um traço, "Análise não dá". Ao passar o rato: que o adversário está em treino secreto, que a força dele é estimada (onze e tática não se veem) e quanto teria a mais se tiver feito estágio.

### Documentação
- `DISCOVERY.md` §3: o passo de análise desligado com o adversário em treino secreto.

## [0.14.9] — 2026-10-28

A análise do adversário só conta quando foi mesmo ao adversário; os jogadores In Form ficam marcados nos registos do mercado.

### Corrigido
- **Análise do adversário:** o bot deixa de confiar só no visto do passo "Analisar o adversário" do jogo. Dá a análise por feita só se nesta jornada já foi um analista ao próximo adversário (pelo bot ou à mão); uma análise a outro clube não conta. Quando o jogo não deixa analisar (p. ex. treino secreto do adversário), não tenta.

### Adicionado
- **Jogadores In Form, Lendas e Evolução** marcados (`raridade`) nos registos do mercado (lista do jogo, SALE e motor), para medir com o tempo se um In Form é bom negócio.

### Documentação
- `THEORY.md` §6, §19 e §22; `DISCOVERY.md` §3 (o que é um In Form no jogo); `docs/VERIFICACAO.md` (novas medições `523fora`, `451`, `xp` sem prémios de fim de época, e lembretes com data); OSMPro: Atualizações do jogo fechada, OSMPROworld pontos 1–3.

## [0.14.8] — 2026-10-28

O analista passa pela liga toda, registo dos boss coins, avisos de titular à venda e de moral baixa.

### Adicionado
- **Analista pela liga toda:** quando não tem mais nada, o analista de cada clube passa pelos outros clubes da liga, um de cada vez e uma vez por jornada (primeiro os adversários das jornadas seguintes). Nunca atrapalha a análise do próximo adversário, que continua nas 4 h antes do jogo. Cada relatório fica em `logs/<PC>/analista/`.
- **Registo dos boss coins:** cada mudança do saldo fica em `logs/<PC>/carteira/`, dividida pelo que o bot fez (vídeos da loja, recompensas, amigáveis, treinos acabados, estádio) e pelo que foi **fora do bot**; um resumo por dia no log.
- **"X: Titular à venda"** no "Onze", nas 4 h antes do jogo: o motor de transferências pode vendê-lo minutos antes e deixar o lugar vazio.
- **"⚠ Moral baixa"** na linha dos cansados, para titulares com moral abaixo de 80.
- **Trainingcamp Terror:** se aparecer, 8 amigáveis (como no Intense Friendlies), registados para medir se rendem cada vez mais.
- Em cada amigável fica registado quem era especialista (para medir se evoluem mais).

### Corrigido
- A análise do adversário só conta quando foi mesmo ao adversário, e o registo do jogo guarda só o relatório dele.

### Documentação
- `THEORY.md` §6, §7.6, §16, §17, §21 e §22; `DISCOVERY.md` §3 (analista a qualquer clube, um de cada vez; preços em boss coins); `docs/VERIFICACAO.md` (novas medições: temporização pela força, especialistas nos amigáveis, XP); OSMPro, Série "Não te esqueças da tática!" revista.

## [0.14.7] — 2026-10-28

Especialistas mais finos (cantos, penáltis, capitão), notas sobre os centrais e o estádio acelerado com boss coins nos eventos.

### Adicionado
- **Estádio nos eventos de 4 h** (Top Facilities, Stadium Blitz): o bot acaba as obras com boss coins (~4 por ciclo, em vez de ~18 num dia normal), recolhe e põe a seguinte, um clube de cada vez, até **40 boss coins por evento**. Fora destes eventos nunca acelera.
- **Centrais (nota no "Onze"):** com 3 centrais, o melhor no meio e o 2.º do lado do lateral mais fraco; com 2, o melhor do lado do lateral mais fraco. Só avisa.
- **Capitão com menos de 30 anos (nota no "Especialistas"):** "Capitão X com menos de 30 anos". O capitão continua a ser o mais velho do onze.

### Alterado
- **Cantos diferentes dos livres:** quando o médio com mais ataque também marca os livres, os cantos passam para o médio com a melhor nota média da época (com pelo menos 3 jogos; com médias a 0,2 ou menos, o mais defensivo).
- **Penáltis num médio** quando ele tem 10 ou mais de ataque acima do melhor avançado.

### Documentação
- `THEORY.md` §4, §8 e §21; D-075; `DISCOVERY.md` §3 (nota média dos jogadores); `docs/VERIFICACAO.md` (verificação semanal da teoria nos registos, `tools/verificar_teoria.py`).

## [0.14.6] — 2026-10-28

Calendário da época ao lado da posição na liga, ciclos do estádio no hover, e o relatório do analista guardado no registo dos jogos.

### Adicionado
- **Jornada e calendário da época:** ao lado de "2.º Campeonato" aparece "· J29/38" (jogos de liga feitos / da época, sem contar os dias da taça). Ao passar o rato abre a época inteira, uma casa por jornada (sem datas, que o jogo não dá): "J15 · CASA" ou "Taça oitavos · FORA", o emblema e o nome do adversário, e o resultado a verde, amarelo ou vermelho; a taça a laranja, as folgas a cinzento e o próximo jogo com contorno branco.
- **Ciclos do estádio:** ao passar o rato por uma parte do estádio, um círculo à volta com um tracinho por cada ciclo de 18 h do nível: os feitos, o que está a construir e os que faltam para subir.

### Corrigido
- **Relatório do analista no registo dos jogos:** era pedido na versão errada da API (v1, que dá sempre 404); passa a v1.1, e cada jogo oficial guarda o estilo de jogo, o desarme e a formação do adversário.

### Documentação
- `DISCOVERY.md` §3 (relatório do analista em v1.1; emblemas dos clubes em `leagues/{L}/teams`; `matches/filter` sem datas).

## [0.14.5] — 2026-10-28

Bola "Tática" no pré-jogo: as instruções e as barras de cada formação, como o autor do OSM PRO; e "claramente mais forte" medido nos registos.

### Adicionado
- **Bola "Tática"** a seguir ao "Onze": compara o estilo de jogo, as instruções dos avançados, médios e defesas, a marcação, o fora-de-jogo, o desarme e as 3 barras com a regra da formação que está posta (4-3-3, 5-3-2, 5-2-3, 5-4-1, 4-4-2 B, 3-4-3, 3-5-2). Verde se está tudo certo; amarela com uma tabela ao passar o rato ("Campo · Está › Devia ser", com os nomes do jogo); cinzenta numa formação sem regra. Se o "Onze" pedir outra formação, o hover diz também o que essa levaria ("Se mudares para 5-2-3: …"). Só avisa: nunca mexe na tática.

### Alterado
- **Instruções e barras como o autor:** no 4-3-3, avançados a atacar apenas (apoiar o meio-campo também serve com avançados que defendem bem), médios a ajudar a defesa (manter posições contra um adversário com um só avançado, depois da análise) e fora-de-jogo quando és claramente mais forte; nas 5 defesas, estilo 20–40, ou 0–20 contra um adversário claramente mais forte.
- **O desarme** passa do passo "Onze" para a bola "Tática".
- **"Claramente mais forte" passa de 5 % para 12 %** (medido em 572 jogos: até 12 % o mais forte ainda perde 1 em 4). Conta para o 4-3-3 A fora, para o fora-de-jogo e para o "só o 5-2-3".

### Corrigido
- **Vídeos da loja e de dinheiro parados no Windows:** 30 dias depois da instalação do Firefox, o Playwright volta a verificar as dependências do Windows com uma ferramenta (`winldd`) que o pacote não trazia, e todos os arranques do Firefox falhavam ("Executable doesn't exist at …winldd-1007\PrintDeps.exe"). O pacote passa a trazê-la.

### Documentação
- `THEORY.md` §1, §2 e §21; D-073 e D-074; `DISCOVERY.md` §3 (códigos da tática, medição dos 12 %).

## [0.14.4] — 2026-10-27

Banco sem falsos avisos ao poupar para um jogo importante, e hovers do pré-jogo mais limpos.

### Alterado
- **Banco a poupar:** quando o próximo jogo não é importante e o seguinte é, um suplente melhor do que o titular mas com 80–83 % (chegaria amarelo ao jogo importante) já não deixa o passo "Banco" amarelo; fica verde com a nota "Cubarsí a poupar para o Real Madrid (82 % → 78 %)". Com 84 % ou mais continua a avisar.
- **Idade do onze:** um onze com menos de 3 jogadores acima (ou abaixo) de 26 anos passa de aviso a nota (verde, com ⓘ), sem o texto entre parênteses.
- **Especialistas:** o hover passa a tabela, como o do banco (papel, quem está › quem a regra pede).
- **Hovers amarelos do pré-jogo** sem o título "Fora da regra".

### Documentação
- `THEORY.md` §21.

## [0.14.3] — 2026-10-27

Formações sem laterais ou extremos em forma, e o aviso do banco mais legível.

### Adicionado
- **Sem laterais em forma:** quando a regra pede um 4-3-3 e um lado não tem nenhum DE ou DD em forma no plantel, o 3-4-3 e o 3-5-2 ficam verdes, com uma nota ao passar o rato. Com o 4-3-3, o passo "Onze" fica amarelo e sugere-os ("Formação 4-3-3 A sem DD em forma (…): serve 3-4-3 ou 3-5-2").
- **Sem extremos em forma:** além do 4-4-2 B, servem também o 5-3-2 e o 3-5-2, com a mesma sugestão no 4-3-3. Sem laterais nem extremos, só o 3-5-2.
- **A poupar:** quando o próximo jogo não é importante e o seguinte é, um jogador com menos de 84 % conta como cansado (chegaria amarelo ao jogo importante).

### Alterado
- **Aviso do banco:** o hover "Fora da regra" passa de frases soltas a uma tabela (no banco › a jogar; entra primeiro › melhor, atrás), com as forças alinhadas, o melhor a verde e o pior a amarelo.

### Documentação
- `THEORY.md` §1 e `DECISIONS.md` D-072.

## [0.14.2] — 2026-10-26

Venda a 100 % do máximo até 150 M, e os amigáveis do Intense Friendlies feitos dentro do evento.

### Alterado
- **Preço de venda:** o bot pede o máximo que o jogo deixa até 150 M (antes, só até 100 M); acima disso continua a pedir 75 % do máximo. Nos registos, entre 100 e 150 M vender a 100 % demorou o mesmo que a 75 %.

### Corrigido
- **Fim dos eventos:** o calendário do bot dava os eventos a acabar às 24:00, mas o jogo acaba-os às 23:00 de Portugal (00:00 na Holanda). No último dia do Intense Friendlies o bot fazia os amigáveis em falta às 23:00, já fora do evento e sem o bónus; agora faz até às 22:00. Nos eventos de treinos, o fecho com boss coins continua às 22:30 do último dia.

### Documentação
- `THEORY.md` §6 e §7.5, `DISCOVERY.md` §3 e §6c, `DECISIONS.md` D-071.

## [0.14.1] — 2026-10-26

Duas afinações da regra da formação.

### Alterado
- **4-3-3 B em casa:** deixa de ficar amarelo. Em casa a regra continua a ser o 4-3-3 A, mas o B também serve: o passo "Onze" fica verde, com uma nota ao passar o rato.
- **Adversário claramente mais forte (mais de 5 %):** só o 5-2-3 fica verde, em casa ou fora; qualquer 4-3-3 ou outra formação de 5 defesas fica amarela ("devia ser 5-2-3"). Mais forte por 5 % ou menos: qualquer formação de 5 defesas, como antes.

### Documentação
- `THEORY.md` §1 e `DECISIONS.md` D-070.

## [0.14.0] — 2026-10-26

Relatórios de todos os jogos, previsões automáticas, prémio de fim de época, aviso das missões por fazer à mão, e regras novas de formação e de estádio.

### Adicionado
- **Relatórios dos jogos:** o bot guarda o que o comentador do jogo diz de cada jogo dos teus clubes (liga, taça e amigáveis), em `logs/<PC>/relatorios/`, e põe o veredito dele no registo do dia ("Relatório: …"). O jogo só os dá durante a jornada, por isso o bot lê-os em cada passagem.
- **Previsões de jogos reais:** sempre que há um jogo real aberto para prever, o bot prevê 1-1 (o prémio só vem com o resultado exato, e é o mais comum). Depois do resultado fecha a previsão, para a seguinte abrir; se acertar, o prémio entra.
- **Prémio de fim de época:** reclamado sozinho quando uma época acaba, se ainda não o reclamaste.
- **Missões por fazer à mão:** no topo da janela, "Por fazer: …" das missões do dia que só tu fazes (comprar, vender, olheiro, pôr na lista), e nas últimas 3 horas do dia de qualquer missão por fazer. Sem as 3 missões não há prémio do dia.

### Alterado
- **Força do adversário antes da análise:** passa a ser estimada pelos melhores dele num 4-3-3 e aparece logo no círculo (ao passar o rato diz que é estimativa); depois da análise é atualizada com o onze real. A regra da formação usa-a: contra um adversário mais forte pede 5 defesas sem ser preciso analisar.
- **Formação fora de casa:** a regra passa a ser o 4-3-3 B (rendeu mais fora, nos registos de 516 jogos); o 4-3-3 A também serve quando és claramente mais forte (mais de 5 %), com uma nota ao passar o rato. Em casa continua o 4-3-3 A.
- **Ordem do estádio:** campo de treinos até ao nível 1, campo até ao nível 1, depois campo de treinos até ao máximo, campo até ao máximo e por fim a capacidade.

### Documentação
- `THEORY.md`: §1 (força antes da análise, 4-3-3 B fora), §8 e §15 (ordem e custo do estádio), §17 (previsões, fim de época, missões à mão), §19 (como o dono escolhe liga e clube), §23 (relatórios dos jogos).
- `DISCOVERY.md` §3: XP por resultado, casa em vitórias, formação fora pela força, relatório do jogo, vídeos da Loja e do Clube (o mesmo limite), funções do site ainda por usar, prémios do domínio mundial.

## [0.13.14] — 2026-10-24

O estádio passa a recolher as obras acabadas, e os dias sem jogo contam como dias de amigáveis (teste).

### Corrigido
- **Estádio:** uma melhoria acabada só conta depois de ser recolhida, e o bot nunca recolhia: punha a seguinte por cima e a anterior perdia-se. Agora recolhe as acabadas e só depois põe a seguinte; se não conseguir recolher, não põe nada. A linha "melhoria iniciada" no registo diz quanto custou.

### Alterado
- **Dias sem jogo (teste):** num dia em que o clube não joga, os amigáveis e o depósito na poupança fazem-se nesse dia, até à hora do jogo seguinte, como na pré-época. O bot regista uma vez por dia o dinheiro do clube (`logs/<PC>/poupanca/`), para ver se o juro é pago sem jogo.

## [0.13.13] — 2026-10-24

A formação certa contra um adversário com um lugar vazio no onze, e a linha dos cansados uma frase por linha.

### Corrigido
- **Formação contra um adversário com o onze incompleto:** depois da análise, um adversário com menos de 11 titulares (um jogador vendido, lesionado ou um lugar por preencher) era tratado como "ainda não analisado" e o passo da tática pedia o 4-3-3 A, mesmo contra um clube muito mais forte. Agora conta a força dos melhores dele num 4-3-3 (pode preencher o lugar antes do jogo) e pede as 5 defesas quando ele é mais forte. Vale para todos os clubes e ligas.
- **Linha dos cansados:** "⚠ Cansados: …" e os avisos de "poupar antes de um jogo importante" saíam seguidos no mesmo parágrafo, partidos onde calhava. Agora cada aviso fica na sua linha.

### Documentação
- `THEORY.md` §1: a regra do onze incompleto, e uma dúvida em aberto sobre quanto vale o estágio: ajuda (8 vitórias, 3 empates e 1 derrota nos 12 jogos com estágio só de um lado), mas a força do jogo não o inclui e não se prova que valha 25 %. A regra dos 25 % fica até haver mais jogos.
- `DISCOVERY.md` §3: a medição do estágio.

## [0.13.12] — 2026-10-22

Os avisos do cartão voltam a aparecer um por linha, mais curtos.

### Alterado
- **Jogador parado na lista:** o aviso fica só "⚠ Guéhi à venda há 2 dias e 10h37"; o tempo normal a este preço passa para o hover dessa linha (um hover por jogador).

### Corrigido
- **Avisos colados:** as vagas livres na lista de transferências e cada jogador parado na lista saíam todos seguidos no mesmo parágrafo. Agora cada aviso fica na sua linha.
- **Inglês:** os tempos acima de um dia nesse aviso apareciam em português ("2 dias e 3h00").

## [0.13.11] — 2026-10-22

Primeiras regras tiradas dos vídeos do OSMPro (Dicas, secções 1 a 3), medidas nos registos antes de entrarem: compras e lucro no registo, e três avisos novos na janela.

### Adicionado
- **Compras no registo:** quando entra no plantel um jogador comprado, o registo do dia diz "Compra: Nome (clube) comprado por 8,86 M (1,37 × o valor), de Clube". Os do pacote ou da formação não têm compra e não aparecem.
- **Lucro na venda:** a linha "Venda:" acaba com "; lucro +8 M em 1 dia e 1h00" (desde a compra) quando a compra está no histórico da liga (também no histórico guardado por todos os PCs).
- **Jogador parado na lista:** no cartão, por baixo das vagas livres, um jogador por linha: "⚠ Guéhi à venda há 2 dias e 10h37 (normal ~20h47 a este preço)", quando está à venda há mais do dobro do normal para o preço dele. O normal sai das vendas registadas (todos os PCs) e afina sozinho; um escalão com menos de 3 vendas não avisa.
- **Idade do onze:** o passo "Onze" fica amarelo quando o onze tem menos de 3 jogadores acima de 26 anos (ou abaixo), porque o jogo dá bónus negativo a um onze demasiado jovem.
- **Poupar antes de um jogo importante:** na linha dos cansados, "Kane 83%: se jogar contra o Elche, chega a ~79% contra o Real Madrid", quando o próximo jogo não é importante e o seguinte é (adversário mais forte ou confronto direto). Queda de 4 por jogo, medida em 208 casos.

### Documentação
- `THEORY.md`: tempos de venda (126 vendas) e lucro por compra (117 compras, nenhuma revenda com prejuízo; o ótimo é comprar entre 5 e 50 M).
- `DISCOVERY.md`: o treino já não tira o jogador do onze; passar dinheiro da poupança para as finanças é imediato.

## [0.13.10] — 2026-10-20

O cartão de compras só sugere jogadores com "SALE" e mostra a posição específica de cada um.

### Alterado
- **Só "SALE":** o cartão de compras (faixa azul e as 3 melhores ao passar o rato) só sugere jogadores do jogo a 1,5 × o valor ou menos; os de revenda sem "SALE" deixam de aparecer.
- **Posição específica:** cada jogador sugerido mostra a posição específica (EE, MC, DC…) em vez de ATA/MED/DEF, também no hover dos cansados sem suplente ("DC 88 · …"), para não ser preciso abrir a lista de transferências no jogo. O suplente continua a ser escolhido pela posição geral; o reforço já comparava pela específica.

## [0.13.9] — 2026-10-19

No fim de um evento de treinos "ao recolher", o bot paga em boss coins o que falta aos treinos para não perderem o bónus. Um amigável que fique para fazer a meio de uma passagem e um clube novo já não ficam à espera.

### Adicionado
- **Fim dos eventos "ao recolher" (D-064):** nos eventos em que o bónus de treino conta ao recolher (Training Camp Mania, Golden Oldies, Extreme Training, Stadium Blitz), das 22:30 às 23:00 do último dia o bot acaba com boss coins (2 por hora que falta) os treinos que só acabariam depois do fim. Recolhidos depois do fim, perdiam o bónus (visto no Golden Oldies). O bot acorda às 22:30 desse dia; cada treino acabado fica em `treinos/` com o custo e o motivo.

### Corrigido
- **Amigável perdido a meio de uma passagem:** um amigável (ou outra hora do pré-jogo, estádio, médico…) que ficasse para fazer enquanto o bot via vídeos era esquecido no fim da passagem, e o bot dormia até ao relógio seguinte (FC Van: 44 min). Agora faz logo outra passagem.
- **Clube novo:** quando a janela vê um clube que não estava na leitura anterior, o bot faz logo uma passagem (treinos, patrocinadores, amigáveis, estádio), em vez de esperar pelo próximo relógio. No registo: "Clube novo (…): passagem já".

## [0.13.8] — 2026-10-18

O cartão de compras passa a ver lugares vazios no 11 e posições sem suplente, e os amigáveis deixam de pedir o próximo adversário.

### Adicionado
- **Lugar vazio no 11:** o passo "Onze" do pré-jogo fica amarelo com "Lugar 3 do 11 vazio (DC)" (a posição que a formação pede). No cartão de compras, o lugar conta como quem o ocuparia, como o titular à venda.
- **Suplente no cartão de compras:** quando uma posição (GR, DEF, MED, ATA) do 11 não tem ninguém fora dele disponível, fora da lista de vendas e com condição de 80 % ou mais, o cartão sugere primeiro jogadores dessa posição ("suplente (DEF sem suplente)").

### Corrigido
- **Amigáveis:** o bot já não pede amigável ao próximo adversário oficial, que o jogo recusa sempre (400).
- **Paragem com a janela fechada:** fechar a app já não deixa no registo "Parou: erro (Signal source has been deleted)"; fica o motivo real.
- **Versão na janela:** a 0.13.7 mostrava 0.13.5.

## [0.13.7] — 2026-10-18

O bot passa a registar a experiência (XP) do treinador depois de cada jogo, e as legendas dos vídeos do OSMPro entram no repo para estudo.

### Adicionado
- **Registo da XP do treinador (D-062):** só leituras. Depois de cada jornada, uma linha por jogo do dono (liga ou taça) em `logs/<PC>/xp/AAAA-MM.jsonl`: resultado, adversário humano (com o rating) ou CPU, rating da conta, saldo nessa liga e quanto mudaram, bónus da jornada e nível. No registo do bot, "XP: …".
- **Comando `osmbot xp`:** lê os registos de todos os PCs e mostra a tabela e a média da variação por resultado e tipo de adversário.
- **Estudo dos vídeos do OSMPro (D-063):** `tools/osmpro_legendas.py` guarda as legendas de cada vídeo em `OSMPro/_kb/legendas/` (retoma onde parou e espera quando o YouTube bloqueia); `tools/osmpro_estado.py` gera `OSMPro/_kb/ESTADO.md` (o que está transcrito e analisado). Primeiras notas de análise em `OSMPro/_kb/notas/`.

## [0.13.6] — 2026-10-17

O bot passa a correr no Mac.

### Adicionado
- **Versão para Mac (D-061):** `python tools/build_mac.py --zip --dmg` constrói `dist/mac/OSMbot.app`, o zip portátil e o `.dmg`. O `dist/` passa a ter uma pasta por sistema (`dist/windows/`, `dist/mac/`).
- **Mac acordado:** enquanto o bot corre, o Mac não adormece nem desliga o ecrã (`caffeinate`, termina com o bot; fechar a tampa continua a adormecer).

### Alterado
- **Janela no Mac:** colunas mais estreitas para caber num ecrã de 13", nunca maior do que o ecrã, menu dentro da janela; abrir pastas usa o Finder.

## [0.13.5] — 2026-10-16

O aviso do banco passa a ler o banco como o jogo: por lugares de cada posição.

### Corrigido
- **Aviso do banco:** o banco tem lugares fixos por posição (12 GR, 13 e 16 DEF, 14 e 17 MED, 15 e 18 ATA). Um jogador num lugar de outra posição deixa de dar avisos sem sentido ("Akanni 51 entra antes de Anton 103") e passa a ser dito como é: "Tens um defesa a suplente do ataque: Akanni 51". A ordem dos suplentes compara só quem está nos lugares da sua posição.

## [0.13.4] — 2026-10-16

Nos eventos que dão mais progressão aos jogadores velhos, os de 30+ também podem ser postos a treinar.

### Adicionado
- **Eventos de veteranos (D-060):** enquanto decorre um evento do calendário que dá mais progressão aos jogadores velhos (p. ex. o Golden Oldies, 17–18/10), o limite dos 30 anos sai: os de 30+ são considerados com a mesma regra (rotação, previsão do jogo, o melhor). No registo, "30+ no evento dos veteranos". Cada treino fica com a idade, a previsão e o ganho, para medir se o bónus compensa.

## [0.13.3] — 2026-10-16

Nos eventos de treinos, os treinos postos antes do evento já não ficam horas a ocupar o lugar.

### Adicionado
- **Evento de treinos (D-059):** quando o evento começa, o bot acaba com boss coins os treinos que estavam a correr antes dele (o jogo não os encurta) e põe logo treinos do evento. Custa o que o jogo cobra: 2 boss coins por hora que falta, arredondada para cima (2 a 16 por treino). Um só pedido acaba e recolhe o treino; fica registado com o custo e o ganho.
- **Procura do evento:** nos dias de evento de treinos do calendário, o bot acorda às 05:30 e volta a ver de 10 em 10 min até às 07:00, ou até o evento aparecer.

## [0.13.2] — 2026-10-16

O cartão de compras só mostra reforços onde fazem falta, e as vendas no registo ficam com o preço e a hora verdadeiros.

### Alterado
- **Reforços no cartão de compras:** comparados com o titular da **mesma posição específica** (um MCO já não é reforço de um MC), e só onde esse titular está **abaixo da média do 11**. Um titular à venda conta como quem entraria para o lugar dele (o melhor do resto do plantel nessa posição que não esteja também à venda); sem ninguém, o lugar fica aberto.
- **Hover do cartão de compras:** a coluna "Valor" passa a "× valor", com vírgula ("1,23×").

### Corrigido
- **Vendas com o preço errado no registo:** com o bot parado (ou a correr noutro PC), um jogador voltado a pôr à venda a outro preço aparecia vendido ao preço antigo. O preço e a hora da venda vêm agora das transferências da liga ("vendido às …"); se o jogador foi listado de novo com o bot parado, o registo diz isso.

## [0.13.0] — 2026-10-16

O cartão de compras mostra a melhor compra do momento, por uma estratégia tirada dos registos, e os círculos cheios ficam na cor do clube.

### Alterado
- **Cartão de compras (antes "SALE"):** mostra **a melhor compra** e, ao passar o rato, **as 3 melhores**. Entram jogadores do jogo **com ou sem SALE**: para revender, os de **valor entre 10 e 40 M** (revendem até 100 M e vendem em menos de dia e meio); para reforçar, os melhores do que o titular mais fraco da posição. Só os que cabem no dinheiro do clube, os mais baratos face ao valor primeiro. Já não é preciso ter uma vaga livre na lista de vendas. A etiqueta SALE só aparece quando o jogador a tem.
- **Pechincha:** até **1,25 × o valor** (era 1,1×, que nunca aparecia: o jogo vende a partir de ~1,19×).
- **Círculos cheios** (treino pronto, médico, advogado e treinador universal prontos, estádio no máximo): na **cor do clube**, um pouco mais forte do que a dos temporizadores, em vez de verde.

### Adicionado
- **Registo de todos os anúncios do jogo** em `logs/<PC>/transferencias/jogo/`: quando aparecem e saem, com o primeiro e o último preço. Os registos mostraram que o jogo baixa os preços cerca de 4 % por dia.

### Corrigido
- **Hovers com o círculo verde:** sem os cantos brancos à volta.
- **Médico, advogado e treinador universal:** os círculos ficam alinhados.
- **"Treinador universal":** já não aparece cortado; a letra encolhe até caber.

## [0.12.3] — 2026-10-15

Os vídeos já não param com a janela das boss coins por reclamar, os erros do servidor do jogo ficam explicados no registo, e a janela tem vários retoques.

### Corrigido
- **Vídeos parados com "botão não encontrado":** com boss coins por reclamar, o jogo abre uma janela ("Boss Coins não reclamadas") que tapa a loja e o treino. O bot passa a carregar em *Claim* nessa janela, como já fazia na da energia.
- **"string indices must be integers":** quando o servidor do jogo falha numa leitura (erro 5xx ou 429), o registo diz agora "o jogo respondeu N a caminho: mensagem", e o bot espera e tenta outra vez, como quando falta a rede.

### Alterado
- **Hovers do campeonato e do valor do plantel:** a linha do clube fica numa faixa da cor do clube e os números não se partem ("965,81 M" inteiro). No campeonato aparece um certo verde quando o clube está no lugar do objetivo ou acima, e um "!" amarelo quando está abaixo. Na pré-época não aparece nenhum dos dois.
- **Hover do adversário:** valor do plantel em linhas, como os outros hovers.
- **Estádio no máximo:** o texto e o "MAX" na cor do clube.
- **Treinador universal:** "Treinador universal" a cinza por cima do nome, centrado; o número de jogos só aparece quando existe.
- **Médico e advogado sem ninguém:** a imagem fica esbatida, sem ficar a preto e branco.
- **Treino secreto e estágio:** o hover já não repete o nome.
- **SALE:** passa a uma faixa azul com a etiqueta SALE, as marcas (reforço, pechincha), o jogador, o preço e o lucro; o hover mostra os detalhes numa tabela. Corrigido o "&gt;" que aparecia no texto e o hover cortado.

## [0.12.2] — 2026-10-15

Os hovers do campeonato e do valor do plantel passam a tabelas como as do jogo.

### Alterado
- **Hover do campeonato:** uma tabela como a do jogo, com # · Clube · J · DG · Pts (jogos e diferença de golos) e o objetivo da época por baixo. O título já não fica colado à primeira linha e as colunas ficam alinhadas.
- **Hover do valor do plantel:** o mesmo formato, com # · Clube · Valor · Jogadores · Média.
- **Calendário das diárias:** sem hover.

## [0.12.1] — 2026-10-15

Boss coins e dinheiro do inventário reclamados sozinhos, calendário nas diárias e o prémio do início de sessão sempre conhecido.

### Alterado
- **Boss coins e dinheiro do clube no inventário:** vão logo para a carteira, como o "Claim" do jogo (p. ex. o prémio diário das missões, que fazia aparecer "Boss Coins não reclamadas"). O dinheiro do clube vai para o clube com menos dinheiro (fundos + poupança). Os outros itens (trocas de posição, treino +100) continuam no inventário para usares tu.
- **Calendário nas diárias:** o texto "DIÁRIAS" da barra de cima passa a ser um ícone de calendário, no estilo do relógio.
- **Prémio do início de sessão:** o bot guarda os prémios dos próximos dias quando os lê, por isso sabe o de hoje mesmo que tenha sido reclamado noutro PC ou no site; o hover mostra também o de amanhã.
- **Textos:** "Prémio do dia" passa a "Prémio diário"; sem prémio hoje, o hover diz "Sem prémio do dia" e, por baixo, o de amanhã.

## [0.12.0] — 2026-10-15

A pré-época passa a ter o mesmo tratamento que o resto da época, e os tempos longos aparecem em dias.

### Alterado
- **Pré-época:** o bot deposita na poupança e faz os 4 amigáveis em **cada dia** da pré-época, não só antes do 1.º jogo do campeonato. O "jogo do dia" é a hora do 1.º jogo do campeonato (1 jogo por dia). O analista e os especialistas ficam para o jogo a sério.
- **Tempos em dias:** a partir de 24 h aparece "2 dias e 10h59" em vez de "58h59" (janela, registo e `treinos`).
- **Valor do plantel:** ao passar o rato sobre o lugar e o valor do plantel ("1.º 1032,74 M") aparece a tabela da liga por valor, como no jogo: em 1.º, os 2 de baixo; senão 1 acima e 1 abaixo, com valor, jogadores e média.
- **Hovers redundantes retirados:** os círculos da força (o do clube e o do adversário) deixam de ter hover; o hover no nome do adversário mostra só o valor do plantel, sem a força.

## [0.11.14] — 2026-10-14

Os "SALE" que valem a pena, no cartão de cada clube.

### Adicionado
- **SALE no cartão do clube:** uma linha verde com o melhor "SALE" que cabe no dinheiro (conta + poupança) e o lucro estimado se o revenderes ao máximo; ao passar o rato, os 3 melhores, com o preço, quanto é do valor e as marcas **reforço** (melhor do que o titular mais fraco da posição), **pechincha** (até 1,1× o valor) ou só negócio. Os negócios só aparecem com uma vaga livre na lista de vendas; os reforços aparecem sempre. O lucro leva "?" quando a liga não vendeu nada ao máximo nos últimos 3 dias.

## [0.11.13] — 2026-10-14

Médico, advogado e analista com o tempo dos eventos, e o 4-4-2 B aceite quando faltam extremos em forma.

### Corrigido
- **Médico, advogado e analista nos eventos:** pediam sempre o temporizador normal (médico e advogado 8 h, analista 1 h), mesmo com um evento a dar menos tempo (no Super Staff: 3 h e 15 min). Passam a pedir o do evento, como os treinos já faziam; sem as definições do jogo, o normal.
- O registo dizia sempre "(8 h)" e "(1 h)"; passa a dizer a duração real. A hora de levantar, os círculos do médico e do advogado e a duração das melhorias do estádio num evento também passam a vir das definições do jogo.

### Alterado
- **4-4-2 B sem extremos em forma:** o 4-3-3 A precisa de um extremo esquerdo e um direito em forma (condição ≥ 80 %, sem lesão nem castigo). Se faltar um dos lados, o 4-4-2 B conta como certo: o passo "Onze" fica verde com um "ⓘ" e a razão ao passar o rato.
- **Desarme com árbitro muito brando:** Agressivo também conta como certo (antes: só Extremo).

## [0.11.12] — 2026-10-14

O aviso da formação passa a comparar as equipas como o jogo: com os bónus do círculo ("+3 %") e a vantagem de casa.

### Alterado
- **Formação contra um adversário mais forte:** qualquer formação de 5 defesas (5-3-2, 5-2-3, 5-4-1) conta como certa, e basta o adversário ser mais forte (antes: só o 5-3-2, e só com mais de 5 %). O aviso diz "devia ser de 5 defesas (adversário mais forte)".
- **"Mais forte" conta os bónus do jogo e a casa:** a força de cada lado é o rating da equipa com os bónus que o jogo mostra no círculo ao lado do emblema (sequência de logins dos dois lados; o estágio e o treino secreto do dono, quando marcados) e +5 % para quem joga em casa (nada em campo neutro). O bónus do adversário só conta depois da análise e com treinador humano, como no site.

## [0.11.11] — 2026-10-14

O PC não adormece com o bot ligado, os treinos passam à frente dos vídeos da loja, e o treino secreto e o estágio aparecem no pré-jogo.

### Adicionado
- **Treino secreto e estágio no pré-jogo**, no fim da lista, com os ícones do próprio jogo: verde (e um anel verde no ícone) quando estão marcados para o próximo jogo, cinzento quando não estão ou não há jogo nesta jornada (o porquê ao passar o rato).
- **Hora de início dos eventos:** entre as 05:30 e as 07:00 as definições do jogo são lidas de 10 em 10 min, e o registo diz entre que horas o evento começou ou acabou.

### Alterado
- **O PC não adormece** enquanto o bot trabalha (nem apaga o ecrã: nos PCs com "Modern Standby" é o ecrã apagado que os põe a dormir). Ao parar o bot, tudo volta ao normal; bloquear o PC continua a funcionar.
- **Treinos antes dos vídeos:** a série de vídeos da loja pára quando um treino acaba; o bot recolhe e põe os treinos e vê o resto dos vídeos a seguir.
- **Especialistas com o mesmo ataque:** ganha quem tiver o resto das stats melhor (overall + defesa), e não o primeiro da lista.

### Corrigido
- **Círculos dos treinos** desenhados sempre contra 8 h: num evento de treinos de 2 h apareciam quase cheios logo no início. Passam a usar a duração do jogo (2 h e 1h30 no Super Staff).
- O registo dizia sempre "Treinador universal: … a treinar (6 h)"; passa a dizer a duração real.

## [0.11.10] — 2026-10-14

Hover que diz quem está fora de posição, aviso do banco pela posição específica e o domínio mundial esclarecido.

### Adicionado
- **Hover nas "Posições":** diz quem está fora da sua posição específica ("Messi (ED) a jogar a PL"), pelo mapa de lugares de cada formação do próprio jogo. O ponto conta como o jogo: 9/11 = 2 fora.

### Alterado
- **Aviso "suplente melhor que titular"** só compara a mesma posição específica (um PL só com o PL, um extremo só com os extremos), porque o jogo diz que os jogadores rendem mais na sua posição. A ordem do banco continua pela posição geral, como o jogo escolhe numa lesão.

### Corrigido
- **Vídeos da loja com erro** ("Executable doesn't exist … firefox-1555") no bot construído hoje: a pasta levava um Playwright mais novo do que o Firefox copiado. A construção passa a usar o mesmo Playwright do ambiente de desenvolvimento e recusa construir se o Firefox não for o que ele pede.

## [0.11.9] — 2026-10-13

Avisos do pré-jogo, o registo dos jogos como o jogo os mostra, a regra da formação revista com 272 jogos e hovers novos.

### Adicionado
- **Avisos na checklist** (a amarelo, com o porquê ao passar o rato): **Banco** quando um suplente pior entra antes de um melhor da mesma posição ("Akanni 51 entra antes de Ndicka 107") ou um suplente em forma é melhor do que um titular; **Onze** quando o desarme não serve ao árbitro do próximo jogo ou a formação foge à regra; **Especialistas** passa a dizer que papel está errado e quem a regra pede. O bot só avisa: o onze, o banco e a tática continuam a ser teus.
- **Registo dos jogos completo** em `logs/<PC>/jogos/`: cada jogo de liga e taça de todos os clubes com a força de cada equipa nesse jogo, formações, estatísticas, quem jogou com a nota e os eventos ao minuto (golos, cartões, lesões, substituições). Na primeira vez, a época inteira (272 jogos nas 2 ligas). Um jogo já registado noutro PC não é lido outra vez.

### Alterado
- **Regra da formação:** 4-3-3 A sempre; 5-3-2 só com o adversário mais forte por mais de 5 %. O 4-3-3 B deixa de ser a regra para jogos parecidos.
- **Hovers** com cantos redondos, mais espaço e a primeira linha como título.
- As **setas verdes** das vendas desaparecem quando os slots de venda voltam a encher.
- A linha de cada jogo teu no registo diz também a força do jogo ("força do jogo 720/782").

### Corrigido
- A **força do teu clube** não aparecia quando o onze tinha um lugar vazio (um titular lesionado retirado); passa a contar pela formação da tática, como o jogo.

## [0.11.8] — 2026-10-13

Força das equipas, objetivo da época e o aviso de posição sem suplente na janela; corrigido o calendário de eventos.

### Adicionado
- **Força da equipa num círculo**, o mesmo número que o jogo mostra (ex.: 109): no cartão, entre o nome e o dinheiro; na faixa do jogo, a do adversário logo a seguir ao lugar dele, **só depois da análise** (como no jogo). O do adversário fica verde se for mais fraco, vermelho se for mais forte, amarelo se estiverem perto. Ao passar o rato: força, valor do plantel, jogadores e média por jogador (também no nome do adversário).
- **Hover no lugar do campeonato:** os 3 primeiros com os pontos (abaixo do 3.º: os 2 primeiros e o teu clube) e o objetivo da época ("Objetivo: 4.º ou acima"). Com o título matematicamente garantido, o cabeçalho diz **"Campeões"**.
- **Posição sem suplente:** a linha dos cansados diz `(sem suplente DEF)` quando o cansado não tem quem o substitua; ao passar o rato, até 3 jogadores "SALE" dessa posição que cabem no dinheiro do clube. Só sugestão: o bot não compra.

### Alterado
- O alarme do confronto direto na faixa do jogo é maior; a coluna do clube ficou mais larga para o nome caber ao lado do círculo.

### Corrigido
- **Calendário de eventos:** a partir da 2.ª passagem do bot dava "erro ('list' object is not callable)" e não lia o fórum. Novo teste corre o ciclo várias vezes para apanhar este tipo de erro.

## [0.11.7] — 2026-10-12

Especialistas pela tua regra, 8 amigáveis no Intense Friendlies e o registo de todos os jogos.

### Adicionado
- **Especialistas:** nas últimas 4 h antes de cada jogo, o bot põe capitão, penáltis, livres e cantos pela tua regra (só corrige o que estiver diferente; o mesmo jogador pode ter vários papéis). Na checklist, "Especialistas" fica amarelo quando não seguem a regra.
- **Intense Friendlies:** durante o evento, 8 amigáveis por jornada em vez de 4, cada um registado com o progresso dos jogadores e o nome do evento, para ver se compensa.
- **Registo dos jogos** em `logs/<PC>/jogos/`: todos os jogos de liga e taça das tuas ligas, uma vez por jornada (resultado, árbitro e rigor, classificação, valor e média do onze das duas equipas, nota e golos de cada jogador); nos teus jogos também a tua tática antes do jogo. Na primeira vez, a época até agora (resultado e árbitro).

### Alterado
- **Inventário** à direita, junto ao estado do bot, maior e sem número; ao passar o rato, só o que expira, com o tempo em dias e horas ("1 dia e 13 horas").

## [0.11.6] — 2026-10-12

O inventário deixa de perder itens: o que vai expirar é usado a tempo.

### Adicionado
- **Itens que expiram usados 4 h antes:** os **treinadores universais** vão para a equipa com mais a ganhar (a de pior plantel, se empatar) e treinam, enquanto duram, o titular de qualquer posição pela rotação dos treinos; os **sacos** abrem-se e os boss coins que saírem vão para a carteira. Trocas de posição e progressão continuam à mão.
- **Inventário na barra de cima**, com o ícone do jogo e o número de itens; um ponto amarelo quando algo expira em menos de 24 h; ao passar o rato, cada item e o tempo que lhe falta.
- **Treinador universal no quadro**, ao lado do médico e do advogado, só enquanto está ativo: quem treina e o tempo que falta; a sessão aparece também na linha do tempo.

### Corrigido
- Os vídeos de treino nunca escolhem a sessão do treinador universal (o botão dele não é conhecido).

## [0.11.5] — 2026-10-12

Calendário de eventos na janela e as diárias explicadas ao passar o rato.

### Adicionado
- **Próximo evento na barra de cima**, à frente das diárias ("Próximo evento: Super Staff · 14/10", ou "Evento agora: … · até …"). Ao passar o rato abre o **mês inteiro como calendário**: o nome do evento no quadrado do dia, a laranja; hoje com borda branca. Passando o rato num dia de evento, os efeitos (em português ou inglês, como a janela).
- **Diárias ao passar o rato:** no início de sessão, o prémio de hoje com o ícone (boss coins, fundos…); nas missões, as 3 de hoje, feitas (certo verde) ou não (círculo amarelo), com o progresso; no prémio do dia, o de hoje e o de amanhã.

### Corrigido
- As diárias da barra de cima já não ficam cortadas quando há pouco espaço.

## [0.11.4] — 2026-10-12

Calendário de eventos sozinho.

### Adicionado
- **Calendário de eventos:** o bot lê sozinho, no fórum oficial, o calendário do mês que a equipa do OSM publica (Transfer Madness, Intense Friendlies…). Lê o mês atual se faltar e, a partir do dia 25, o seguinte; no máximo uma vez por dia, com o Firefox do bot escondido. A linha do tempo mostra o evento em curso e os dos próximos 7 dias.
- **Evento no jogo:** de hora a hora o bot vê nas definições do jogo o que um evento mudou (treinos de 2 h, 6 vagas de venda, analista de 15 min…) e diz no registo quando começa e acaba.
- Registos em `logs/<PC>/eventos/` (o calendário e as mudanças).

## [0.11.3] — 2026-10-12

Treinos para quem tem mais a ganhar, rotação que não se perde ao mudar de PC, e registos para estudar o jogo.

### Alterado
- **Treinos:** entre os titulares que menos treinaram nesta jornada, vai o que tem **maior previsão do jogo** (mais para ganhar), e só depois o melhor. Os jogadores de rating muito alto ganham 2–3× menos por treino.
- **Rotação entre PCs:** o bot conta também os treinos que encontra no jogo (os do outro PC e os teus), e não só os que ele pôs. Assim não volta a treinar o mesmo jogador depois de mudares de PC.

### Adicionado
- **Registos para estudar o jogo**, em `logs/<PC>/` (uma linha JSON por acontecimento):
  - `treinos/`: quem foi posto a treinar e os outros candidatos da posição (previsão, treinos na jornada); ao recolher, o ganho, o bónus e o rating antes e depois.
  - `amigaveis/`: o que cada amigável mudou no progresso e nas estatísticas dos jogadores.
  - `medico/`: jogos de baixa antes e depois do médico e do advogado.
  - `transferencias/sale/`: quando aparece e quando sai cada jogador "SALE" (preço até 1,5× o valor). No registo do bot, uma linha "SALE novos" com os melhores.

## [0.11.2] — 2026-10-12

Amigáveis ao longo do dia e analista levantado logo que acaba.

### Alterado
- **Amigáveis:** os 4 amigáveis de cada jogo deixam de esperar pelas últimas 4 h: o 1.º faz-se a partir de 16 h antes do jogo, o 2.º de 12 h, o 3.º de 8 h e o 4.º de 4 h. Se o PC esteve desligado, faz logo os que estão em atraso. Os que fizeres à mão contam.
- **Analista:** é levantado assim que acaba, a qualquer hora (antes só nas últimas 4 h). Enviá-lo continua só nas últimas 4 h.
- **Linha do tempo:** mostra a hora do próximo amigável ("já" quando está em atraso) e a da análise.

## [0.11.1] — 2026-10-12

### Corrigido
- **O bot parava ao pôr o 1.º treino** ("unsupported operand type(s) for +=: 'dict' and 'int'"), desde a 0.11.0.
- **Uma paragem por erro fica no registo** (com o ficheiro e a linha), e não só na janela.

## [0.11.0] — 2026-10-12

Treinos em rotação entre os titulares, dinheiro na poupança antes de cada jogo, menos leituras com a janela fechada.

### Alterado
- **Treinos:** cada treino vai para o titular da posição que menos treinou nesta jornada, o melhor primeiro (antes era sempre o melhor da posição, mesmo no banco). Treinar o mesmo jogador várias vezes na mesma jornada rende cada vez menos. Cada linha "a treinar" do registo diz a previsão do jogo e se é o 1.º, 2.º… treino desse jogador na jornada.
- **Janela escondida ou minimizada:** lê o jogo de 15 em 15 min (à vista continua de 3 em 3).

### Adicionado
- **Poupança:** 5 min antes de cada jogo o bot deposita na poupança o que estiver nos fundos, para render o juro do jogo. Aparece na linha do tempo.

## [0.10.4] — 2026-10-11

4 amigáveis antes de cada jogo e registo do motor de transferências.

### Alterado
- **4 amigáveis antes de cada jogo** (eram 1), contando os que fizeres à mão; na checklist do pré-jogo aparece "Amigáveis (0)" a "(4)", verde logo com o 1.º. Sem boss coins para todos, faz os que der e avisa.

### Adicionado
- **Registo do motor de transferências:** em cada liga, o bot regista quando o jogo passa a comprar jogadores, o que estava à venda (preço, % do máximo, idade, posição) e o que foi vendido ou retirado, em `logs/<PC>/transferencias/motor/`, e uma linha no registo do bot. Só leitura; serve para estudar com o tempo quanto se vende a cada preço.

## [0.10.3] — 2026-10-11

Hora das vendas no registo do bot, para estudar até onde se vendem os jogadores caros.

### Adicionado
- **Lista de transferências no registo:** cada jogador que pões à venda fica registado com o preço e a percentagem do preço máximo (≈ 2,5 × o valor). Quando vende, o registo diz por quanto, desde quando estava à venda, quando foi vendido e quanto demorou. A hora de entrada vem do próprio jogo; a hora da venda tem a precisão das leituras do bot (3 min).

## [0.10.2] — 2026-10-10

Linha do tempo com bola nos jogos e temporizador quando o bot está à espera; valor do plantel e janela corrigidos.

### Alterado
- **Linha do tempo:** ícones maiores; o logo do clube, pequeno, antes da linha de baixo (em vez do toque de cor); uma bola de futebol nos jogos de cada equipa; o temporizador em AGORA quando o bot está à espera.
- **Cone do treino** dentro do círculo do temporizador.
- **Cartões dos clubes** acabam alinhados com a linha do tempo.

### Corrigido
- **Valor do plantel** do próprio clube estava preso a uma leitura antiga; Ver → Atualizar volta a ler tudo do jogo.
- **Cartões cortados à direita** em janelas estreitas: a janela tem agora uma largura mínima.
- Sem a janela disponível, o `OSMbot.exe` mostra o erro verdadeiro em vez de um segundo erro.

## [0.10.1] — 2026-10-10

Janela com imagens e ícones do jogo: treinos, médico, advogado, linha do tempo e diárias.

### Alterado
- **Treinos, médico e advogado com imagens:** o cone dentro de cada treino e as figuras do médico e do árbitro dentro dos círculos; o tempo que falta aparece ao passar o rato. Por baixo do médico e do advogado, o jogador com a cruz vermelha ou o cartão vermelho e os jogos de fora; sem ninguém, a figura fica desbotada. Médico e advogado ficam alinhados com os treinos.
- **Linha do tempo com ícones** em vez das bolinhas (boss coin, treino, dinheiro, missões, estádio, cruz do médico, cartão do advogado), com um toque da cor do clube.
- **Temporizadores na cor do clube**, meio apagada; o verde fica só para o que acabou.
- **Cartão do clube:**
  - o dinheiro passa para a linha do nome, à direita, maior e com ícone;
  - uma seta verde a subir quando um jogador é vendido (quem e por quanto ao passar o rato);
  - a vaga livre na lista de transferências aparece por baixo dos patrocinadores;
  - valor do plantel e patrocinadores a negrito (patrocinadores a branco);
  - "em 3h33" na mesma linha que o adversário.
- **Estádio:** só o nome por baixo de cada círculo; ao passar o rato, "MAX" ou o tempo que falta; espaçamento igual.
- **Pré-jogo e diárias** com ícones novos, todos do mesmo tamanho; diárias com maiúscula inicial.
- **Boss coins** com o ícone grande à direita e o "+X" centrado.
- **Mensagens ao passar o rato** no estilo da janela e quase instantâneas.

## [0.10.0] — 2026-10-10

Cartão do clube mais limpo: valor do plantel e patrocinadores com aviso, estádio que enche com o tempo, barra de cima a toda a largura.

### Alterado
- **Barra de cima a toda a largura:** os boss coins começam à mesma altura que o primeiro clube.
- **Valor do plantel:** o lugar na liga por valor a cores (1.º e 2.º a verde, os 3 últimos a vermelho, amarelo pelo meio) e o valor total a branco; ao passar o rato, o número de jogadores e a média.
- **Patrocinadores:** só o valor por ronda ("1,12 M/ronda"); se faltar algum dos 4, aparece ⚠ e, ao passar o rato, quantas vagas estão vazias.

### Corrigido
- **Estádio:** o círculo da parte a subir já enche com o tempo, mesmo quando a janela abre a meio da obra (o jogo só dá a hora do fim; sem outra pista, conta-se uma obra normal de 18 h). Ao passar o rato, mostra o tempo que falta.

## [0.9.7] — 2026-10-10

Janela com letra nova (Sora) e cartões com as cores de cada clube.

### Alterado
- **Cores do clube:** a faixa do próximo jogo deixa de ser verde em casa / vermelha fora e passa a ter a cor do clube, tirada do logótipo ("CASA"/"FORA" fica como etiqueta). O cartão de cada clube leva a mesma cor de forma discreta: risca no topo, brilho leve e contorno. A cor é lida no interior do escudo (todos os logótipos do OSM têm a mesma moldura dourada) e é a mesma no cartão, na faixa e na linha do tempo.
- **Letra Sora** em toda a janela (licença OFL, vai dentro do programa; se não carregar, fica a Segoe UI).
- A linha da venda, por baixo do dinheiro, cabe numa só linha.

## [0.9.6] — 2026-10-09

Janela nova com linha do tempo e em inglês; o bot já não repete pedidos que o jogo recusou; médico corrigido; transferências guardadas para estudo.

### Alterado
- **Janela nova** (D-030): fundo de estádio; diárias e "A trabalhar desde" em cima; cada clube num cartão de 3 colunas (clube com a faixa do próximo jogo verde em casa / vermelha fora · treinos em anéis · pré-jogo em coluna com "N/8"); à direita os boss coins em destaque e a **linha do tempo**, com o "agora" a meio, o que vem a seguir por cima e o que o bot já fez por baixo, a escurecer. Estádio em 3 círculos e médico/advogado em 2 círculos por baixo dos treinos. Saem o painel de baixo e a barra de estado.

### Adicionado
- **Inglês na janela** (D-031): menu **Idioma / Language** (Português · English), guardado por PC; traduz a janela e os avisos e erros. Os logs continuam em português.
- **Transferências guardadas:** uma vez por dia o bot guarda as transferências da liga de cada equipa em `logs/<PC>/transferencias/`, para estudar mais tarde os preços dos jogadores caros (D-029). Só leitura.

### Corrigido
- **Pedidos recusados já não se repetem** (D-032): quando o jogo diz "não", o bot anota e só volta a tentar quando faz sentido: na jornada seguinte (médico, advogado, analista, amigável contra esse clube), no dia seguinte (início de sessão, missões, patrocinador recusado), quando acaba o tratamento em curso (2.º lesionado) ou quando houver mais dinheiro (estádio). A anotação fica guardada no PC (reiniciar não recomeça as tentativas) e apaga-se quando muda a versão. Falta de rede, erro do servidor ou "demasiados pedidos" continuam a ser tentados como antes.
- **Advogado:** o bot já não tenta pôr no advogado um suspenso de 1 jogo (o jogo recusava com 400, e o bot tentava em cada passagem).
- **Médico:** o bot já levanta o tratamento acabado. O pedido certo é o `api/v1` (o bot usava o `v1.1` e o jogo respondia 404); sem isso o lesionado ficava à espera e não voltava ao médico.

## [0.9.5] — 2026-10-09

A barra de baixo diz o que o bot está a fazer e o que vem a seguir; o estádio tem barra; o "+X" conta só a loja; menos vídeos da loja falhados.

### Alterado
- **"+X" dos boss coins:** conta só o que os vídeos da loja deram desde que o bot arrancou; o que gastas no jogo fica de fora, por isso nunca fica negativo. Letra maior.
- **Estádio:** a parte a subir aparece numa linha própria, "Campo 1/3", com uma barra e o tempo que falta. A duração é calculada (18 h, ou 4 h nos eventos); quando não dá para saber, só o tempo.
- **Pré-jogo:** sem percentagem, só as marcas.
- **Barra de baixo:** o que o bot está a fazer agora e o que vai fazer a seguir ("agora: vídeo da loja 8/9 · a seguir: vídeo de treino Fulano (Clube)").

### Corrigido
- **Vídeos da loja falhados (~4%):** o botão "Watch ad" ficava fora do ecrã, à direita da loja. O bot desliza até ele antes de clicar, tenta uma 2.ª vez logo a seguir se falhar e guarda uma captura 5 s depois do clique.

## [0.9.4] — 2026-10-09

O quadro atualiza-se sozinho de 3 em 3 minutos, mesmo com o bot a meio de um vídeo. Os vídeos já não falham por causa dos ecrãs que o jogo põe à frente, e o bot gasta muito menos processador.

### Adicionado
- **Quadro atualizado de 3 em 3 minutos** pela própria janela (só leituras), mesmo com o bot ocupado; mostra sempre a leitura mais recente (D-027).
- **Ver → Atualizar** (primeira opção do menu Ver): lê o jogo na hora, com o bot a trabalhar ou parado.
- **Janela "Unclaimed Energy":** o bot carrega em Claim (D-028); antes bloqueava todos os vídeos.

### Corrigido
- **Vídeos de treino e de dinheiro falhavam** quando o resultado do último jogo aparecia tarde (o jogo mostra-o sempre na primeira abertura de cada sessão): o bot ficava na página inicial ou noutro clube. Agora confirma que está no clube certo (e, no treino, na coluna do treinador) e, se não estiver, volta a entrar, até 3 vezes.
- **Processador:** cada pedido ao jogo carregava de novo os certificados de segurança (~0,35 s de CPU por pedido; ~25 s por leitura do quadro). Agora carregam-se uma vez.
- **Sessão:** o bot e a janela nunca renovam a sessão ao mesmo tempo (um só cadeado no programa); quem chega depois usa o passe novo.
- **Registo de vendas:** dois clubes lidos ao mesmo tempo podiam apagar as vendas um do outro em `~/.osmbot/sales.json`.

## [0.9.3] — 2026-10-09

Quadro novo na janela, médico e advogado automáticos, e o analista passa a ser levantado.

### Adicionado
- **Médico e advogado** (`THEORY.md` §18): todos os lesionados vão ao médico logo que se lesionam (pode repetir-se na jornada); os suspensos vão ao advogado (1 vez por jornada). De graça, 8 h; o bot levanta-os quando acabam. Se o jogo só deixar um de cada vez, os outros esperam. O pedido do advogado e o de levantar seguem o padrão dos outros (por confirmar no primeiro uso); se o jogo recusar, o bot avisa uma vez e não insiste.
- **Levantar o analista:** a análise só conta na checklist do jogo depois de levantada; o bot levanta-a quando a hora do analista acaba, mesmo que tenha sido o dono a enviá-lo.
- **Vendas:** cada jogador vendido aparece junto ao dinheiro ("Fulano vendido · +X M") até o dono voltar a ocupar essa vaga da lista.

### Alterado
- **Quadro da janela** (D-026): clubes em grelha 2×2 com scroll quando não cabem; cada clube com logótipo, nome grande e faixa com a cor do logótipo; próximo jogo com adversário, (H)/(A) e aviso de confronto direto; Liga, Taça e Valor do plantel; dinheiro num só número; vaga livre na lista com destaque; estádio em 2 linhas; checklist pré-jogo; lesionados e suspensos. Em baixo: boss coins com o ganho da sessão e os contadores (loja, acelerar treinos, dinheiro, reward cumulativo, diárias). Cores simplificadas.
- **O quadro lê o jogo em ~4 s** (antes ~15 s): vários pedidos ao mesmo tempo (no máximo 6, como um browser) e o que muda pouco fica guardado (calendário 10 min, valor dos planteis 1 h).

## [0.9.2] — 2026-10-08

O bot faz o amigável e a análise do adversário 4 horas antes de cada jogo, se ainda não estiverem feitos. Os vídeos passam a correr sem som e a pasta portátil já não abre consola.

### Adicionado
- **Amigável e análise do adversário** (D-025, `THEORY.md` §6): 4 horas antes de cada jogo, em todas as equipas, se a checklist do jogo ainda os tiver por fazer, o bot faz 1 amigável (contra qualquer clube da liga; 4 boss coins) e envia o analista ao próximo adversário. Nunca antes, para deixar as últimas horas ao dono, e nunca por cima do que ele já fez. Na janela, caixa "Pré-jogo" no resumo da sessão. **Ainda não corrido em real.**

### Alterado
- **Vídeos sem som:** o Firefox dos vídeos corre com o volume a zero; a página continua a ver o vídeo a tocar.
- **Pasta portátil sem consola:** `OSMbot.exe` abre só a janela (no Windows 11 a consola não se escondia e fechá-la fechava o bot). Os comandos passam para `OSMbot-consola.exe` (p. ex. `OSMbot-consola.exe menu`). Um erro grave abre uma caixa e fica em `~/.osmbot/erro.txt`.

## [0.9.1] — 2026-10-08

A janela abre pequena com Abrir · Login · Sair e só cresce para o quadro depois de o jogo carregar. Um treino acabado já não fica por recolher durante quase uma hora.

### Corrigido
- **Treino acabado não recolhido:** se um treino acabava enquanto o bot via vídeos, saía da lista do que o bot espera, e o bot só voltava quando a loja reabrisse, ~45 min depois (visto com o avançado do Real Betis: acabou às 14:11 e às 14:26 o bot marcou a verificação seguinte para dali a 46 min). Agora um treino acabado e por recolher faz o bot voltar logo (~30 s). Se a recolha falhar, espera os 10 min de sempre (D-019).

### Alterado
- **Ecrã inicial pequeno** com o logótipo e os botões **Abrir**, **Login** e **Sair**. **Abrir** mostra um símbolo a rodar ("A carregar o jogo…"), põe o bot a trabalhar e, quando o jogo carrega, a mesma janela cresce para o quadro completo.
- **Sem barra de botões:** Iniciar, Parar e Login ficam no menu **Bot** e no ícone junto ao relógio. O estado ("● A trabalhar desde…") e a próxima verificação ficam na barra de baixo.
- **Avisos e erros** passam para **Ver → Avisos e erros** (com o número entre parênteses), numa janela à parte.
- A linha "Desde o arranque" passa a uma fila de números com legenda ("Desde que o bot foi ligado"): Ligado há, Vídeos loja, Vídeos treino, Vídeos dinheiro, Recolhidos, Postos a treinar, Estádio, Patrocinadores, Recompensas. O ganho de boss coins fica só na Conta.
- Fechar a janela (X) com o bot parado fecha o programa; com o bot a trabalhar, só a esconde.

## [0.9.0] — 2026-10-08

O bot passa a ter uma janela de programa, com ícone junto ao relógio.

### Adicionado
- **Janela do OSMbot** (D-024, PySide6, só Windows por agora): o `OSMbot.exe` (e `osmbot` sem argumentos) abre o quadro numa janela, com a mesma informação da consola. Os clubes aparecem lado a lado (jogo, lista de transferências, dinheiro, patrocinadores, estádio, treinos com barras, cansados). Por baixo ficam a conta (boss coins, loja, diárias, troca de posição, resumo), os avisos e erros, e a próxima verificação na barra de estado. Abre com o bot parado e mostra logo os dados do jogo (só leitura). Tem menu (Bot · Ver · Ajuda) e barra com **Iniciar**, **Parar**, **Login** e **Pasta dos logs**. É redimensionável e usa o tema escuro.
- **Ícone junto ao relógio:** o logótipo com uma bolinha verde (a trabalhar) ou cinzenta (parado). O menu do ícone tem Abrir, Iniciar/Parar e Sair. Fechar a janela (X) só a esconde, e o bot continua. Não há notificações do Windows.
- **Parar sem Ctrl+C:** o bot pára na pausa seguinte e escreve o resumo no registo, como antes.

### Alterado
- O menu da consola passa a abrir-se com `osmbot menu` (ou `OSMbot.exe menu`); os comandos de sempre mantêm-se.
- A versão portátil e o instalador incluem o PySide6, só com as partes que a janela usa (~50 MB): portátil 552 MB, zip 205 MB, instalador 147 MB.

## [0.8.3] — 2026-10-08

O registo vai para o repo sem configurar nada, e os vídeos já não ficam presos atrás da janela de experiência de manager.

### Corrigido
- **Vídeo de treino "não encontrado" (`TimeoutError`):** a janela de experiência de manager ("Won/Lost against manager…") às vezes só aparece depois de o bot verificar se havia janelas abertas, e tapava o botão TRAINING. Agora, se um botão estiver tapado, o bot fecha as janelas da ronda e tenta outra vez. Vale para os botões Shop, Watch ad, TRAINING, "-2h" e para a carteira dos vídeos de dinheiro.

### Alterado
- **A pasta do repo para o registo é encontrada sozinha** (D-023): o bot (a partir do código, portátil ou instalado) procura uma pasta `OSMbot` ao lado da sua pasta, ou na pasta pessoal, em `Documents` ou em `Desktop` (incluindo as do OneDrive). Na primeira vez, copia também o registo antigo desse PC. A opção **Pasta dos logs** sai do menu; fica o comando `osmbot pasta-logs <pasta>` para um repo noutro sítio.

## [0.8.2] — 2026-10-08

Os vídeos de treino deixam de esperar e o registo do bot passa a ir também para o repo.

### Adicionado
- **Registo no repo** (D-022): cada linha do registo vai também para `logs/<nome do PC>/AAAA-MM-DD.log` no repo, para analisar os logs de qualquer máquina depois do commit/push (o bot não mexe no git). Tokens e e-mails nunca entram. No bot instalado escolhe-se a pasta do repo uma vez: menu **Pasta dos logs** (ou `osmbot pasta-logs <pasta>`), que copia também o registo antigo desse PC.

### Alterado
- **Vídeos de treino e de dinheiro já não saltam janelas** (D-021): vêem-se sempre que o jogo deixa, logo na passagem em que ficam disponíveis. Só a loja continua a saltar ao acaso 15% das janelas (as boss coins podem esperar; o tempo de treino não).

## [0.8.1] — 2026-10-08

O bot passa a aguentar sozinho um dia inteiro: já não fica preso no vídeo de treino nem pára à primeira falha.

### Corrigido
- **Vídeo de treino "não encontrado" na fábrica:** depois do "Continue" o jogo mostra o jogo da ronda (botão **Skip**), outro "Continue" e a janela da experiência de manager (fecha com um clique fora). O bot só passava o primeiro ecrã e ficava ali até esgotar o tempo, em todas as tentativas. Agora passa a cadeia toda (também nos vídeos de dinheiro). Ensaio real sem clicar no "-2h": botão encontrado.
- **Sessão:** com vários pedidos e vídeos a correr, o bot podia renovar a sessão com tokens antigos que tinha em memória, ou o Firefox de um vídeo podia gravar tokens mais velhos por cima dos novos. Agora relê a sessão gravada antes de renovar e o browser só grava tokens mais recentes.
- **Início de sessão:** se a recompensa foi reclamada mas não foi possível gastá-la na carteira, o bot volta a tentar nas passagens seguintes (só essa, nunca outros itens).
- **Troca de posição (vídeos acumulados):** o quadro já não mostra "reabre em…" quando o limite não foi atingido.

### Alterado
- **Não pára à primeira falha (D-019):** uma escrita falhada nos treinos volta a ser vista 10 min depois, e o bot só pára ao fim de 3 passagens seguidas com falhas. Sem rede, tenta com pausas cada vez maiores (até 15 min) durante até 6 h. Um tipo de vídeo que falha sempre espera cada vez mais (10, 20, 40, 60 min) sem atrasar os outros.
- **Menos pedidos de missões:** o quadro reaproveita a leitura das missões durante 5 min, em vez de repetir o `POST weeklytrack` depois de cada vídeo ou reclamação.

## [0.8.0] — 2026-10-07

O bot passa a reclamar sozinho as **recompensas diárias**, no modo ativo (D-020), e o quadro e o menu ficam mais completos. Pedidos das recompensas observados com o dono (`inspect-writes`); **as recompensas ainda não foram corridas em real** (primeiro teste: o início de sessão e o prémio de amanhã).

### Adicionado
- **Início de sessão:** reclama quando disponível e gasta a recompensa na carteira certa, como o site faz (energia, boss coins). O saco do dia 21 fica no inventário.
- **Missões:** reclama as 3 diárias quando chegam ao objetivo e depois **o prémio do dia de hoje**, sempre **"guardar"** (fica no inventário; o bot nunca usa itens). No máximo um prémio do dia por dia; nunca o de amanhã.
- **Vídeos acumulados:** reclama a "troca de posição" (10 vídeos) para o inventário.
- Respeita os limites do inventário do jogo; o que o jogo recusar não se repete.
- **Quadro:** duas linhas novas por baixo das Boss coins (`diárias`: início de sessão, missões, prémio do dia, novo dia em…; `extra`: troca de posição com barra 7/10 e quando reabre). O bot acorda quando começa um novo dia e quando os vídeos reabrem. Atualiza logo a seguir a cada reclamação.
- Comando `osmbot recompensas` (`--simular` mostra o plano sem escrever).
- **`inspect-writes` (descoberta) mais seguro e completo:** grava cada pedido em `~/.osmbot/inspect-writes.log` à medida que acontece, mostra valores curtos dos campos (nunca de tokens, palavras-passe, cookies ou e-mails), a hora e também as leituras (GET) de missões/início de sessão/recompensas.

### Alterado
- **Linha das Boss coins:** mostra quando a loja reabre, com uma barra pequena (`loja ██████░░░░ 0h32`; a espera é de 1 h, confirmada). Enquanto há vídeos para ver não mostra nada (o bot vai vendo-os).
- **Quadro sem registo:** só aparecem os erros (a vermelho, durante 30 min). Tudo o resto fica no `bot.log`.
- `tools/build_portable.py` esvazia a pasta do dist em vez de a apagar: um terminal aberto lá dentro já não bloqueia o build.

### Corrigido
- **Vídeo de treino (e de dinheiro) "não encontrado":** depois de uma ronda o jogo mostra o ecrã "Matchday … Continue" por cima do clube, a esconder os menus; o bot não o fechava e dava erro (visto nas capturas em `~/.osmbot/failures`). Agora carrega em "Continue" (como se faz à mão; no máximo 3 vezes) assim que o jogo abre, em todas as tarefas do browser (loja, treino e dinheiro), e outra vez depois de entrar no clube. **Ainda não testado em real.**

## [0.7.1] — 2026-10-07

Acabamento do menu e do quadro da consola.

### Alterado
- **Menu com setas:** escolhe-se com ↑ ↓ e Enter (a opção escolhida fica a verde, com `»`); escrever o número ou Esc continua a funcionar.
- **Barras sempre visíveis, uma linha por jogador:** os treinos mostram a barra de 8 h e a parte que um vídeo encurtou (2 h) aparece a azul. O estádio mostra a barra (18 h) na mesma linha da peça em obras.
- **Primeira linha de cada clube a verde** (nome, classificação e liga); "Lista de Transf. 3/4" a branco, com os números a amarelo só quando há vaga. Estádio: "Treinos", "Campo", "Capacidade".
- **Cores com significado fixo:** verde = feito/bom, amarelo = pede atenção, azul = tempo que falta ou encurtado, cinzento = etiquetas e barras vazias, vermelho = erros.
- **Boss coins:** `Boss coins 2515  +18` (o ganho desde o arranque a verde). Saiu a linha dos vídeos com vistos; o resumo fica numa linha com os vídeos.
- **Mais instantâneo:** o quadro volta a ler o jogo logo a seguir a recolher/pôr a treinar, a subir o estádio, a assinar patrocinadores e a cada vídeo de dinheiro; um vídeo de treino atualiza logo a hora do treino.
- **Janela pequena:** o quadro encurta o registo e as linhas em branco, mas mantém as barras. A largura ajusta-se à janela (até 100 colunas).
- Aviso no topo: "Para parar: Ctrl+C".

### Corrigido
- **Ctrl+C não parava o bot** quando se clicava na janela do Windows: a consola entrava em modo "Selecionar" (QuickEdit), congelava o bot e o Ctrl+C só copiava. Esse modo fica desligado enquanto o quadro corre.

## [0.7.0] — 2026-10-07

Menu e quadro da consola redesenhados.

### Alterado
- **Menu** só com Iniciar, Login e Sair, centrado e com arte; o resto fica como comandos.
- **Quadro:** sem a linha "A seguir"; "Lista de transferências"; estádio com visto verde e barra (o visto é √, a fonte da consola não tem ✓); patrocinadores "n/4 escolhidos"; dinheiro em M a partir de 1000 k; cansados numa linha; barra da loja; resumo com "salto" e horas encurtadas; boss coins atualizam logo após cada vídeo.

### Corrigido
- Variável do estádio que sobrescrevia o nível de compactação do quadro.

## [0.6.1] — 2026-10-07

Correção do quadro da consola, que com a informação nova da 0.6.0 ficava mais alto do que a janela. A 0.6.0 não chegou a ser lançada como Release: o Release é esta versão e inclui tudo o que a 0.6.0 trouxe.

### Corrigido
- **Quadro da consola a empilhar cópias de si próprio:** com a informação nova o quadro ficou mais alto do que a janela, e cada redesenho deslizava o ecrã e deixava milhares de linhas no histórico. Agora o quadro encurta-se sozinho até caber na janela (avisos de condição numa linha, treinos numa linha, sem linhas em branco), usa o seu próprio ecrã (sem histórico) e escreve por cima de si próprio.

## [0.6.0] — 2026-10-07

O bot passa a **gerir o clube além dos treinos**: estádio, patrocinadores e vídeos de dinheiro, com avisos de condição física e um quadro de consola mais completo. Tudo o que é novo foi escrito com os pedidos observados com o dono, mas **ainda não foi corrido em real** (o dono testa a seguir).

### Adicionado
- **Vídeos de dinheiro** (3 por dia) no modo ativo: o bot abre o clube, a barra do dinheiro e o cartão "Free rewards" seguinte, no clube com **mais poupança** (a recompensa é uma percentagem dela). Mesmas regras dos outros vídeos (limite do jogo, janelas saltadas, pausas). O quadro mostra "dinheiro" e o bot acorda quando os cartões reabrem. Não foi testado em real.

- **Estádio automático** (`osmbot estadio`, e no modo ativo): quando o clube está livre, começa a melhoria seguinte (campo de treinos, campo, capacidade; todos os clubes). Sem dinheiro nos fundos, traz a poupança, tenta e volta a depositar o que sobra; sem dinheiro nem assim, não faz nada e só tenta de novo quando o dinheiro total sobe. Acorda quando a melhoria acaba. Não testado em real.
- **Quadro com mais informação e cor:** por clube, dinheiro (fundos e poupança), estádio (nível de cada parte, a que está a melhorar e o tempo que falta) e patrocinadores (espaços e receita por ronda); "estádio acaba" em "A seguir"; cores para valores, avisos e erros do registo.
- **Aviso de condição física:** titulares (onze) com a condição a amarelo (abaixo de 80%) aparecem no quadro (`⚠ nome posição cond. N%`) e no registo, uma vez por jogador até recuperar. Só avisa; não troca ninguém.
- **Patrocinadores automáticos** (`osmbot patrocinadores`, e no modo ativo): cada espaço livre recebe a proposta que paga mais por ronda (empate: contrato mais curto; pode repetir-se; se o jogo recusar, usa a seguinte). Não testado em real.
- **Vídeos nunca se desligam**: falham, registam e tentam de novo (10 min); só param quando o jogo diz que não há mais. Captura de ecrã em `~/.osmbot/failures/` quando um vídeo falha. Janelas saltadas: 15%.

### Alterado
- **Todos os textos da interface reescritos** (menu, quadro, registo, comandos): curtos e diretos, com acentos, sem frases de assistente. Ex.: `Loja: janela saltada`, `Treino: vídeo 2 (Clube A, GR)`, `! Clube B: 1 slot(s) de venda livre(s) (3/4)`.

## [0.5.0] — 2026-10-06

O bot passa a **trabalhar sozinho**: recolhe e treina, vê vídeos (loja e treino), avisa de slots de venda livres, tudo num quadro de consola em tempo real. Distribuição para Windows (pasta portátil e instalador). **Testado em real no Windows**; o Mac continua pelo ambiente de desenvolvimento.

### Adicionado
- **Modo ativo** (`osmbot ativo`, D-014): ciclo que recolhe e treina quando os treinos acabam. Acorda no mais próximo de: fim do próximo treino, reposição dos vídeos da loja, reposição dos vídeos de treino (máx. 30 min; mín. 30 s; +5–60 s aleatórios), por isso acompanha treinos curtos de eventos sem configuração. Pára e avisa à primeira falha de escrita, sessão perdida ou 3 erros de rede seguidos. `--simular` faz uma passagem sem escrever.
- **Anúncios** (`src/osmbot/game/ads.py`, D-012), num Firefox **sem janela**, só quando o limite do jogo está aberto, saltando ~35% das janelas e com pausas de 20–75 s. Nunca chama `videos/watched`: é a própria página que o faz, como quando o dono vê o vídeo.
  - **Loja** (1 boss coin por vídeo): até 9 seguidos.
  - **Treino (−2h):** cada vídeo vai para a sessão com **mais tempo em falta** (entre os clubes), para os treinos acabarem por volta da mesma hora; ignora sessões com menos de 2h; clica sempre em "- 2h", nunca em "Train instantly" (custa boss coins); confirma que o tempo baixou.
  - Se falharem 2 vezes seguidas, desligam-se nessa execução e os treinos continuam. `--sem-anuncios` desliga-os.
- **Aviso de slots de venda livres** (`osmbot slots`, só leitura, e verificação a cada despertar do modo ativo): avisa na consola e no registo quando passa a haver mais slots livres do que antes. O limite vem do jogo (`MaxPlayersOnTransferlist`).
- **Quadro de consola** (D-015): ecrã fixo que se redesenha de segundo a segundo, com estado, contagem decrescente, os clubes com os treinos e barras de progresso, boss coins, estado dos anúncios, aviso de slot livre, resumo desde o arranque (saldo, vídeos, treinos) e as últimas linhas do registo. Só aparece num terminal; `--sem-quadro` (ou saída redirecionada) dá linhas simples.
- **Menu na consola:** `osmbot` sem argumentos abre um menu (1 iniciar o bot, 2 sem anúncios, 3 estado, 4 ensaio, 5 login, 0 sair). Os comandos diretos continuam.
- **Registo** em `~/.osmbot/bot.log` e resumo ao parar.
- **Distribuição para Windows** (D-016), com `python tools/build_portable.py [--zip] [--installer]`:
  - **Pasta portátil** (`OSMbot.exe` na raiz: um `python.exe` oficial renomeado que abre o menu; ~500 MB, .zip ~180 MB) com Python embutido, dependências e o Firefox do Playwright.
  - **Instalador `OSMbot-Setup.exe`** (Inno Setup; ~130 MB): assistente em português, instala por utilizador sem administrador, atalhos com ícone, desinstalador; não toca na sessão.
  - **Ícone original** (`tools/make_icon.py`); `--icone` para uma cópia pessoal.
- 38 testes novos; **97 no total**. Os testes ficam isolados do jogo real, da sessão e do registo (`tests/conftest.py`).

### Alterado
- `recolher` e `treinar` escrevem por omissão; `--simular` mostra o plano sem escrever (`--confirmar` fica como alias sem efeito).
- Autonomia do Claude por níveis (D-014): leitura livre; recolher/treinar autónomos com o bot ativo; escritas novas pedem OK.
- A saída do Windows passa a UTF-8.
- **Documentação** em termos genéricos: clubes, ligas, jogadores e nomes de utilizador de terceiros substituídos em `docs/` e `tests/`, para o repo poder ser público.

### Corrigido
- O quadro ficava parado enquanto o bot trabalhava (o desenho ia para a saída redirecionada para o registo e sujava-o com códigos de ecrã).
- Os vídeos eram contados só no fim da série (parar a meio perdia a contagem): contam-se no momento em que são vistos.

### Descoberto (ver `docs/DISCOVERY.md`)
- Fluxo dos vídeos: `start` → anúncio → `watched` → recolha, com `actionId` `BusinessClub` (loja), `TrainingTimer` (treino) e `Multistep1–3` (dinheiro). O vídeo da loja e o de treino funcionam num Firefox controlado, também sem janela.
- Limite de slots de venda em `gamesettings`; limites dos vídeos em `user/caps/actions/{actionId}/0`.
- Página de treino: colunas por treinador, botões "- 2h" e "Train instantly".

### Por fazer
- Os 3 vídeos de dinheiro diários; transferências automáticas; tolerância a falhas por concorrência com o dono; histórico de estatísticas entre máquinas; teste no PC da empresa.

## [0.4.0] — 2026-10-04

Primeira automação com escrita na conta: recolher treinos e pôr a treinar. **Testado em real no Mac** (2 clubes, 8 treinos, tudo 200).

### Adicionado
- `osmbot recolher`: recolhe os treinos prontos. Só escreve com `--confirmar`; sem isso mostra o que faria.
- `osmbot treinar`: põe a treinar os slots livres pela política do dono (THEORY §5): melhor da posição, sem lesionados, sem listados para venda, sem 30+ nos jogadores de campo. Também só escreve com `--confirmar`. `--max N` limita as ações (para primeiros testes).
- `osmbot treinos` (só leitura): sessões de treino por clube (prontas / faltam) e próximo jogo.
- `osmbot inspect-writes`: observa os pedidos de escrita do site (nomes de campos, nunca valores).
- `probe` aceita `{L}`/`{T}` e `--slot`.
- Cliente: `put`/`post` além de `get`; repete os cabeçalhos do site nas escritas.
- 8 testes novos; 59 no total.

### Alterado
- Política de treino: **guarda-redes treinam sempre o melhor, independentemente da idade** (decisão do dono; `THEORY.md` §5).

### Corrigido
- `Player.from_api`: lesionado passa a ser `unavailable > 0` (o `injuryId` não é fiável).
- A renovação sem browser falhava (400): o jogo exige o cabeçalho `AppVersion`. O bot copia agora os cabeçalhos do pedido real do site e avisa quando a versão fica desatualizada.

### Descoberto (ver `docs/DISCOVERY.md`)
- Pedidos de *claim* e de *start* de treino; `trainer` = posição do jogador; `timerGameSettingId` = definição `TrainingSession` (8h), confirmado.
- Códigos de `players` (posição, `lineup`, `unavailable` = jogos de ausência); estrutura de `timers`, `trainingsessions` e `transferplayers`.

## [0.3.0] — 2026-10-03

Sessão persistente e primeiro cliente sem browser (só leitura).

### Adicionado
- Sessão guardada em `~/.osmbot/session.json` (cookies, 0600, fora do repo), restaurada no arranque: o login deixa de se repetir. Funciona no Mac; Windows por testar.
- `src/osmbot/game/client.py`: cliente HTTP sem browser (só GET) que renova o `access_token` sozinho pelo `tokenRefresh` e guarda os tokens novos. Os códigos OAuth do cliente são apanhados do pedido do próprio site para `~/.osmbot/client.json` (0600, nunca versionados).
- `osmbot status`: clubes ativos, ranking, orçamento e boss coins.
- `osmbot probe <caminho>`: GET de leitura que mostra só a estrutura da resposta (nomes e tipos, nunca valores).
- Comandos de descoberta: `inspect-session`, `token-info`, `inspect-network`.
- Dependência `certifi` (o Python do Homebrew no Mac não traz certificados).
- 7 testes novos (cliente e status); 51 no total.

### Corrigido
- O "login funciona" de 0.2.0 não guardava a sessão: os tokens do OSM são cookies de sessão e o Firefox apagava-os ao fechar. Perfil persistente abandonado.

### Descoberto (ver `docs/DISCOVERY.md`)
- `access_token` dura 20 min; `refresh_token` 7 dias com prazo deslizante; formato do `tokenRefresh` (OAuth2); autenticação por `Authorization: Bearer` confirmada.

## [0.2.0] — 2026-09-28

Primeiro contacto real com o jogo: login confirmado a funcionar.

### Decidido
- D-013 encerrada: dono deu OK explícito (regra 5) para contacto real com o jogo — login e leitura, para já.
- D-004 emendada: os testes começam já na **conta principal**, não numa conta secundária como estava previsto; fica registado que isto expõe a conta principal diretamente ao risco de ban (sem isolamento de "conta descartável").

### Adicionado
- `osmbot login`: abre uma janela real de Firefox (Playwright, perfil persistente guardado fora do repo em `~/.osmbot/firefox-profile`) para um login manual único; a sessão fica guardada e é reutilizada sozinha depois — sem copiar cookies nem guardar password. **Confirmado pelo dono a funcionar.**
- `osmbot dashboard`: abre a sessão guardada na área do clube, passo de descoberta antes de qualquer extração de dados.
- `pyproject.toml`: dependência de runtime `playwright` e entry point `osmbot`.

### Corrigido
- `choose_formation`: `similar_margin` passa a ter valor por omissão **2** (regra do dono: dentro de ±2 pontos ainda considera 4-3-3), deixando de ser obrigatório.

### Notas técnicas
- Login foi tentado primeiro em Chromium (Playwright); o popup de login do Facebook (única via de login desta conta) bloqueia o build "Chrome for Testing", mesmo com login manual por uma pessoa real. Resolvido trocando para **Firefox** (também gerido pelo Playwright, sem instalar nada como programa no Windows).

## [0.1.0] — 2026-09-27

Âmbito e postura de risco definidos. **Continua sem nenhum acesso ao jogo.**

### Decidido
- Alcance (D-002): automação até **A3** (treinos, transferências) já, e **A4** (anúncios) também aceite.
- Postura de risco (D-004): risco de ban aceite conscientemente pelo dono; testes começam em conta secundária.
- Anúncios (D-012): sem servidor dedicado — corre nas máquinas do dono conforme ligadas, sempre a respeitar os limites do jogo, sem horário fixo.
- Interface (D-006): CLI fina sobre a biblioteca existente, com arranque automático por máquina.
- Licença (D-007): nenhuma (todos os direitos reservados); disclaimer de risco reforçado no `README.md`.

### Investigado
- `docs/DISCOVERY.md`: deteção e histórico de bans no OSM (device ban; precedente de junho de 2026 sobre exceder limites via bug — não sobre automatizar dentro deles).

## [0.0.1] — 2026-09-27

Primeira versão: **documentação e lógica pura. Não há nenhum acesso ao jogo.**

### Adicionado
- Documentação de contexto: `CLAUDE.md`, `README.md` e `docs/` (`PROJECT_BRIEF`, `DISCOVERY`, `PRIOR_ART`, `OPTIONS`, `DECISIONS`, `RISKS_AND_COMPLIANCE`, `GLOSSARY`, `WORKLOG`).
- `docs/THEORY.md`: a metodologia de jogo do dono (tática, especialistas, treinos, transferências, estádio, patrocinadores, vídeos, poupança).
- Projeto Python (`pyproject.toml`, layout `src/`) com lógica pura, sem I/O:
  - `osmbot.models`: `Player`, `Position`.
  - `osmbot.theory.tactics`: escolha de formação, sliders, desarme.
  - `osmbot.theory.specialists`: capitão, penáltis, livres, cantos.
  - `osmbot.training.policy`: quem treinar em cada slot.
- 44 testes (pytest) com dados sintéticos.
- `.gitignore` que exclui credenciais, sessões, HARs e dados recolhidos.
