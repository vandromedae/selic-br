# Juros e Dívida pública — Brasil (2002–2026)

Análise de dados sobre **quem paga, quem recebe e o que acontece** com o
dispêndio de juros da dívida pública federal brasileira — construída
exclusivamente com **fontes públicas verificáveis**, e uma proposta de
ferramenta web de transparência sobre os rendimentos da dívida.

> **Princípio do projeto:** separar rigorosamente (i) o que os **dados**
> mostram, de (ii) **posições e documentos** (atas, manifestos, declarações).
> Nenhum notebook afirma intenção ou nomeia beneficiários individuais — as
> atas do Copom registram a decisão do Comitê, **sem votos nominais**;
> discursos de diretores têm autor assinado, mas falar de um tema não é
> votar por ele (ver `notebooks/06_documentos.ipynb` e `07_discursos.ipynb`).
> *Revisão em 8/11/2026: recorte aprovado; a leitura "falar !=
> defender" está mantida **com revisão mais detalhada marcada para depois**.*

---

## Perguntas e respostas resumidas (com evidência dos notebooks)

### P1 — Os juros altos se justificam? (`notebooks/01_juros_se_justificam.ipynb`)
- A Selic acompanha a inflação **esperada** (Focus), não a realizada — a direção
  do ciclo não é arbitrária. O que é excepcional é a **magnitude**: juro real
  ex ante de 2024–2026 em **média de ~8,8 p.p.** (6,9 em 2024 → 9,9 em 2026)
  — média que desde 2002 só havia sido alcançada em 2002–06, quando a inflação
  caía de dois dígitos. Hoje coexiste com
  IPCA de ~4,6% — **acima do teto** da faixa de tolerância (meta de 3% desde
  2025, com teto de 4,5%). Não é a primeira vez: com as metas efetivas de cada
  ano, o IPCA furou o teto em **2015, 2021, 2022 e 2024** (e em 2026, ainda
  incompleto); ficou dentro em 2012–14, 2016, 2018–20, 2023 e 2025, e abaixo
  do piso em 2017.
- A regra de Taylor simples (meta variável: 4,5% até 2024, 3,0% desde 2025)
  pediria ~8,2–8,8% a.a. para Focus ~5%. O **desvio médio 2024–26 (~6,0 p.p.)
  é o maior entre as janelas comparadas** (2003–14:
  4,9; 2022–23: 5,2 p.p.), mas **não é recorde histórico**: a MM36 chegou a
  9,9 p.p. em fev/2006. O desvio é sensível à premissa de juro neutro (r*):
  ~6,0 p.p. com r*=2,5, ~4,5 com r*=4 e ~3,5 com r*=5 — a entrevista
  verificada de Kanczuk discute r* de 8% (ele), 5% (BC) e 6% (consenso).
- Atividade (IBC-Br +2–3%) e desemprego em mínimo (5,2–5,3%) não explicam o
  patamar. **Conclusão verificável:** o juro atual é inflação esperada **+
  resíduo sobre a regra de Taylor simples com r\* = 2,5%** — **+7,2 p.p.
  nos 9 meses de 12/2024–08/2026 com condições pré-registradas** (Teste A;
  +5,7 com r\* = 4%, +4,7 com r\* = 5%, some em r\* ≈ 8,5%). Chamar esse
  resíduo de "prêmio institucional adicional" é **interpretação, não
  dado**; defender que o nível "está justificado" é posição, não dado.
  Que houve escolha não demonstra intenção (Teste D — sem documento).
- **O Focus como oráculo é fraco:** contra o realizado, o erro absoluto médio
  da expectativa de 12 meses é **1,9 p.p.** em 95 trimestres, e os erros
  grandes vêm nos pontos de virada. Na série de 12 meses, o 1º tri/2021
  esperava 4,0% e o realizado 12 meses depois foi 11,3% (+7,3 p.p.); na
  projeção anual, jan/2021 trazia IPCA de 3,3% e Selic de 3,3% para 2021,
  contra 10,1% e 9,25% realizados. No ciclo atual o erro de inflação encolheu
  (média anual −1,1 a +1,1 p.p. em 2022–25), mas o **PIB foi subestimado**
  (2022: 0,3% projetado vs 3,0% realizado; 2023: 0,8 vs 3,2; 2024: 1,6 vs 3,4)
  e a **dívida bruta surpreendeu para baixo** (2021: 92,1% do PIB projetado vs
  77,3% realizado) — o "enxugando gelo" não aparece como dívida explodindo no
  realizado, e sim como transferência (~R$ 1 tri/ano de juros). Expectativas
  de 13/11/2026: Selic 12,8% e IPCA 5,0% para 2027 → **juro real esperado
  ~7,8% e i−g ~6,8 p.p.**

### P2 — Quem são os beneficiários? (`notebooks/02_beneficiarios.ipynb`)
- Orientado ao grupo detentor (Anexo 2.7 do RMD, desde 2007): o
  **sistema financeiro** (Instituições Financeiras + Fundos + Seguradoras)
  detém **57,5% do estoque** (set/2026) e é o maior beneficiário estimado do
  fluxo de juros; Previdência ~22,4%; Não-residentes ~9,6%; Tesouro Direto
  (pessoas físicas) ~3,1%.

- **Aproximação do fluxo por detentor:** participação no estoque em dezembro ×
  **juros apropriados da DPF** no ano (RMD 2.9, conta I.2) — não é dado
  oficial; é a melhor aproximação possível com dados públicos, válida para
  tamanho relativo. O SGS 4616 (juros do setor público consolidado, R$ 1,01 tri
  em 2025) não é usado porque inclui estados, estatais e BCB, enquanto o
  estoque do RMD 2.7 é só a DPMFi federal.

- **Lacuna explícita:** o **cotista final** do fundo e a **carteira detalhada**
  dos fundos com dispensa de divulgação não são públicos — o Requerimento
  696/2019 da Câmara, que pedia a lista de credores ao STN, foi **negado por
  sigilo bancário**. O nível institucional é parcialmente visível: a CVM nomeia
  os fundos que divulgam carteira, a PREVIC nomeia o patrocínio das EFPCs e a
  CVM agrega os não-residentes por país.

#### Nome aos bois — o que as fontes nomeiam (Camadas 1 e 2)

O agrupamento do RMD foi decomposto em três níveis. As checagens são de
**consistência interna**, não validações independentes (as duas pontas vêm da
mesma família de dados do RMD):

- **por título** (RMD 2.8): a **previdência** carrega as NTN-B/NTN-C
  (47% do título de inflação; R$ 774 bi no sistema fechado — a PREVIC
  descreve a estratégia como *imunização de longo prazo*); **bancos e fundos**
  carregam as LFTs (69% — a rolagem indexada à Selic); **estrangeiros**
  carregam as pré-fixadas (26% das LTN, 40% das NTN-F). A estimativa de juros
  por título dá R$ 886 bi em 2025, contra R$ 880 bi de juros apropriados da
  DPF (RMD 2.9, I.2) — diferença de 0,7%, dentro da mesma família de dados.
- **por instituição** (CVM CDA de 11/2026, **administradora oficial do
  registro CVM** — medida aprovada em 17/12/2026): os **cinco grandes
  bancos administram 76,0%** do que os fundos detêm em títulos públicos —
  **BB 34,1%** (R$ 1.094 bi), Caixa **15,9%** (R$ 512 bi), Itaú **14,0%**
  (R$ 449 bi), Bradesco **7,5%** (R$ 240 bi) e Santander **4,5%** (R$ 143
  bi). Os maiores fundos são veículos dos bancos e de previdência aberta
  (BRASILPREV TOP TPF, R$ 278 bi, é o maior — administrado pela BB Gestão,
  pois a **BrasilPrev é marca do Banco do Brasil**). *Medida anterior por
  nome no fundo ("seis grupos = 67,3%; cinco bancos = 56,0%") subestimava
  a concentração (fundos sem a marca no nome ficavam de fora) e separava a
  BrasilPrev do BB — trocada com aprovação explícita em 17/12/2026;
  método e comparação em `RELATORIO.md` §Concentração.*
- **por país** (CVM, carteira dos não-residentes, dez/2024): EUA (R$ 196 bi) e
  Reino Unido (R$ 137 bi) — mais da metade dos R$ 607 bi em títulos federais.

