# 🚑 SAMU Dispatch — Despacho Inteligente de Ambulâncias

Projeto A3 · Estruturas de Dados e Análise de Algoritmos · UniRitter

Sistema que recebe chamados de emergência, **prioriza pelos mais graves** e envia
a **ambulância disponível mais próxima** pelo menor caminho, usando estruturas de
dados e algoritmos implementados do zero (sem `heapq`, sem bibliotecas de grafos).

> Python 3.10+ · **zero dependências externas** · 29 testes automatizados

---

## 1. O problema

Uma central de emergência (estilo SAMU) recebe chamados em ordem aleatória de
gravidade e possui poucas viaturas. A cada decisão ela precisa responder:

1. **Quem atender primeiro?** → o mais grave; em empate, quem ligou antes.
2. **Qual viatura enviar?** → a livre que chega mais rápido ao local.
3. **O que fazer se não há viatura livre?** → manter o chamado na fila, sem perder a ordem.

Escolher errado custa minutos que, em emergências, custam vidas. O mapa usado na
demonstração é uma versão **ilustrativa** de Porto Alegre (bairros e tempos
aproximados, não dados oficiais).

### Requisitos

| Dados processados | Operações necessárias |
|---|---|
| Chamados (local, gravidade) | Registrar chamado, consultar o mais urgente, removê-lo |
| Mapa (bairros e tempos de viagem) | Calcular menor tempo/rota entre dois pontos |
| Frota (viatura, base, status) | Buscar viaturas livres, marcar ocupada/livre |

## 2. Estruturas e algoritmos escolhidos

| Necessidade | Escolha | Por quê |
|---|---|---|
| Fila de chamados por gravidade | **Heap binário mínimo** (próprio) | Inserir e remover o mais urgente em O(log n). Uma lista ordenada custaria O(n) |
| Mapa da cidade | **Grafo ponderado** com lista de adjacência | Cidade é esparsa (E ≈ V); lista gasta O(V+E), matriz gastaria O(V²) |
| Rota mais rápida | **Dijkstra** com heap | Pesos (minutos) são não negativos → Dijkstra é ótimo e eficiente |
| Frota / viaturas livres por bairro | **Tabela hash** (`dict`) | Achar viaturas de um bairro e atualizar status em O(1) médio |

**Truque principal:** em vez de rodar Dijkstra *a partir de cada viatura*, rodamos **uma vez
a partir do chamado** e paramos assim que chegamos ao primeiro bairro que tenha viatura
livre. A primeira encontrada é, por construção do algoritmo, a mais próxima.

### Funcionamento lógico

```
report_incident(local, gravidade)          dispatch_next()
        │                                        │
        ▼                                        ▼
  Heap.push(gravidade, chamado)        Heap.peek() → chamado mais urgente
     O(log n)                                    │
                                                 ▼
                              Dijkstra(local do chamado) ── para na 1ª viatura livre
                              (consulta hash: "este bairro tem viatura livre?")
                                                 │
                                                 ▼
                              Heap.pop() + marca viatura ocupada → devolve Dispatch(rota, ETA)
```

## 3. Estrutura do projeto

```
samu-dispatch/
├── samu/                      # código-fonte (pacote)
│   ├── domain/models.py       # entidades: Incident, Ambulance, Severity, Dispatch
│   ├── structures/            # MinHeap e Graph (estruturas de dados)
│   ├── algorithms/dijkstra.py # algoritmo de menor caminho
│   ├── services/dispatcher.py # regras de negócio (orquestra tudo)
│   ├── data/porto_alegre.py   # mapa e frota de exemplo
│   └── cli/app.py             # interface de linha de comando
├── tests/
│   ├── unit/                  # testes isolados de cada peça
│   └── integration/           # cenário completo + CLI
├── benchmarks/run_benchmarks.py   # medições empíricas de desempenho
├── docs/APRESENTACAO.md       # roteiro da apresentação
└── pyproject.toml
```

Arquitetura em camadas, com dependências em uma só direção:
`cli → services → algorithms → structures` e `domain` compartilhado. As estruturas
não conhecem o domínio (o heap serve para qualquer coisa), o que as torna reutilizáveis e testáveis.

## 4. Como executar

Todos os comandos são rodados **na raiz do projeto**.

```bash
python -m samu                 # demonstração com cenário pronto
python -m samu interactive     # modo interativo (digite "ajuda")
python -m unittest discover -s tests -t . -v    # testes (29)
python -m benchmarks.run_benchmarks             # análise empírica (~1 min)
python -m benchmarks.run_benchmarks --quick     # versão rápida
```

(Opcional: `pip install -e .` cria o comando `samu`. Compatível com `pytest` se você preferir.)

Exemplo do modo interativo:

