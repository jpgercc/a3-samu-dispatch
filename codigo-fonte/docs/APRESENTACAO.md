# 🎤 Roteiro da Apresentação — SAMU Dispatch

> Cada slide tem: **No slide** (o que vai escrito/desenhado, pouco texto) e **Fala** (o que dizer, em linguagem simples).
> Sugestão: ~15 minutos · 3 apresentadores (troque os nomes) · 12 slides.
> Ao montar o PowerPoint: 1 ideia por slide, fonte grande, muitas imagens/diagramas, pouco texto.

| Parte | Quem | Slides | Tempo |
|---|---|---|---|
| Problema e ideia | **Aluno 1** | 1 – 4 | ~4 min |
| Como funciona por dentro | **Aluno 2** | 5 – 8 | ~5 min |
| Desempenho e demonstração | **Aluno 3** | 9 – 12 | ~6 min |

---

## 👤 PARTE 1 — Aluno 1: o problema e a ideia

### Slide 1 — Capa
**No slide:** 🚑 *SAMU Dispatch — Despacho inteligente de ambulâncias* · Estruturas de Dados e Análise de Algoritmos · nomes do grupo.

**Fala:** "Bom dia! Nosso projeto é um sistema que ajuda uma central de emergência a decidir **quem atender primeiro** e **qual ambulância mandar**. Vamos mostrar o problema, as estruturas de dados que usamos, o quanto o sistema é rápido e uma demonstração funcionando."

### Slide 2 — O problema
**No slide:** Ícones de telefone tocando + 3 perguntas:
1. Quem atender primeiro?
2. Qual ambulância enviar?
3. E se não tiver ambulância livre?

**Fala:** "Imagine uma central que recebe vários chamados ao mesmo tempo, em qualquer ordem, e tem poucas ambulâncias. Alguém com parada cardíaca não pode esperar atrás de alguém com um corte no dedo. E mandar uma ambulância que está longe, quando existe uma perto, custa minutos preciosos. Isso é um problema real, e a decisão precisa ser rápida e correta, mesmo com muitos chamados."

### Slide 3 — Regras do nosso sistema
**No slide:** Tabela simples de gravidade: 🔴 Crítico · 🟠 Grave · 🟡 Moderado · 🟢 Leve.

**Fala:** "Definimos três regras. **Um:** o mais grave vai primeiro. **Dois:** se a gravidade é igual, vale quem ligou antes — é justo, como uma fila de banco. **Três:** cada chamado recebe a ambulância livre que chega mais rápido. Se não há ambulância livre, o chamado espera na fila sem perder a vez."

### Slide 4 — Nossa ideia em uma frase
**No slide:** Diagrama de 3 peças: **Fila de prioridade** → **Mapa** → **Ambulâncias**.

**Fala:** "Resolvemos com três peças: uma **fila inteligente** para organizar os chamados, um **mapa** da cidade para calcular o caminho e um **cadastro** das ambulâncias. Usamos o mapa de Porto Alegre, com bairros e tempos de viagem aproximados. Agora o Aluno 2 explica como cada peça funciona."

---

## 👤 PARTE 2 — Aluno 2: como funciona por dentro

### Slide 5 — Peça 1: Heap (a fila de emergência)
**No slide:** Desenho de uma árvore com o número menor no topo. Texto: *"O mais urgente sempre no topo"* · Inserir: O(log n) · Remover: O(log n).

**Fala:** "Pense na triagem de um pronto-socorro: quem chega não vai para o fim da fila, vai para a posição certa conforme a gravidade. O **heap** faz isso. É uma árvore em que o mais urgente fica sempre no topo. Para inserir ou tirar alguém, ele faz poucas trocas — o número de trocas é o tamanho da altura da árvore, que cresce bem devagar: com 1 milhão de chamados, são só uns 20 passos. Nós **implementamos o heap do zero**, sem usar bibliotecas prontas. Em empate de gravidade, desempatamos por ordem de chegada."

### Slide 6 — Peça 2: Grafo (o mapa)
**No slide:** Mini-mapa com bolinhas (bairros) e linhas com números (minutos). Ex.: Centro —6— Bom Fim.