**O achado central:** em 2025, a DPF apropriou **R$ 880 bi em juros** (RMD 2.9,
I.2) — cerca de **R$ 773 bi em juros reais**, descontada a correção monetária
estimada dos títulos indexados (ver P3); é cerca de 3 vezes o que a economia
cresceu no ano (o PIB real cresceu R$ 269 bi). No acumulado 2012–25, os juros
apropriados somam **R$ 5,98 trilhões — 5,4% de tudo que o país produziu** no
período. Quem detém títulos públicos tem um ativo que paga prêmio real acima do
crescimento da economia, sem risco de crédito: **há beneficiários identificáveis
e medidos** (bancos, fundos de pensão, gestoras, investidores estrangeiros), e a
detenção é concentrada: só IF + Fundos + Previdência somam **76,1%** do estoque
em out/2026; 30 **classes** de fundos detêm R$ 2,89 tri (20,1% do PL de todos os
fundos).

**A segunda frente — o spread do crédito livre** (SGS
20740/20786/20809/20542/20570): o sistema financeiro remunera o capital pelos
dois lados. O spread do crédito livre rende **~R$ 1,49 tri/ano de receita
bruta** (PF: R$ 1,25 tri) — contra os **~R$ 503 bi em juros da dívida que cabem
ao sistema financeiro** (IF + fundos + seguradoras; o total pago a todos os
detentores é R$ 880 bi). As bases das séries são distintas (a taxa média é das
novas operações; o spread do BCB é contra o custo de captação, não a Selic) e o
spread é **bruto** — risco, operação e tributos dentro; o funding bancário é
mais barato que a Selic, então "margem sobre a Selic" não é receita de ninguém,
e a inadimplência (estoque em atraso) não é o custo de perda do ano (a despesa
de provisão, não coletada). O que se afirma: **a segunda porta de receita do
sistema financeiro é cerca de três vezes a primeira**, e é paga pelos tomadores
de crédito — o elo entre quem recebe (P2) e o i > g (P4).

**Onde a luz para:** R$ 728 bi em títulos públicos (**18,5%** do total
divulgado + confidencial; **22,7%** do que é divulgado) estão em **carteiras
confidenciais** — 10.353 classes de fundos com dispensa de divulgação
(exclusivos, cotistas restritos). É onde a identificação pública termina: a lei
protege o nome. O nome do fundo e o CNPJ são públicos; o cotista final e a
carteira detalhada dos fundos com dispensa não são. O que se afirma é o nível
institucional, e o artigo deve declarar o resto como o que é: sigilo.

### P3 — Os juros amortizam a dívida? (`notebooks/03_juros_amortizam.ipynb`)
- Identidade dos fatores de variação da DPF (Anexo 2.9): `variação do estoque =
  emissão líquida + juros apropriados` — em 2025, R$ 439 bi + R$ 880 bi =
  R$ 1.319 bi. Os resgates **já incluem os juros pagos** (notas 6 e 7 do
  anexo), então **os juros não amortizam a dívida; são a dívida nova**: 67% do
  aumento de 2025 e 88% do acumulado 2012–25 (R$ 5.977 bi dos R$ 6.769 bi)
  foram juros apropriados. **Nominalidade**: o anexo 2.9 não separa a correção
  monetária dos títulos indexados a preços — estimada em ~R$ 107 bi em 2025
  (12% do total, participação de índice de preços × IPCA); os juros *reais*
  do ano seriam ~R$ 773 bi (≈59% do aumento, mais ~8% de correção monetária).
- As emissões anuais giram de 1,9 a 3,8× o juro apropriado (2,2× em 2025) e
  equivalem, em média, a 1,05× os resgates — a máquina de rolagem é muito
  maior que a dívida nova líquida.
- O déficit nominal é dominado por juros; o resultado primário é quase neutro
  na maior parte da série.

### P4 — Os juros geram capital produtivo? (`notebooks/04_banqueiros_capital.ipynb`)
- (a) Rendimento concentrado: setor financeiro ~metade do estoque e do fluxo
  estimado de juros.
- (b) **i > g quase sempre desde 2012** (exceção: choque inflacionário de
  2021–22) e **r > g em termos reais desde 2022** — a dívida se auto-alimenta
  e o capital migra do crédito/investimento para o título soberano sem risco.
- Não há, nos dados públicos de fluxo, **nenhum caminho pelo qual o dispêndio
  de juros se converta em investimento produtivo**: é rolagem (P3) +
  transferência a detentores (P2).

### P5 — O aumento foi proposital? (`notebooks/05_proposital.ipynb`)
- O que os dados permitem: a régua de juro real **alternou de forma dramática
  e reversível** entre mandatos — 9,6% (Lula 1–2) → 4,9% (Dilma/Temer) →
  2,1% (2019–22) → 8,7% (Lula 3). Um país que praticou 2% real em 2021
  praticou 9% em 2025 **sem mudança na estrutura produtiva**: o patamar é
  *escolha de política*, não fatalidade técnica.
- **As médias por mandato escondem os ciclos** (o gráfico 05 agora mostra a
  trajetória mensal): Dilma/Temer foi de 1,4% (jan/13) a 9,2% (out/16, com
  Selic em 14,25%) e só depois caiu; Bolsonaro foi de −2,3% (mar/21) a 8,9%
  (set/22). O aperto atual começou em **março de 2021** e já estava no
  patamar de hoje em **dez/2022 (8,4%)** — a troca de nível não coincide
  com a troca de mandato. O que os dados sustentam é **variação com margem
  para outra escolha** (Teste A: resíduo +7,2 p.p. contra a régua com
  r\* = 2,5% quando as condições davam margem); a **intenção** por trás da
  escolha **não é afirmada** — exige documento direto e não há nenhum
  (Teste D).
- Dispêndio nominal do setor público consolidado cresceu ~8,9× entre 2002 e
  2025 (R$ 113 bi → R$ 1,01 tri; SGS 4616), mas o PIB nominal cresceu ~8,6× no
  mesmo período: em % do PIB os juros
  foram de 7,6% (2002) a 7,9% (2025) — quase estáveis. Os saltos de % do PIB
  são de 2015 e 2024 (2016 e 2025 recuaram), ambos com desvio
  acima da regra de Taylor.
- Swaps: hedge cambial com resultado volátil — custo em 8 dos 18 anos
  (2008–25), com perdas concentradas em anos de forte depreciação (2015:
  −R$ 90 bi; 2020: −41; 2024: −116) e ganho quando o real aprecia (2025:
  +106). O **líquido do período é ganho de R$ 51 bi** (+60 bi em 2015–25) —
  não um "imposto cambial" recorrente na conta de juros.
- **Não afirmamos intenção aqui**: isso exige documentos (atas, manifestos,
  ofícios) — ver a fase de documentos abaixo.

---

## Renda, salários e investimento (`notebooks/08_renda_salarios.ipynb`)

**O que o notebook faz:** fecha com dados a lacuna de *emprego, renda e
investimento* do artigo (PNAD Contínua, salário mínimo, FBCF/PIB).

**Achados principais:**
- **Renda (PNAD, desde 2012):** rendimento médio real bateu recorde em
  **2025 (R$ 3.560)**, +17,4% sobre o fundo de 2022 (R$ 3.032) e +8,5% sobre
  o pico de 2014 (R$ 3.280) — mas só superou 2014 em **2024**. O nominal
  subiu +140% (2012–25) e a inflação comeu a maior parte. **Duas fases,
  não uma**: alta até 2014 → erosão até 2022 → recuperação 2023–25 —
  *parcialmente confirma* e *parcialmente contrapõe* a expectativa de
  "salário sem ganho real".
- **Massa × média:** massa real +36% (2012–25) contra +15,5% da média — a
  diferença é ocupação: pessoas com rendimento de trabalho de **~86 mi
  (2012) para ~102 mi (2025)** (83 mi em 2020).
- **Salário mínimo:** R$ 180 (jan/02) → R$ 1.621 (jan/26) = **9,0× nominal**;
  deflacionado pelo INPC, **2,1×** em poder de compra; +8% reais desde 2019.
- **Preços:** IPCA e INPC acumulam quase igual desde 2002 (422 × 426), com
  INPC **acima** em 2015–16 e 2019–22 e **abaixo** em 2017–18 e 2023–26.
- **Investimento:** FBCF em volume chegou a **176 em 2014** (2002=100) e
  estava em **168 em 2025** — 11 anos sem recuperar o patamar (PIB: 151 →
  166); variação anual média da FBCF **−6,0% em 2013–16**, +2,2% em 2017–19,
  +2,4% em 2023–25. O juro real ex ante no overlay é **factual, sem
  causalidade**.

