# SmartParking AI — v0.1

Sistema inteligente de gerenciamento de estacionamento com algoritmo A* e interface gráfica moderna.

---

## Requisitos

- Python 3.10 ou superior
- pip

---

## Instalação e execução

```bash
# 1. Instale as dependências
pip install -r requirements.txt

# 2. Execute o sistema
python main.py
```

---

## Estrutura do projeto

```
smartparking_ai/
│
├── main.py                  # Ponto de entrada
├── requirements.txt
├── README.md
│
├── core/
│   ├── agent.py             # Agente inteligente + algoritmo A*
│   └── parking_map.py       # Mapa e estado do estacionamento
│
└── ui/
    └── app.py               # Interface gráfica (CustomTkinter)
```

---

## Como usar

1. Execute `python main.py`
2. Clique em **Encontrar Vaga**
3. O agente irá:
   - Perceber o estado do estacionamento
   - Selecionar a vaga mais próxima
   - Calcular o caminho via A*
   - Animar o veículo até a vaga
4. Clique em **↺ Reiniciar** para recomeçar

---

## Tecnologias de IA

| Componente | Tecnologia |
|---|---|
| Agente | Baseado em objetivos (goal-based) |
| Heurística | Distância Manhattan |
| Pathfinding | Algoritmo A* |
| Linguagem | Python 3.10+ |
| Interface | CustomTkinter |

---

## Como funciona o A*

O algoritmo A* combina:
- **g(n)**: custo real do caminho percorrido até o nó `n`
- **h(n)**: estimativa heurística (Distância Manhattan) do nó `n` até o destino
- **f(n) = g(n) + h(n)**: prioridade do nó na fila

A Distância Manhattan é ideal para grids ortogonais:
```
h(n) = |x_atual - x_destino| + |y_atual - y_destino|
```

---

## Legenda das células

| Cor | Significado |
|---|---|
| 🟩 Verde | Vaga livre |
| 🟥 Vermelho | Vaga ocupada |
| 🔵 Azul | Caminho calculado |
| 🟡 Amarelo | Veículo |
| 🟣 Roxo | Destino selecionado |
| 🟠 Laranja | Entrada |
| ⬛ Preto | Parede / bloqueio |

---

## Limitações (v0.1)

- Ambiente simulado (sem GPS ou hardware real)
- Sem integração com sensores IoT
- Plano único (sem múltiplos andares)
- Sem previsão de ocupação futura