```
samu> chamado critico bom fim
Chamado #1 registrado: Bom Fim (CRÍTICO)
samu> despachar
  [CRÍTICO ] Chamado #1 em Bom Fim ... <- SAMU-01 | ETA 6 min | rota: Centro Histórico -> Bom Fim
samu> finalizar SAMU-01
```

---

## 5. Análise de desempenho e complexidade

Notação: **n** = chamados na fila · **V** = bairros (vértices) · **E** = ruas (arestas) · **F** = viaturas.

### 5.1 Complexidade teórica

| Operação | Tempo | Espaço extra | Justificativa |
|---|---|---|---|
| `MinHeap.push` | **O(log n)** | O(1) | Sobe no máximo a altura da árvore: ⌊log₂ n⌋ trocas |
| `MinHeap.pop` | **O(log n)** | O(1) | Desce no máximo a altura da árvore |
| `MinHeap.peek` | **O(1)** | O(1) | Mínimo está sempre na posição 0 |
| `Graph.add_edge` | O(1) médio | O(1) | Inserção em dicionário (hash) |
| `Graph.neighbors(u)` | O(grau(u)) | O(1) | Itera o dicionário do nó |
| `Dijkstra` | **O((V + E) log V)** | **O(V + E)** | Ver 5.2 |
| `report_incident` | **O(log n)** | O(1) | Um `push` no heap |
| `dispatch_next` | **O((V + E) log V)** pior caso | O(V + E) | Um Dijkstra + um `pop` O(log n) |
| `complete_mission` | **O(1)** médio | O(1) | Operações em hash |
| `dispatch_all` (k despachos) | O(k · (V + E) log V) | O(V + E) | k execuções de `dispatch_next` |

**Por que Dijkstra é O((V + E) log V)?** Cada vértice é finalizado uma vez. Cada aresta
é relaxada no máximo uma vez (no momento em que seu vértice de origem é finalizado) e uma
relaxação bem-sucedida faz um `push` O(log E) = O(log V) (pois E ≤ V²). Com a
"remoção preguiçosa" (entradas velhas ficam no heap e são ignoradas), o heap tem no
máximo E entradas. Total: V pops + E pushes → O((V + E) log V). O espaço é dominado
pelos dicionários de distâncias/predecessores O(V) e pelo heap O(E).

**Parada antecipada.** No pior caso (nenhuma viatura perto) continua O((V + E) log V), mas
na prática o algoritmo só explora os bairros *mais próximos do que a viatura mais próxima*.
Como as viaturas ficam espalhadas, isso é uma pequena fração do mapa (ver 5.3, teste 5).

**Alternativas descartadas e seus custos**

| Alternativa | Custo | Problema |
|---|---|---|
| Lista com busca linear do mais grave | O(n) por remoção → O(n²) total | Não escala (teste 2) |
| Dijkstra com vetor em vez de heap | O(V²) | Ruim em grafos esparsos como mapas urbanos |
| Dijkstra a partir de cada viatura | F × O((V+E) log V) | Repete trabalho; nossa versão roda 1× |
| Floyd–Warshall (todos os pares) | O(V³) tempo, O(V²) espaço | Exagero: só precisamos de 1 origem |
| Matriz de adjacência | O(V²) espaço | Mapa de cidade é esparso (E ≈ 4V) |

### 5.2 Resultados empíricos

Rode `python -m benchmarks.run_benchmarks` para reproduzir. A técnica: se
`T(n) ≈ c · f(n)`, então **T(n)/f(n) deve ficar aproximadamente constante**. As medições
abaixo (melhor de 3 execuções, semente fixa) foram feitas em CPython 3.12; os valores
absolutos mudam de máquina para máquina, mas o **formato da curva** não.

**Teste 1 — MinHeap: n inserções + n remoções (esperado O(n log n))**

| n | tempo (ms) | ns por (n·log₂n) |
|---:|---:|---:|
| 5.000 | 14,7 | 238 |
| 10.000 | 33,8 | 254 |
| 20.000 | 109,4 | 383 |
| 40.000 | 190,5 | 312 |
| 80.000 | 470,5 | 361 |
| 160.000 | 1.150,4 | 416 |

Quando n cresce **32×**, o esperado para O(n log n) é ≈ **45×** (32 × a razão dos logs,
log₂160.000 / log₂5.000 ≈ 1,41). Medimos ≈ **78×**. O excesso (~1,7×) vem de efeitos de
cache de memória e do coletor de lixo do Python, e continua muito longe dos ~1.000× que um
algoritmo O(n²) produziria. A coluna normalizada varia menos de 2× em toda a faixa.

**Teste 2 — Heap × lista com busca linear (fila de chamados)**

| chamados | heap (ms) | lista (ms) | lista/heap |
|---:|---:|---:|---:|
| 1.000 | 2,4 | 13,1 | 5,5× |
| 2.000 | 5,3 | 53,3 | 10,1× |
| 4.000 | 11,6 | 217,4 | 18,7× |
| 8.000 | 25,2 | 858,4 | 34,1× |
| 16.000 | 57,0 | 3.623,3 | 63,6× |