**Limites declarados:** PNAD começa em 2012; 2026 incompleto (2º tri); a
série *trimestral* de rendimento tem lacuna 2020Q2–2022Q1 (coleta suspensa
na pandemia) e deflação com base própria, por isso o gráfico usa só a
anual; "ocupadas" da massa é implícito (massa ÷ média), não a série
oficial. **Produtividade (EC1034) fica para a 2ª iteração** — produtividade
contábil não é renda, e o 3º ponto do artigo só fecha depois dela.

---

## Inflação e trabalho — as justificativas do BC (`notebooks/09_justificativas.ipynb`)

**O que o notebook faz:** testa com dados as justificativas usadas para
sustentar o juro alto — inflação acima da meta, mercado de trabalho aquecido,
salário acima da produtividade, expectativas desancoradas e choques de
oferta. **Não estima causalidade**: a Phillips é associação condicional; a
decomposição é contábil; o juro alto não é tratado como causa única.

**Achados principais:**
- **Metas efetivas, não a meta fixa de 4,5%:** o IPCA furou o teto em
  **2015, 2021, 2022, 2024** e em **2026** (parcial); ficou dentro em
  2012–14, 2016, 2018–20, 2023 e 2025; e ficou **abaixo do piso em 2017**.
  Desde 2021, **3 dos 5 anos fechados** ficaram acima do teto — o juro alto
  não entregou a meta.
- **Composição do IPCA:** em 2021, transportes (4,61 p.p.) e habitação
  (2,11 p.p.) dominam; em 2022, alimentação (2,54) e saúde (1,48); em 2024,
  alimentação (1,66) e saúde (0,82); em 2026, alimentação (1,23) e saúde
  (0,74). O proxy de serviços (grupos 6–9) responde por **11,5%** do IPCA em
  2021 e **39–46%** em 2022–26 — não é o motor principal em 2021.
- **Phillips:** no IPCA cheio, o coeficiente do desemprego é **−0,05**
  (p=0,73) em 2012–26 e **+0,53** (p=0,01) em 2021–26; para serviços,
  **−0,50** (p=0,001) e **−0,31** (p=0,001) com controles. O sinal previsto
  aparece em serviços, não no IPCA cheio; é correlação, não causalidade.
- **Salário × produtividade:** **+15,5% vs +0,6%** entre 2012 e 2025 (razão
  1,15); ULC positiva em 2023–25 (+5,3, +3,1, +5,2 p.p.). Procede em parte:
  o salário real caiu **8,4%** entre 2020 e 2022 e a produtividade é por
  trabalhador, não por hora.
- **Mercado de trabalho:** desemprego **5,2%**, ocupação **59,0%** (recorde),
  informalidade **37,5%** (abaixo de 39,9% em 2012–19), mas participação
  **62,2%** (abaixo de 62,8%). Aperto real, mas parte vem de menor oferta de
  trabalho — e não se traduz automaticamente em IPCA cheio.
- **Expectativas:** o Focus 12m médio **caiu** de 5,24% (2012–19) para 4,63%
  (2021–26), mas a meta média caiu de 4,47% para 3,25%: o **gap à meta subiu
  de 0,77 para 1,38 p.p.** e a fração de meses acima do teto **triplicou**
  (11,5% → 39,4%). Em 2021–26, a expectativa ficou acima da meta em vigor em
  **98,6%** dos meses.
- **Atas:** 280 (05/08/26) e 281 (16/09/26) dizem "mercado de trabalho
  aquecido"; a 282 (04/11/26) lista **quatro choques de oferta** (petróleo,
  El Niño, fim da escala 6X1, câmbio) e fala em "expectativas desancoradas",
  sem repetir "aquecido".

**Limites:** produtividade por trabalhador (não por hora); proxy de serviços
(grupos 6–9) distinto da série oficial SGS 10844; decomposição aproximada
(resíduo ≤ 0,36 p.p.); Focus é expectativa de mercado, não medida de
credibilidade; 2026 incompleto (IPCA até out, PNAD até o 3º tri). Onde a
série não permite separar os mecanismos, a leitura é **"não verificável"**,
não "falsa".

---

## Fase de documentos — índice das atas do Copom (`notebooks/06_documentos.ipynb`)

**Corpus:** **48 atas públicas da 236ª (20/1/2021) à 283ª (8–9/12/2026)**
(PDFs do BCB, 820 mil caracteres extraídos com `pypdf` — a 282ª entrou em
11/11/2026 e a 283ª em 16/12/2026, ao rerodar o extrator). Decisão da 283ª:
**manutenção da Selic em 13,75% a.a.**

**O que o índice faz:** inventário de **1.153 trechos citáveis** por tema
(regex → frase ± contexto, com nº da ata e data) — `dados/processado/
copom_trechos.parquet`, regenerável com
`PYTHONPATH=. python -m src.processa.atas_copom`.

**Achados principais (argumentos escritos, não intenção):**
- **2021–22 (aperto 2,00% → 13,75%):** dominam câmbio, mercado financeiro e
  surpresa inflacionária — reação a choques e desancoragem;
- **2023–25:** *risco fiscal* sobe de 21 → 28 frases/ano e *credibilidade*
  de 1 → 44; no topo de 15% (ata 271, 18/6/2025): "a desancoragem das
  expectativas é um fator de desconforto comum a todos os membros";
- **Silêncios documentam:** "swap" aparece **0 vezes** nas 48 atas;
  "juro real ex ante", 1 vez. O prêmio de ~6 p.p. sobre a regra de Taylor
  (P1/P5) é inferido dos dados, **não citado nas atas**;
- **Limitação estrutural:** a ata é decisão do Comitê **sem votos nominais** —
  "quem defendeu o patamar" não tem resposta em documento público do Copom;
  o corpus complementar com **autor assinado** é o dos discursos (abaixo);
  manifestos de entidades do mercado seguem pendentes de coleta.

## Fase de documentos — discursos e apresentações (`notebooks/07_discursos.ipynb`)

**Como o corpus foi obtido:** o portal `bcb.gov.br` é uma SPA sem listagem em
HTML; a API pública interna foi recuperada por engenharia reversa dos bundles
JS (`GET /api/servico/sitebcb/discursos?ano=YYYY`, ver docstring do extrator).
Índice completo: **1.557 discursos (2002–2026)** com URL direta de PDF —
`dados/processado/discursos_indice.csv`.

**Recorte "foco" (ESCOLHA documentada, não o corpus inteiro):** ano ≥ 2021
(mesma janela das atas) + tema monetário no título + autoridade (Presidente/
Diretor) ou divulgação de Relatório → **46 discursos** com texto extraído.

**O que o índice faz:** as **mesmas regex das atas** (`ac.TEMAS`) localizam
frases — **926 trechos citáveis** com autor, data e título
(`dados/processado/discursos_trechos.parquet`), regenerável com
`PYTHONPATH=. python -m src.processa.discursos`.

**Achados principais:**
- **8 autoridades assinam** o recorte (Diogo Guillen 16, Bruno Serra 10,
  Paulo Picchetti 6, Nilton David 5, Fabio Kanczuk 4, Campos Neto 2,
  Fernanda Guardado 2, Paulo Souza 1) — ao contrário das atas;
- **quem assinou já circulou:** os dois autores com mais trechos saíram do
  Banco Central — **Kanczuk** (diretor de Política Econômica até 2021, hoje
  no ASA, fonte do 2º documento do corpus complementar) e **Guillen**
  (diretor de Política Econômica 2022–2025, economista-chefe do Itaú a partir
  de 1/7/2026; conferido em busca externa — CV do BCB e anúncio do banco);
- **dois corpora, dois públicos:** discursos concentram *risco externo*
  (31% vs 19%) e *mercado financeiro* (24% vs 19%); atas concentram
  *risco fiscal* (11% vs 3%) e *credibilidade* (10% vs 2%);
- **juro real ex ante aparece ~10× mais nos discursos** (1,0% vs 0,1%): a
  discussão de prêmio real (o "Taylor +6 p.p." de P1/P5) **ocorre nas
  apresentações, não nas atas** — com trechos citáveis de Kanczuk
  (RTI 4T2021), Picchetti (7/6/2024) e Guillen (RPM/Focus);