**Fala:** "O mapa é um **grafo**: cada bairro é uma bolinha e cada rua que liga dois bairros é uma linha com o tempo de viagem. Guardamos como uma **lista de vizinhos** de cada bairro, porque numa cidade cada bairro só encosta em alguns outros. Assim gastamos pouca memória, proporcional ao tamanho do mapa."

### Slide 7 — Peça 3: Dijkstra (o GPS)
**No slide:** O mesmo mini-mapa, com círculos crescendo a partir do chamado até achar a primeira ambulância. Texto: *"Explora do mais perto para o mais longe — e para na primeira ambulância livre"*.

**Fala:** "Para achar o caminho mais rápido usamos o **algoritmo de Dijkstra**, o mesmo princípio dos aplicativos de GPS. Ele começa no local do chamado e vai 'espalhando como uma onda', sempre visitando o bairro mais próximo ainda não visitado. Usa o heap para escolher qual é esse bairro. **Nosso truque:** em vez de calcular a rota de cada ambulância até o chamado, calculamos **uma vez a partir do chamado e paramos na primeira ambulância livre que a onda encontrar**. Como a onda vai do mais perto ao mais longe, a primeira é a mais próxima."

### Slide 8 — Peça 4: Tabela hash (o cadastro)
**No slide:** Armário com gavetas etiquetadas por bairro, cada uma com as ambulâncias livres dentro.

**Fala:** "Durante a onda, precisamos perguntar toda hora: 'este bairro tem ambulância livre?'. Para responder instantaneamente usamos uma **tabela hash**, que funciona como um armário com gavetas etiquetadas: vou direto na gaveta do bairro, sem procurar em todas. Quando a ambulância sai, tiramos da gaveta; quando volta, recolocamos. Agora o Aluno 3 mostra o desempenho."

---

## 👤 PARTE 3 — Aluno 3: desempenho e demonstração

### Slide 9 — Complexidade (Big-O) em linguagem simples
**No slide:** Tabela:

| Operação | Custo |
|---|---|
| Registrar chamado | O(log n) |
| Escolher o mais urgente | O(1) |
| Achar ambulância + rota | O((V+E) log V) |
| Finalizar missão | O(1) |

**Fala:** "Big-O mostra **como o custo cresce quando o problema cresce**. Registrar chamado é O(log n): mesmo com milhões de chamados, quase não demora. Ver quem é o mais urgente é O(1): é só olhar o topo. Achar a rota custa mais, porque depende do tamanho do mapa — V bairros e E ruas — mas é a melhor forma conhecida para esse tipo de problema. A memória usada é proporcional ao tamanho do mapa, ou seja, cresce de forma linear."

### Slide 10 — Provamos com medições
**No slide:** 2 gráficos simples:
1. **Heap × lista comum** (16.000 chamados: 57 ms × 3.623 ms → **63× mais rápido**)
2. **Parada antecipada × calcular tudo** (2,5 ms × 105 ms por despacho → **41× mais rápido**)

**Fala:** "Não ficamos só na teoria: criamos um script que mede o tempo real. Comparamos nosso heap com uma lista comum onde procuramos o mais grave a cada vez. Com 16 mil chamados, o heap foi **63 vezes mais rápido**, e a diferença só aumenta quando cresce o número de chamados. Também medimos nosso truque de parar na primeira ambulância: num mapa de 10 mil bairros, o despacho levou **2,5 milissegundos contra 105**, cerca de **41 vezes mais rápido** do que calcular o mapa inteiro."

### Slide 11 — Como garantimos que está certo
**No slide:** ✅ 29 testes automáticos · ✅ Dijkstra conferido contra outro algoritmo (Floyd–Warshall) · ✅ Heap conferido contra o da biblioteca padrão do Python.

**Fala:** "Rápido não adianta se estiver errado. Fizemos 29 testes automáticos. Um deles compara nosso Dijkstra com um outro algoritmo, mais lento mas bem simples, em dezenas de mapas aleatórios, e as respostas são sempre iguais. O código é organizado em pastas por responsabilidade — estruturas, algoritmos, regras de negócio, interface e testes — e não usa nenhuma biblioteca externa."