Dobrando n, o heap ~dobra (O(n log n)) e a lista **quadruplica** (O(n²)). A vantagem
do heap cresce a cada linha — é a justificativa prática da escolha.

**Teste 3 — Dijkstra completo, grafo aleatório com E ≈ 4V (esperado O((V+E) log V))**

| V | E | tempo (ms) | ns por ((V+E)·log₂V) |
|---:|---:|---:|---:|
| 2.000 | 15.946 | 12,5 | 63 |
| 4.000 | 31.974 | 31,0 | 72 |
| 8.000 | 63.956 | 70,5 | 76 |
| 16.000 | 127.964 | 169,9 | 85 |
| 32.000 | 255.956 | 422,4 | 98 |
| 64.000 | 511.952 | 1.015,0 | 110 |

Com V 32× maior, o esperado para O((V+E) log V) é ≈ **47×** (32 × 1,46). Medimos ≈ **81×**,
o mesmo excesso de ~1,7× por cache/alocação de memória. Uma solução O(V²) teria crescido ~1.000×.

**Teste 4 — Memória de pico do Dijkstra (esperado O(V + E))**

| V | pico (KiB) | bytes por V |
|---:|---:|---:|
| 2.000 | 444,6 | 228 |
| 4.000 | 828,0 | 212 |
| 8.000 | 2.173,0 | 278 |
| 16.000 | 3.729,5 | 239 |
| 32.000 | 9.264,3 | 297 |
| 64.000 | 15.828,3 | 253 |

Bytes por vértice fica em ~210–300 (oscilação vem do redimensionamento dos
dicionários, que dobram de tamanho por etapas) — **crescimento linear**, não quadrático.

**Teste 5 — Despacho completo: parada antecipada × Dijkstra completo**
(300 chamados, mapa de 10.000 bairros, 40 viaturas)

| Estratégia | Tempo total | Por despacho |
|---|---:|---:|
| Com parada antecipada (nossa) | 758 ms | 2,5 ms |
| Dijkstra completo + escolher a menor | 31.450 ms | 104,8 ms |
| **Ganho** | | **≈ 41×** |

Não muda o pior caso teórico, mas muda drasticamente o caso típico.

### 5.3 Garantia de correção (além de desempenho)

- **Oráculo independente:** o Dijkstra é comparado com **Floyd–Warshall** (força bruta
  O(V³)) em 30 grafos aleatórios, para todos os pares de nós.
- **Heap:** comparado com `heapq` da biblioteca padrão em 5.000 operações
  intercaladas aleatórias (usado **somente nos testes**, nunca no código do sistema).
- **Regras de negócio:** prioridade, desempate FIFO, viatura mais próxima, fila sem
  viaturas, nós inalcançáveis, validações de entrada.

### 5.4 Limitações e trabalhos futuros

- Tempos de viagem são **estáticos** (sem trânsito em tempo real).
- Após a missão a viatura volta à *base*; um modelo real a levaria ao hospital.
- Um chamado em local inalcançável por qualquer viatura fica na fila (não bloqueia a lógica, mas não é despachado).
- Melhorias possíveis: A\* com heurística geográfica, *decrease-key* no heap
  (evita entradas obsoletas), múltiplas viaturas por chamado grave, reordenar a fila
  quando a gravidade de um chamado muda.

## 6. Padrões e boas práticas aplicados

- **Separação em camadas / responsabilidade única** (SRP): cada módulo tem um motivo para mudar.
- **Injeção de dependência:** `Dispatcher(city, ambulances)` recebe o mapa e a frota; os testes usam mapas minúsculos.
- **Objetos de valor imutáveis** (`@dataclass(frozen=True)`) para `Incident` e `Dispatch`.
- **Tipagem estática** (PEP 484) e **docstrings** (PEP 257); estilo **PEP 8**.
- **Pirâmide de testes:** unitários rápidos + integração; testes por oráculo/propriedade.
- **Estruturas genéricas** (`MinHeap[T]`) independentes do domínio.
- **Sem dependências externas** → qualquer máquina com Python 3.10+ executa.

## 7. Checklist das diretrizes

| Exigência do PDF | Onde está |
|---|---|
| Problema real e original, requisitos | Seção 1 |
| Estruturas/algoritmos justificados, lógica da solução | Seção 2 |
| Código completo, comentado, executável | `samu/` |
| Complexidade Big-O de tempo e espaço + resultados empíricos | Seção 5 |
| Slides/roteiro, todos apresentam, demonstração prática | `docs/APRESENTACAO.md` · `python -m samu` |
| Instruções de compilação e testes | Seção 4 |