- **silêncio consistente:** "swap" = 0 também nos 46 discursos;
- **limitação:** slides de divulgação geram ruído (números de gráfico viram
  "frases") — a leitura é humana; 1 discurso do foco não contém nenhum tema.

**Revisão (8/11/2026):** recorte aprovado; leitura "falar !=
defender" mantida com marcação de **revisão mais detalhada posterior**;
ruído de slide aceito como limitação **com a lista entregue para
conferência** (abaixo); coleta de ofícios/Congresso/manifestos segue como
**ainda não coletado**.

### Ruídos e formato — listas para conferência manual

Regras calibradas nos 926 trechos / 46 discursos, geradas por
`PYTHONPATH=. python -m src.processa.discursos` — **conferidas em
12/11/2026**: a lista de ruídos veio **integrais de ruído** (títulos e
números de gráfico, como a régua previa) e a de formato foi **aprovada
sem exceções**:

- **Ruídos** → `dados/processado/discursos_ruidos.csv` (trecho + url +
  densidade): trecho com cara de tabela/slide quando
  `dens = 1 − letras/caracteres sem espaço > 0,40` → **44 trechos em 25
  discursos** (para referência: 0,45 → 19/11; 0,50 → 10/8). Exemplo real:
  sequência de números de gráfico ("10,2 10,5 9,6 …") virando "frase";
- **Formato** → `dados/processado/discursos_formato.csv` (id, autor,
  formato, motivo): é slide se o título começa com "Apresentação" OU o
  texto tem ≥3 "Fonte:" OU ≥10 marcadores `•▪●·–-` → **45 slides / 1
  prosa** — o único prosa é o **id 1262** (Bruno Serra, 4/3/2021,
  abertura do Workshop LFL).

---

## Fase de documentos — corpus complementar (`src/processa/documentos.py`)

Registro **curado** de documentos de posição (tese explícita + autor
assinado), diferente das ata (decisão coletiva) e dos discursos (inventário
temático). Padrão repetível: cada documento entra com metadados (`DOCS`),
citações **verbatim** (`TRECHOS`, checadas contra o texto bruto — hoje
**7 documentos e 52/52 citações**) e uma função própria de verificação
aritmética.

**Documento de abertura:** *"Eu Acuso: uma proposta para eliminar os juros
absurdos"* — André Lara Resende (25/9/2026, Substack). Texto bruto arquivado
em `dados/bruto/documentos/eu_acuso_lara_resende_2026-09-25.txt` (corpo +
notas, cortado antes dos comentários).

**Verificação da aritmética com dados do projeto** (SGS + RMD + Estoque da
DPF, mês do artigo = jun/2026) — nada é aceito do documento sem conferência:

| Alegação | Artigo | Nós | Veredito |
| --- | --- | --- | --- |
| Custo médio da dívida, jun/26 | 12,68% a.a. | 12,68 | **confere (exato)** — RMD, DPF estoque 12m |
| DBGG / DBGG-PIB, jun/26 | 10,9 tri / 82,5% | 10,81 tri / 81,4% | confere |
| Serviço = custo × estoque | 1,4 tri / 10,5% PIB | 1,37 tri / 10,3% | confere (aritmética exata com os números dele) |
| Serviço c/ dívida líquida | 8,7% PIB | 8,6% | confere |
| Déficit nominal / PIB | ~10% | 9,38% (SGS 5727) | confere (≈) |
| Identidade nominal = juros + primário | — | 9,38 = 8,99 + 0,40 | **fecha (resíduo 0,01 p.p. — arredondamento)** |
| PIB nominal cresce ~7% a.a. | 7,0% | 6,9% | confere |
| Dívida/PIB sobe ~5,7 p.p./ano | 5,7 | +5,4 | **confere (≈)** (erro −0,3 p.p.; 5,3% relativo) |
| "mais da metade da dívida em LFTs" | >50% | **51,2%** da DPMFi (42,3% da DBGG) | confere — Estoque da DPF, instrumento antes do swap |
| …a mesma alegação pela exposição "após swap" | >50% | 45,9% (RMD Anexo 5.5) | base errada da 1ª checagem (ver nota) |
| Juro apropriado 12m × conta de estoque final | 10,5% | 8,99% (SGS 5760) | conceito diferente, não erro (ver nota) |
| Primário "entre os menores do mundo" (FMI) | — | — | não verificável com dados do projeto |

**Duas correções da revisão** (a primeira checagem errou — documentado para
não repetir):
- **LFT:** o Anexo 5.5 do RMD é *"por exposição — **após swap**"*: reclassifica
  o LFT trocado em swap cambial para "Câmbio" (jun/26: 4567 → 4091 bi; a
  reconciliação fecha exata). A frase dele fala do **instrumento** — pelo
  Estoque da DPF (Anexo 2.1) a LFT era **51,2%** da dívida mobiliária federal
  em jun/26 (50,1% em dez/25, 53,5% em set/26). **Ele está certo.**
- **Serviço:** a conta dele (custo × estoque **final**) é **custo corrente**;
  o SGS 5760 é o juro **apurado em 12 meses** (escopo NFSP: inclui estados e
  swaps). A ponte: 10,3% (estoque final) → 9,7% (estoque médio) → 8,99%
  (apurado). **Os dois números estão certos — conceitos diferentes.** A
  aritmética dele é exata: 12,68 × 10,9 ÷ 13,19 = 10,5; e
  12,68 × DLSP (68,5% do PIB, valor antes da revisão do PIB) = 8,7 — com o
  DLSP/PIB de jun/26 revisado em **68,01%**, a mesma conta dá **8,62**.

Séries novas no catálogo para a conferência: **13761** (DBGG R$),
**13762** (DBGG % PIB), **5727** (resultado nominal/PIB 12m) — 28 séries na
época; hoje são **42**, incluindo as 6 de crédito do teste da Febraban (abaixo).
Convenção SGS 5727/5793: **positivo = déficit** (checado em dez/2020:
+13,34 nominal / +9,24 primário; dez/2021: +4,26 / −0,72).