### Slide 12 — 🖥️ DEMONSTRAÇÃO + Conclusão
**No slide:** "Demo ao vivo" → depois: *Aprendemos: a escolha certa da estrutura de dados muda a velocidade de "inviável" para "instantâneo".*

**Fala (demo):** Abra o terminal na pasta do projeto.

1. Rode `python -m samu` e aponte para:
   - **Etapa 1:** os 7 chamados chegam **fora de ordem** de gravidade.
   - **Etapa 2:** só 5 ambulâncias: foram atendidos primeiro os 2 críticos, depois os 2 graves, depois o moderado. Os dois **leves ficaram esperando**.
   - Mostre uma rota: *"Cavalhada → veio a SAMU-05 de Tristeza passando por Ipanema, 13 minutos"*.
   - **Etapa 3:** uma ambulância termina a missão e o próximo da fila (o leve que ligou **primeiro**, o do Tristeza, e não o da Cidade Baixa) é despachado.
2. (Opcional, ao vivo) Rode `python -m samu interactive` e digite:
   ```
   chamado critico bom fim
   despachar
   status
   finalizar samu-01
   ```
3. Rode `python -m unittest discover -s tests -t .` e mostre **OK**.

**Fala (conclusão):** "Resumindo: um **heap** organizou a urgência, um **grafo** representou a cidade, o **Dijkstra** achou o caminho mais rápido e uma **tabela hash** controlou as ambulâncias. Medimos e comprovamos que as escolhas valem a pena. Como evolução futura, daria para usar trânsito em tempo real e levar o paciente até o hospital mais próximo. Obrigado! Perguntas?"

---

## ❓ Perguntas prováveis da banca (e respostas curtas)

**Por que heap e não uma lista ordenada?**
Na lista ordenada, cada inserção custa O(n) (precisa deslocar elementos). No heap, O(log n). Medimos: com 16 mil chamados o heap foi 63× mais rápido.

**Por que não usar `heapq` do Python?**
O objetivo da disciplina é entender as estruturas, então implementamos o heap. Usamos o `heapq` só nos testes, para conferir se o nosso está correto.

**Por que Dijkstra funciona aqui? E se houvesse pesos negativos?**
Tempo de viagem nunca é negativo, e o Dijkstra exige isso. Por segurança, nosso grafo **rejeita** arestas negativas. Com pesos negativos precisaríamos do Bellman-Ford.

**Por que lista de adjacência e não matriz?**
Cidades são "esparsas": cada bairro liga a poucos outros. A lista gasta O(V+E) de memória; a matriz gastaria O(V²), quase tudo vazio.

**A "parada antecipada" muda o Big-O?**
No pior caso não (continua O((V+E) log V)), mas no caso típico explora só a vizinhança próxima. Medimos 41× de ganho.

**O que acontece se não houver ambulância livre?**
O chamado continua na fila, na mesma posição de prioridade, e é despachado quando uma ambulância ficar livre.

**Qual a limitação do sistema?**
Tempos fixos (sem trânsito real) e a ambulância volta à base em vez de ir ao hospital. São extensões naturais do projeto.

**O que é a tabela hash aqui?**
O `dict` do Python, que é uma tabela hash: acesso médio O(1). Usamos para achar ambulâncias livres por bairro e para o cadastro da frota.

---

## 🛠️ Checklist para montar o PowerPoint

- [ ] Slide 6 e 7: desenhar o **mesmo mini-mapa** (5–6 bairros) para a história ficar contínua.
- [ ] Slide 10: criar os gráficos de barras com os números do README (seção 5.2).
- [ ] Testar a demo no computador da apresentação **antes** (Python 3.10+ instalado, terminal na raiz do projeto).
- [ ] Ter um *print* do resultado da demo como plano B, caso o computador falhe.
- [ ] Todos os 3 integrantes devem falar (exigência das diretrizes).