**Contraponto:** *"`BC não levará inflação para a meta e cortará juros
mesmo sem espaço`, diz Fabio Kanczuk, do ASA"* — NeoFeed (25/7/2025, entrevista
na Expert XP). Kanczuk foi diretor de Política Econômica do BCB (2019–2021) e
secretário de Política Econômica com Guedes; hoje é diretor de macroeconomia do
ASA. Texto bruto em
`dados/bruto/documentos/kanczuk_asa_2025-07-25.txt` (corpo + entrevista,
cortado antes do rodapé). **Fonte secundária:** é a reportagem da NeoFeed
sobre a entrevista, não uma transcrição literal; os trechos citados são os
publicados na matéria e não foram conferidos contra áudio ou vídeo. É a
**primeira defesa assinada do patamar** no corpus — e vem de quem saiu do
Banco Central.

| Alegação | Matéria | Nós | Veredito |
| --- | --- | --- | --- |
| Selic em 15% (decisão anterior) | 15% | 15,00 (SGS 432, desde 19/6/2025) | confere |
| "patamar mais alto desde 2006" | — | última vez ≥15%: **jul/2006** (15,25%); máx. depois: 14,75% | **confere** |
| "juro real observado acima de 6% desde 2022" (ex-post) | >6% desde 2022 | sempre ≥6% só desde **11/2024**; mín. 2022–23 = −1,2%; 8 de 24 meses abaixo | não confere como escrito |
| …a mesma alegação (ex-ante: Selic − Focus) | >6% desde 2022 | sempre ≥6% desde **05/2022**; 4 de 24 meses abaixo | confere (≈) — de mai/2022, não de jan/2022 |
| Juro neutro: 8% (ele) / 5% (BC) / 6% (consenso) | — | — | opinião e expectativa — não verificável |
| "Fed deve cortar em outubro" / "Brasil cresce 2%" | — | — | previsões — não verificáveis |

**O que este documento muda no mapa de posições:** as duas críticas se cruzam.
Lara Resende (2026) acusa o Banco Central de **manter juros altos demais**;
Kanczuk (2025) acusa o Banco Central de **cortar antes da hora** — *«É uma
opção para não levar a meta de inflação a sério»*. Os dois, porém, tratam o
nível da Selic como **escolha**, não como consequência técnica: ele propõe
banda de 3%, ele propõe manter 15% por dois a três anos.

### Bresser-Pereira endossa a proposta de Lara Resende (1 documento, 10 citações)

**Endosso:** *"A proposta de Lara Resende para baixar os juros"* —
Luiz Carlos Bresser-Pereira (4/11/2026, Substack; a página exibe 6/11/2026).
Texto bruto em `dados/bruto/documentos/bresser_lara_resende_2026-11-04.txt`.
É um **documento de posição/endosso**, não a fonte primária da proposta: os
números de jun/2026 são os mesmos do *"Eu Acuso"* e a proposta é a de Lara
Resende. O que ele acrescenta é o endosso explícito, a formulação como
"reforma monetária" e a hipótese distributiva (rentistas/financistas).

| Alegação | Artigo | Nós | Veredito |
| --- | --- | --- | --- |
| Custo médio da dívida, jun/26 (citado de Lara Resende) | 12,68% a.a. | 12,68 | **confere (exato)** — RMD, DPF estoque 12m |
| DBGG / DBGG-PIB, jun/26 | 10,9 tri / 82,5% | 10,81 tri / 81,4% | confere |
| Serviço = custo × estoque | 1,4 tri / 10,5% do PIB | 1,37 tri / 10,3% | confere (aritmética exata) |
| Serviço c/ dívida líquida | 8,7% do PIB | 8,6% | confere |
| Equação `r = i − π + z` | 4,5% = 7,5% − 3% + 2% | **6,5%** | **não confere** — 7,5 − 3 + 2 = 6,5; 4,5 é apenas 7,5 − 3 |
| Decomposição 3,0 + 2,5 + 2,0 | 7,5% | 7,5% | aritmética confere; **2,5% é crescimento do PIB, não juro neutro** — a decomposição só fecha se 2,5% for lido como juro real |
| Ajuste fiscal | ~4% do PIB | 4,22% | confere (≈) — conta estática (12,68 − 7,5) × DBGG/PIB; a incidência "só rentistas" não é testada |
| Rentistas capturam 5% do PIB | 5% | 5,2% (média 2012–25) / 5,4% (acumulado, R$ 5,98 tri) / 6,87% (2025) | **magnitude compatível com o total**; como residual "não explicado", não é medível — 5% seria quase todo o juro total |
| 40% dos títulos do governo **negociados na Bolsa** com estrangeiros | 40% | NTN-F: 41,8% (jun/26) / 41,8% (out/26); LTN: 26,4% (jun/26) / 27,4% (out/26); estoque total: 10,0% (jun/26) / 10,0% (out/26) | **compatível com o NTN-F** — o prefixado longo negociado na B3; não com o conjunto NTN-F+LTN (32,7% em out/26) nem com o estoque total (10,0% em out/26); a base "negociados na Bolsa" não está especificada |
| Selic a 7,5% em 12 meses | 7,5% | atual 13,75%; Focus 2027 = 12,91% | **proposta normativa**, não projeção |
| Meta de inflação | 3,0% | 3,0% | confere |
| Venda de reservas | — | — | proposta sem série no catálogo — não testável |
| Efeito neofisheriano (Cochrane) | — | — | posição teórica — não testada no projeto |

**O que o artigo acrescenta.** É o primeiro documento do corpus a endossar
explicitamente a proposta de Lara Resende e a chamá-la de "reforma monetária":
Selic convergindo para 7,5% em 12 meses, com meta de 3%, crescimento de 2,5%
e spread de 2%. Também é o primeiro a dizer, sem meias palavras, que o nível
de juros **transfere renda** da população para rentistas e financistas — a
hipótese distributiva (P2) na voz de um ex-ministro.

**O que ele não prova.** O endosso não é uma segunda medição: repete os
números de jun/2026 e a equação com erro. A conta de 4,5% de juro real só vale
se a inflação já estiver em 3%; com a inflação esperada de 5,1% (Focus 2026),
7,5% nominal dá ~2,4% real — não os 4,5% que o artigo quer. O ajuste de 4% do
PIB é estático (reprecifica todo o estoque de uma vez). A participação
estrangeira por título está no RMD 2.8 — 41,8% dos NTN-F em out/26, o que
torna o "40%" compatível com esse título — mas a **saída** (fluxo) e a
venda de reservas não têm série no projeto. Os 5% do PIB são
plausíveis como **média do juro total** (5,2% simples / 5,4% acumulado em
2012–25), mas não como **residual não explicado**: o projeto mede o total, não
a parcela atribuída a "rentistas". O 5,4% é o total **apropriado** a todos os
detentores; a distribuição por detentor (RMD 2.7) é uma conta separada. O
efeito neofisheriano é uma posição teórica de Cochrane, não um resultado
empírico do corpus.

### Lara Resende responde às objeções — a proposta vira intervalo (1 documento, 17 citações)

**Refinamento:** *"Uma nota sobre a proposta de meta para os juros"* —
André Lara Resende (16/11/2026, Substack). Texto bruto em
`dados/bruto/documentos/uma_nota_meta_juros_lara_resende_2026-11-16.txt`
(corpo + legendas dos gráficos + nota de rodapé, cortado antes dos
comentários). É uma **continuação** da proposta de set/2026, não uma nova
fonte primária: responde às objeções
(credibilidade, câmbio, "o BC controla só a taxa de um dia") e acrescenta
evidência sobre o custo do juro para empresas e famílias.

**O que muda na proposta.** A trajetória sempre foi de redução gradual; o
que muda em nov/2026 é o **destino** e o **horizonte**. Em set/2026, o BC
anunciaria a redução gradual ao longo de ~12 meses até ~7,5% a.a. (um
ponto). Em nov/2026, o destino vira um **intervalo**: piso na inflação, teto
no crescimento nominal da renda, a ser atingido em **2–4 anos**, com
*forward guidance* e coordenação fiscal-monetária. Fora do intervalo só em
"condições extraordinárias, justificadas em carta aberta". É uma proposta
normativa — não é projeção nem dado.

| Alegação | Artigo | Nós | Veredito |
| --- | --- | --- | --- |
| Selic no ciclo de alta | 1,9% → 14,9% | 1,9 (09/2020) → 14,9 (07/2025), Selic efetiva; meta 2,0 → 15,0 | **confere na série efetiva** |
| NTN-F 10 anos no ciclo | 7,5% → ~15% | proxy: 7,2 (01/2021) → 14,3 (10/2025), custo das emissões de NTN-F 12m | confere (≈) como proxy — é taxa de emissão primária, não a taxa de mercado secundário do papel de 10 anos |
| Correlação custo das emissões 12m × Selic (12/2011–09/2026) | 0,95 | 0,844 (DPMFi) / 0,690 (DPF), proxy do **estoque** | não verificável na base do artigo — o RMD 4.3 (custo das emissões) só publica desde 01/2021, com nova metodologia; a proxy do estoque dá 0,84, não 0,95 |
| Correlação NTN-F 10 anos × Selic (01/2011–10/2026) | 0,85 | proxy: 0,93 (01/2021–09/2026, n=70) | não verificável na janela do artigo — a série de 10 anos não está no catálogo; a proxy de 2021–26 dá 0,93 |
| Custo médio (estoque) acompanhou a Selic, 2011–2022 | "acompanhou" | 0,881 (DPMFi) / 0,759 (DPF) | confere (≈) para o estoque; "novas emissões" não é testável antes de 2021 (RMD 4.3 começa em 01/2021) |
| Selic 12,5% → 7,25% (ago/2011–out/2012) | 12,5 → 7,25 | 12,50 (01/08/2011) → 7,25 (11/10/2012) | **confere** — SGS 432 |
| Custo das novas emissões: >14% → <5% (2016–2020) | >14 → <5 | estoque: 14,4 → 7,3 (DPMFi) / 16,4 → 8,4 (DPF) | não verificável para emissões — o RMD 4.3 só começa em 01/2021; o estoque não chega a <5% |
| Custo das novas emissões >12% no fim de 2022 | >12 | estoque: 10,8 (DPMFi) / 10,2 (DPF) | não verificável para emissões — o RMD 4.3 só começa em 01/2021 |
| Déficit primário 2025 vs FMI | 0,43% (Brasil); 3,9% emergentes; 2,5% avançadas | 0,43 (SGS 5793) | o dado do Brasil confere; a comparação internacional não está no catálogo |
| Dívida das companhias abertas | 4,6× lucro; 9% vs 3,5%; 40% vs 16%; 23% → 43% | — | não verificável — sem série de contas corporativas |
| Investimento | 91% (2025), 113% (2021), 149% (EUA) | — | não verificável — sem série de investimento/depreciação |
| Recuperações judiciais | 977 (2025); 2.466 empresas; 1.099 (1º sem/2026); agro 30% | — | não verificável — sem série Serasa/recuperações |
| Ibovespa vs CDI | 40× vs 103×; 93 de 268 janelas | — | não verificável — sem série de Ibovespa/CDI |
| Famílias | dívida 50,1% da renda; serviço 29% (ago/2026) | — | não verificável — sem série de endividamento das famílias |
| Reservas cambiais + dólares de exportadores | > US$ 400 bi | — | não verificável — sem série de reservas internacionais |
| Estudo de Dejanir Silva (Purdue, nov/2026) | — | — | não verificável — estudo externo não coletado |
| Proposta: intervalo [inflação, crescimento nominal], 2–4 anos | — | — | proposta normativa — não é dado |

**O que a nota acrescenta.** É a primeira vez que a **meta** aparece como
**intervalo com piso e teto**, e não como um número fixo. O piso na inflação
responde à crítica de "juro real negativo" (repressão financeira); o teto no
crescimento nominal impede que a dívida cresça mais rápido que o PIB. O prazo
de 2–4 anos e a cláusula de exceção (carta aberta) suavizam o que antes podia
ser lido como tabelamento. A nota também desloca o argumento para a **ponta
longa**: se o BC pauta a curva, a queda da Selic derruba o custo da dívida;
as correlações de 0,95 e 0,85 são a evidência que ele oferece.

**O que ela não prova.** As duas correlações centrais não podem ser
reproduzidas com o catálogo: não há série agregada de custo das emissões
(a proxy do estoque dá 0,84, não 0,95) nem série de NTN-F 10 anos para
2011–2026 (0,85). Para o nível de 7,5% → 15%, há uma proxy parcial: o custo
das emissões de NTN-F em 12 meses vai de 7,2% (01/2021) a 14,3% (10/2025),
com correlação de 0,93 com a Selic em 2021–26 — compatível, mas é taxa de
emissão primária, não a taxa de mercado secundário do papel de 10 anos.
As consequências sobre empresas e famílias — 4,6× lucro, 91% da depreciação,
977 recuperações, 50,1% da renda — são plausíveis, mas vêm de séries que o
projeto não coleta; ficam como **não verificáveis**, não como falsas. O mesmo
vale para as reservas > US$ 400 bi e para o estudo de Dejanir Silva. A parte
da proposta é normativa: o intervalo, o prazo de 2–4 anos e a carta aberta
não são dados.

**A tese do “seguro da rentabilidade em dólares”.** A seção com esse título
(nota de 16/11/2026) argumenta que a política de juros altos oferece “alta
rentabilidade garantida em dólares aos detentores da dívida brasileira” e
que isso tem consequências perversas para empresas e famílias. É uma
**posição/interpretação** de Lara Resende, não uma série do projeto: o
projeto mede o custo médio da dívida em reais e a Selic, mas não a
rentabilidade em dólares por detentor nem a reação do BC a ela. A conversão
para dólares depende do câmbio e da estratégia de cada detentor — não está
no catálogo. Registrar como posição, não como dado falsificado.

### Entidades do mercado — Febraban e ANBIMA (3 documentos, 11 citações)

**Três documentos institucionais.** Textos brutos em
`dados/bruto/documentos/`: `febraban_sidney_2026-01-12.txt`,
`anbima_grupo_2025-01-27.txt`, `anbima_grupo_2025-09-15.txt`.

**Febraban — Isaac Sidney, nota assinada (12/1/2026):**

| Alegação | Nota | Nós | Veredito |
| --- | --- | --- | --- |
| IPCA 2025 = 4,26% | 4,26 | 4,26 (SGS 13522) | **confere (exato)** |
| "melhor resultado nominal desde 2018" | — | mín. 2019–2024 = 4,31% (2018: 3,75%) | confere (leitura "desde 2018" = 2019 em diante) |
| Selic de 15,0% ao ano | 15,0 | 15,00 (SGS 432, em 12/1/2026) | confere |
| Focus projetava 4,90% para 2025 no início de 2025 | 4,90 | 4,99 (pesquisa 2/1/2025) | confere (≈) |
| "flexibilização… se não em janeiro, a partir de março" | mar/2026 | 1º corte em **19/3/2026** | **confere** |

**ANBIMA — Grupo Consultivo Macroeconômico (26 economistas de casas
associadas), dois releases:**

| Alegação | Release | Nós | Veredito |
| --- | --- | --- | --- |
| Selic chega a 15,25% em junho/2025 | 27/1/2025 | 15,00 (19/6/2025) | confere — ficou 0,25 abaixo (15,00) |
| …e permanece nesse patamar até o fim de 2025 | 27/1/2025 | 15,00 em dez/2025 | confere como direção, não o valor |
| IPCA 2025 = 5,6% | 27/1/2025 | **4,26** | não confere — erro **−1,34 p.p.** |
| Dívida bruta = 81% do PIB em 2025 | 27/1/2025 | 78,16 | confere (≈) — erro −2,84 p.p. |
| Déficit primário = 0,63% do PIB em 2025 | 27/1/2025 | 0,43 | não confere — erro −0,20 p.p. |
| Selic mantida em 15% nas 3 últimas reuniões de 2025 | 15/9/2025 | 15,00 | **confere** |
| 1º corte em **janeiro** de 2026 (14,75%) | 15/9/2025 | 19/3/2026 | não confere — foi março |
| IPCA 2025 = 4,8% | 15/9/2025 | **4,26** | não confere — erro −0,54 p.p. |
| Dívida bruta = 79,80% do PIB em 2025 | 15/9/2025 | 78,16 | confere (≈) |

### Mapa de posições — quem disse o quê sobre o nível da Selic

| Quem | Data | Posição sobre o nível | Documento no corpus |
| --- | --- | --- | --- |
| André Lara Resende (ex-presidente do BCB) | 25/9/2026 | **ataca**: cortar para ~7,5% | `eu_acuso_2026` |
| André Lara Resende | 16/11/2026 | **refina a proposta**: intervalo [inflação, crescimento nominal], 2–4 anos; o BC pauta a curva | `lara_nota_2026_11` |
| Luiz Carlos Bresser-Pereira (ex-ministro da Fazenda) | 4/11/2026 | **endossa Lara Resende**: a proposta é "excelente"; Selic a 7,5% em 12 meses | `bresser_lara_resende_2026` |
| Fábio Kanczuk (ASA; ex-diretor do BCB) | 25/7/2025 | **defende**: manter 15% por 2–3 anos | `kanczuk_asa_2025` |
| ANBIMA, Grupo Consultivo (26 economistas) | 27/1/2025 | **endossa o aperto**: "justifica uma política monetária mais restritiva" (fiscal) | `anbima_2025_01` |
| ANBIMA, Grupo Consultivo | 15/9/2025 | **registra a defesa interna**: "os juros devem ser mantidos no patamar mais elevado até que haja essa convergência" | `anbima_2025_09` |
| Febraban, Isaac Sidney (presidente; ex-diretor do BCB) | 12/1/2026 | **não endossa o nível**: "não implica concordância com a Selic atual"; mas defende a autonomia do BC e liga a queda dos juros ao fiscal | `febraban_sidney_2026` |

**Cinco achados do mapa:**

1. **Ninguém no corpus defende o patamar como benéfico a um grupo.** As
   defesas são técnicas (inflação longe do centro da meta) ou institucionais
   (autonomia do BC). A Febraban vai no sentido oposto da hipótese de
   rentistas: *«bancos não precisam e não dependem de juros altos para
   alcançar rentabilidade»*. Bresser é o primeiro a formular a hipótese
   distributiva abertamente — mas como **crítica** ao nível, não como defesa.
2. **As projeções que sustentavam o aperto erraram para cima.** A ANBIMA
   projetou IPCA 2025 em 5,6% (jan) e 4,8% (set) contra **4,26%** real, e
   dívida em 81%/79,8% contra 78,16% — o medo que justificava o nível alto
   não se realizou no tamanho previsto. A projeção de corte em jan/2026
   também falhou (foi março).
3. **As defesas são institucionais e, em boa parte, anônimas.** A ANBIMA
   fala por 26 economistas (o coordenador cita "algumas casas" sem nomes);
   a Febraban assina pelo setor; as atas do Copom não têm voto nominal. Só
   **três pessoas físicas** falam por si no corpus: Lara Resende (dois
   textos), Kanczuk e Bresser — dois a favor do corte (Lara e Bresser, sendo
   Bresser um endosso) e um a favor da manutenção.
4. **O endosso de Bresser não é uma segunda medição — e a nota de Lara
   também não.** Bresser repete os números de Lara Resende e a equação com
   erro; a nota de 16/11 refina a proposta e acrescenta correlações que o
   projeto não consegue reproduzir. O valor dos dois documentos é mostrar
   como a proposta circula e se modifica — não acrescentar evidência
   empírica verificável.
5. **A proposta mudou de destino e horizonte entre setembro e novembro.**
   Em set/2026 era um ponto (~7,5%) a ser atingido por redução gradual em
   ~12 meses; em nov/2026 vira um intervalo com piso na inflação e teto no
   crescimento nominal, prazo de 2–4 anos e cláusula de exceção. A redução
   gradual já estava no texto de setembro; o que muda é o destino e o prazo.
   É a resposta às objeções — mas também torna a proposta mais difícil de
   testar: não há um número único a comparar com a Selic ou com o Focus.

**Ainda não coletado** (coleta manual, fora dos datasets): ofícios e
comunicações oficiais do BCB/Fazenda defendendo o nível, declarações
individuais de diretores do Copom fora das apresentações, manifestos
setoriais de bancos e investidores, e depoimentos no Congresso (onde a
defesa costuma ser nominal).

### O lado do crédito — o teste da tese da Febraban

A nota da Febraban diz que *"bancos não precisam e não dependem de juros
altos para alcançar rentabilidade"* e, na mesma nota, reconhece que o atual
ambiente *"vem penalizando os tomadores com níveis mais altos de juros e
maior inadimplência"*. Duas frases, dois lados do balanço bancário: os
títulos (o que o banco recebe do Tesouro) e o crédito (o que o banco cobra e
o que não recebe). O catálogo ganhou **6 séries** para medir o segundo lado.

| Série | SGS | média 2021 | média 2026 (jan–set) | último (set/2026) |
| --- | --- | --- | --- | --- |
| Taxa média de juros do crédito livre PF | 20740 | 40,4% a.a. | 61,8% a.a. | **62,4% a.a.** |
| Spread médio do crédito PF — total, inclui direcionado | 20785 | 19,4 p.p. | 27,7 p.p. | **28,0 p.p.** |
| Inadimplência da carteira PF | 21084 | 3,0% | **5,6%** | **5,99%** |
| Inadimplência total do SFN | 21082 | — | — | **4,98%** |
| Concessões de crédito livre (R$ mi/mês) | 20634 | 375 mil | 635 mil | 674 mil |

- **O tomador pagou muito mais caro.** A taxa média do crédito livre para
  pessoa física saiu de ~40% a.a. (2021, a menor da série) para **62,4% a.a.**
  em set/2026 — enquanto a Selic ficava em 13,75%.
- **A margem bruta por operação aumentou.** O spread PF subiu de 19,4 para
  **28,0 p.p.** no mesmo período. (Spread = o que o banco cobra menos o que
  ele paga por captar. **Não é lucro**: ainda faltam custo operacional e perda
  com inadimplência.)
- **O custo apareceu na carteira.** A inadimplência de pessoas físicas foi de
  2,89% em dez/2020 para **5,99% em set/2026** — o **segundo maior valor** da
  série (que começa em 03/2011; máx.: 6,04% em ago/2026). Os cinco maiores
  valores de toda a série são de 2026. É exatamente o que a própria Febraban
  descreve na nota.
- Correlação mensal 2011–2026: Selic × taxa média PF **+0,71**; Selic × spread
  **+0,58**; Selic × inadimplência **+0,47**. No ciclo atual, juro alto andou
  junto com crédito caro, spread maior e mais inadimplência.

**E o lado dos títulos?** Aqui o dado contraria a leitura ingênua de
"juros altos enchem o bolso dos bancos": a participação do sistema financeiro
(IF + fundos + seguradoras) na dívida mobiliária **não sobe com a Selic**.
Média em dezembro — **53,3%** nos anos de Selic ≥ 13% (2015, 2016, 2023,
2025) contra **59,3%** nos anos abaixo disso; correlação anual Selic ×
participação = **0,00** (2007–2025). Só as instituições financeiras: 37,8% em
dez/2007 → **32,9%** em dez/2025.

**Lucro do SFN — origem do "R$ 255 bi" (tarefa 2, fechada em 11/11/2026):**
o número oficial usado pela imprensa ("R$ 255 bi de lucro em 2025, todo o
SFN", G1 22/6/2026, Fonte: BCB) **vem do anexo estatístico do REF Out/2026**,
`Gráfico 1.2.3.1 — Evolução do ROE dos segmentos do SFN`: coluna *LL*
(lucro líquido) do SFN, "últimos 12 meses findos em" **dez/2025 =
R$ 254.768.798.944** (ROE 16,3%). Atenção à nota do gráfico: o SFN ali
**exceta os conglomerados prudenciais do Master e do BRB** (comparabilidade).
Série extraída em `dados/processado/sfn_lucro_ll.csv` (2020–2026, trimestral:
119 → 187 → 197 → 193 → 232 → **255** bi em dez de cada ano).
O IFData dá R$ 165,6 bi para 2025 no recorte individual — é outra base
escopo/consolidação, **não é a fonte do 255** (verificado: leituras do portal
não chegam a esse número).

**O que ainda não dá para afirmar:** (1) o detentor "Instituições Financeiras" não
distingue recurso próprio de recurso de terceiros (poupança, CDB, fundos), e a
identificação banco a banco é sigilo (Requerimento 696/2019 negado);
(2) a API do SGS precisa de IPv4 — o `src/extratores/base.py` já ordena o
`getaddrinfo` com IPv4 à frente, sem isso as chamadas estouram timeout.

---

## Reprodução da validação (notebook 00)

Os dados próprios reproduzem o Estudo BNDES nº 67/2026 (*"Atualizando a
decomposição do pagamento de juros nominais, 2002–2025"*) a partir das séries
brutas, com desvio ≤ 0,04 p.p. em todas as células: 2024 juros 8,07% PIB
(BNDES 8,1) / ex-swaps 7,08% (7,1); 2025 7,86% (7,9) / 8,69% (8,7);
swaps +0,98 p.p. (2024) e −0,83 p.p. (2025).

---

## Fontes

| Fonte | Uso | Acesso |
| --- | --- | --- |
| **BCB/SGS** (Sistema Gerenciador de Séries) | 42 séries: juros nominais consolidados (4616), swaps caixa (29522), PIB nominal (4380), Selic/IPCA/INPC/meta (432/13522/188), IPCA serviços e monitorados (10844/4449), câmbio (1), primário/nominal (5793/5727), DBGG (13761/13762), crédito/inadimplência/spread (20740, 20783, 20785, 20786, 20809, 21082, 21084, 20634), etc. | API pública (exige IPv4) |
| **Tesouro/STN — RMD, Relatório Mensal do Tesouro** | Detentores (Anexo 2.7), custo médio (Anexo 4.1–4.3), composição (5.5), reserva fiscal (6.1) | anexo ZIP via CDN do Tesouro |
| **Tesouro/STN — Fatores de variação e emissões da DPF (Anexo 2 e 2.9)** | estoque, emissões, resgates, juros apropriados | portal (CSV) |
| **Focus / Olinda (BCB)** | medianas anuais de IPCA e Selic; IPCA-12m; **base de cálculo 0** (a base 1 coexiste desde 2014 e não é misturada) | Olinda (superdataset) |
| **IBGE SIDRA 6381 (v4099)** | desemprego PNAD-C trimestral (desde 2012) | API SIDRA |
| **IBGE SIDRA 6402 (nb09)** | pessoas ocupadas, taxa de participação, nível de ocupação e informalidade (PNAD-C trimestral; informalidade desde 2015Q4) | API SIDRA |
| **IBGE SIDRA 1419/7060 (nb09)** | IPCA mensal, 12m e peso por grupo e subgrupo (1419 até 2019; 7060 desde 2020) | API SIDRA |
| **IBGE SIDRA 4660/4663/5436** (nb08) | rendimento médio mensal da PNAD-C: nominal e real anuais (t/4660), massa de rendimento (t/4663) e série trimestral (t/5436, com lacuna 2020Q2–22Q1) | API SIDRA |
| **IBGE SIDRA 1620** (nb08/nb09) | FBCF e PIB em volume, trimestral (c11255/93406 e c11255/90707); o PIB volume entra na produtividade por trabalhador (nb09) | API SIDRA |
| **Salário mínimo nacional** (nb08) | steps nominais 2001–2026 (`dados/bruto/salario_minimo.csv`, manual) — Dieese como fonte primária, conferido contra IPEADATA MTE12_SALMIN12 | CSV manual + tabela Dieese |
| **BNDES Estudo 67/2026** | referência de decomposição do juro (validação) | PDF |
| **Atas do Copom (BCB)** | 48 atas 2021–2026 (236ª–283ª): índice de temas e trechos citáveis (fase de documentos) | PDFs públicos (probe de URL) |
| **Discursos e apresentações (BCB)** | 1.557 itens 2002–2026; recorte foco 46 com texto (fase de documentos) | API interna pública do portal (engenharia reversa dos bundles JS) |
| **REF Out/2026 — anexo estatístico (BCB)** | origem do "R$ 255 bi de lucro do SFN em 2025" (Gráfico 1.2.3.1, LL 12m); ROE/PLA do SFN 2020–2026 | XLSX manual (`dados_baixados_manualmente/`, não versionado) → `dados/processado/sfn_lucro_ll.csv` |
| **Documentos de posição (corpus complementar)** | 7 documentos (Lara Resende set/2026 e nov/2026, Kanczuk, Febraban, 2 ANBIMA, Bresser): 52 citações verbatim + verificação aritmética | Substack, NeoFeed, Febraban, ANBIMA (GET público; texto bruto arquivado) |

**Substituições e decisões de fonte** (transparência metodológica):
- A API do Portal da Transparência exige chave de API (pedido cancelado/
  deferido) — substituída por RMD 2.9 (juros apropriados da DPF) + SGS 4616
  (juros consolidados) + fatores de variação da DPF (resgates/emissões);
- Desemprego público só existe de 2012 em diante — a lacuna 2002–2011 é
  **informada, não escondida**;
- O RMD entra em modo manutenção no portal público — o extrator baixa o
  anexo ZIP pelo CDN com descoberta automática (probe) e estado em
  `dados/bruto/rmd/ultimo_anexo.json`.

---

## Estrutura do repositório

```
src/
  extratores/      sgs, tesouro, rmd, focus, ibge, copom, discursos (cache em dados/bruto)
  processa/        indicadores.py — núcleo analítico compartilhado
                   atas_copom.py  — índice de temas/trechos das atas
                   discursos.py   — índice de temas/trechos dos discursos (mesma régua)
                   documentos.py  — corpus de posição: registro curado + verificação
                   justificativas.py — teste das justificativas do BC (inflação e trabalho)
  viz/             graficos.py — estilo, paleta, salvar figuras
notebooks/         00_validação … 09_justificativas (executados, com outputs)
scripts/           gera_nb08.py e gera_nb09.py (geradores; sobrescrevem o notebook) e
                   checa_figuras.py (colisões de texto nas figuras; aceita o notebook como argumento)
dados/             bruto (cache) / processado (parquet)
viz/figs/          PNG das figuras dos notebooks
app/               ferramenta web (Streamlit)
tests/             suíte pytest: unit / processa / extratores / golden /
                   notebooks (figuras) / app (AppTest) / viz
.github/           CI: suíte offline a cada push + job mensal (lento + rede)
environment.yml    ambiente conda "juros_divida"
```

## Como rodar

```bash
# recriar o ambiente — faixas das versões validadas em environment.yml
conda env create -f environment.yml
# ... ou a reprodução EXATA do ambiente validado (353 builds pinados)
conda env create -f environment.lock.yml

conda activate juros_divida

# atualizar dados (cada extrator tem CLI própria)
python -m src.extratores.sgs
python -m src.extratores.tesouro             # revalida com a fonte: transfere só se mudou
python -m src.extratores.tesouro --cache     # usa as cópias locais (sem rede)
python -m src.extratores.tesouro --force     # transfere de novo
python -m src.extratores.rmd                 # idem (compara o id do anexo publicado)
python -m src.extratores.focus
python -m src.extratores.ibge
python -m src.extratores.copom     # atas 2021–hoje (descobre a nova ata sozinho)
python -m src.extratores.discursos # índice dos discursos (API interna do portal)
python -m src.extratores.discursos --foco  # baixa + extrai o recorte foco

# processar e reproduzir notebooks
python -m src.processa.indicadores
python -m src.processa.atas_copom  # índice de temas/trechos das atas
python -m src.processa.discursos   # índice de temas/trechos dos discursos
python -m src.processa.documentos  # corpus de posição + verificação aritmética
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb

# ferramenta web
streamlit run app/app.py
```

**Atualizar dependências:** ajustar o pin em `environment.yml`, recriar o
ambiente e re-exportar o lock — `conda env export -n juros_divida >
environment.lock.yml` (e remover a linha `prefix:` do gerado). As faixas do
`environment.yml` são o que foi validado; o lock reproduz o ambiente
byte a byte (versões e builds).

**Coleta com procedência** (Tesouro e RMD). As três operações são
`baixar()` — verifica e obtém a versão atual (revalidação condicional por
`ETag`/`Last-Modified`; no RMD, compara o id do anexo publicado, já que a
URL muda todo mês) —, `usar_cache()` — usa explicitamente a cópia local,
validando o `hash_sha256` dos metadados — e `baixar(force=True)` — força
nova transferência. Cada coleta registra `<arquivo>.meta.json` com
`fonte`, `url`, `data_coleta`, `identificador_publicacao`, `hash_sha256`
(+ `etag`/`last_modified` brutos para a revalidação). As CLIs aceitam
`--cache` e `--force`.

## Como rodar os testes

A suíte (plano em `TESTES_PLANO.md`) é **offline** e roda em ~20 s na raiz
do repositório, com o ambiente `juros_divida` ativo:

```bash
pytest                 # padrão: tudo menos `rede` e `lento` (~20 s, offline)
pytest -m golden       # só os invariantes dos dados versionados
pytest -m lento        # nbconvert --execute dos 10 notebooks (~45 s) —
                       # reescreve viz/figs/*.png (é o próprio notebook rodando)
pytest -m rede         # smoke real de cada fonte (BCB/Tesouro/IBGE/Copom/CVM/RMD)
pytest --cov=src.extratores.base --cov-report=term-missing   # alvo ≥ 90%
```

Regras de processo:

- **Todo bug novo entra primeiro como teste de regressão**: reproduzir em
  teste, corrigir, e deixar o teste fixado.
- Os testes de unidade não gravam nem tocam `dados/`; os golden tests leem
  os parquets/CSVs/`.txt` **versionados** em modo somente-leitura (por isso
  os 46 textos extraídos dos discursos estão no git — os PDFs de 120 MB
  continuam ignorados).
- Números publicados no README, no app e nos notebooks só mudam com
  aprovação explícita.
- CI (`.github/workflows/testes.yml`): `testes-offline` a cada push/PR
  (suíte padrão + cobertura de `base.py` ≥ 90%) e `testes-mensal` no dia 1
  (executa os notebooks com `lento` + smoke `rede` das fontes).

## Limitações declaradas

1. **Fluxo de juros por detentor é estimativa** (participação no estoque ×
   juros) — não existe dado oficial de benefício por credor.
2. **Sem nomes individuais**: sigilo bancário (Req. 696/2019 negado). A
   ferramenta dirá isso em destaque, e indicará o que seria necessário
   para abrir a informação (regulação e titularidade junto aos custodiantes).
3. **Desemprego** só a partir de 2012; gráficos que o usam cobrem 2012–.
4. **2026 é ano incompleto** nas séries de fluxo — o produto marca isso.

## Fase 2 — ferramenta web (`app/`)

Streamlit reaproveitando `src/processa/indicadores.py` e o estilo de
`src/viz/graficos.py`, com aba de **lacunas de transparência** (o que não é
público e por quê). Ver `app/README.md`.


> **Direitos autorais:** © 2026 Vanessa (github.com/vandromedae). **Todos os direitos reservados.**
> Este repositório é disponibilizado publicamente como **evidência técnica**. Nenhuma licença de uso, cópia, modificação ou redistribuição é concedida neste momento; licenças específicas poderão ser concedidas por instrumento próprio.