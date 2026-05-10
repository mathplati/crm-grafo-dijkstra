from typing import Dict, List, Tuple, Optional, Set
from dataclasses import dataclass
from heapq import heappush, heappop
import json


@dataclass
class Etapa:
    id: str
    nome: str
    descricao: str = ""

    def __hash__(self):
        return hash(self.id)

    def __eq__(self, other):
        if isinstance(other, Etapa):
            return self.id == other.id
        return False


@dataclass
class Transicao:
    origem: str
    destino: str
    custo: float
    descricao: str = ""


@dataclass
class Lead:
    id: int
    nome: str
    telefone: str
    email: str
    cpf: str
    canal_entrada: str = ""
    procedimento_interesse: str = ""
    medico_preferencia: str = ""

    def normalizado(self):
        return (
            self.nome.lower().strip(),
            ''.join(filter(str.isdigit, self.telefone)),
            self.email.lower().strip(),
            ''.join(filter(str.isdigit, self.cpf)),
        )


class GrafoCRM:
    def __init__(self):
        self.nos: Dict[str, Etapa] = {}
        self.adjacencias: Dict[str, List[Tuple[str, float]]] = {}
        self.transicoes: List[Transicao] = []

    def adicionar_etapa(self, id_etapa: str, nome: str, descricao: str = "") -> None:
        if id_etapa not in self.nos:
            self.nos[id_etapa] = Etapa(id_etapa, nome, descricao)
            self.adjacencias[id_etapa] = []

    def adicionar_transicao(self, origem: str, destino: str, custo: float, descricao: str = "") -> None:
        if origem in self.nos and destino in self.nos:
            self.adjacencias[origem].append((destino, custo))
            self.transicoes.append(Transicao(origem, destino, custo, descricao))

    def vizinhos(self, id_etapa: str) -> List[Tuple[str, float]]:
        return self.adjacencias.get(id_etapa, [])

    def exportar_json(self) -> str:
        dados = {
            "nos": [
                {"id": n.id, "nome": n.nome, "descricao": n.descricao}
                for n in self.nos.values()
            ],
            "arestas": [
                {"origem": t.origem, "destino": t.destino, "custo": t.custo, "descricao": t.descricao}
                for t in self.transicoes
            ]
        }
        return json.dumps(dados, indent=2, ensure_ascii=False)


def dijkstra(grafo: GrafoCRM, origem: str, destino: str) -> Tuple[Optional[List[str]], Optional[float]]:
    if origem not in grafo.nos or destino not in grafo.nos:
        return None, None

    distancias: Dict[str, float] = {no: float('inf') for no in grafo.nos}
    distancias[origem] = 0.0

    anterior: Dict[str, Optional[str]] = {no: None for no in grafo.nos}

    heap: List[Tuple[float, str]] = []
    heappush(heap, (0.0, origem))

    visitados: Set[str] = set()

    while heap:
        dist_atual, no_atual = heappop(heap)

        if no_atual in visitados:
            continue
        visitados.add(no_atual)

        if no_atual == destino:
            break

        for vizinho, peso in grafo.vizinhos(no_atual):
            nova_dist = distancias[no_atual] + peso

            if nova_dist < distancias[vizinho]:
                distancias[vizinho] = nova_dist
                anterior[vizinho] = no_atual
                heappush(heap, (nova_dist, vizinho))

    if distancias[destino] == float('inf'):
        return None, None

    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        atual = anterior[atual]
    caminho.reverse()

    return caminho, distancias[destino]


def todos_caminhos(grafo: GrafoCRM, origem: str, destino: str,
                   caminho_atual: List[str] = None,
                   visitados: Set[str] = None) -> List[Tuple[List[str], float]]:
    if caminho_atual is None:
        caminho_atual = []
    if visitados is None:
        visitados = set()

    caminho_atual = caminho_atual + [origem]
    visitados = visitados | {origem}

    if origem == destino:
        return [(caminho_atual, 0.0)]

    caminhos = []
    for vizinho, peso in grafo.vizinhos(origem):
        if vizinho not in visitados:
            sub_caminhos = todos_caminhos(grafo, vizinho, destino, caminho_atual, visitados)
            for sub_caminho, sub_custo in sub_caminhos:
                caminhos.append((sub_caminho, peso + sub_custo))

    return caminhos


def construir_grafo_crm() -> GrafoCRM:
    grafo = GrafoCRM()

    etapas = [
        ("lead", "Captacao de Lead", "Lead chega via Instagram, Facebook, Google, TikTok"),
        ("qualif", "Qualificacao", "Analise inicial do lead: interesse, procedimento, medico preferido"),
        ("contato", "Primeiro Contato", "Ligacao/WhatsApp para entender necessidades"),
        ("agenda", "Agendamento", "Marcacao de consulta ou procedimento"),
        ("confirma", "Confirmacao", "Confirmacao de presenca 24h antes"),
        ("atend", "Atendimento", "Consulta/procedimento realizado no hospital"),
        ("pos", "Pos-Atendimento", "Acompanhamento, feedback, proximos passos"),
        ("contrato", "Fechamento", "Contrato fechado, paciente convertido"),
    ]

    for id_e, nome, desc in etapas:
        grafo.adicionar_etapa(id_e, nome, desc)

    transicoes = [
        ("lead", "qualif", 15, "Lead -> Qualificacao automatica"),
        ("lead", "contato", 45, "Lead -> Contato direto (mais lento)"),
        ("qualif", "contato", 20, "Qualificado -> Contato"),
        ("qualif", "agenda", 60, "Qualificado -> Agenda direta (arriscado)"),
        ("contato", "agenda", 30, "Contato -> Agenda"),
        ("contato", "qualif", 25, "Contato -> Requalificacao"),
        ("agenda", "confirma", 10, "Agenda -> Confirmacao"),
        ("agenda", "atend", 1440, "Agenda -> Atendimento (espera 24h)"),
        ("confirma", "atend", 60, "Confirmado -> Atendimento"),
        ("confirma", "agenda", 20, "Reagendamento"),
        ("atend", "pos", 30, "Atendimento -> Pos-atendimento"),
        ("atend", "contrato", 120, "Atendimento -> Fechamento direto"),
        ("pos", "contrato", 45, "Pos -> Fechamento"),
        ("pos", "agenda", 30, "Pos -> Novo agendamento"),
    ]

    for orig, dest, custo, desc in transicoes:
        grafo.adicionar_transicao(orig, dest, custo, desc)

    return grafo


def main():
    grafo = construir_grafo_crm()

    print("=" * 60)
    print("SISTEMA CRM - GRAFOS E DIJKSTRA (Sprint 4)")
    print("Hospital Sao Rafael | Dynamic Programming")
    print("=" * 60)

    print()
    print("[TAREFA 1] Grafo Direcionado:")
    print("-" * 50)
    print(grafo.exportar_json())

    print()
    print("[TAREFA 2] Dijkstra - Menor Caminho:")
    print("-" * 50)
    print("Origem: [lead] Captacao de Lead")
    print("Destino: [confirma] Confirmacao")
    print()

    origem = "lead"
    destino = "confirma"

    caminho, custo = dijkstra(grafo, origem, destino)

    if caminho and custo is not None:
        print("Caminho: " + " -> ".join(caminho))
        print("Custo total: " + str(custo))
    else:
        print("Caminho nao encontrado.")

    print()
    print("Validacao (forca bruta):")
    todos = todos_caminhos(grafo, origem, destino)
    todos_ordenados = sorted(todos, key=lambda x: x[1])
    print("Total de caminhos: " + str(len(todos_ordenados)))
    for i, (c, custo_c) in enumerate(todos_ordenados[:3], 1):
        print(str(i) + ". " + " -> ".join(c) + " | custo: " + str(custo_c))

    print()
    print("[TAREFA 3] Analise do Caminho:")
    print("-" * 50)

    if caminho:
        print("Caminho completo:")
        for i, etapa_id in enumerate(caminho):
            etapa = grafo.nos[etapa_id]
            print("  " + str(i+1) + ". [" + etapa_id + "] " + etapa.nome)

        print()
        print("Custo total: " + str(custo))
        print("Numero de etapas: " + str(len(caminho)))
        print("Numero de transicoes: " + str(len(caminho) - 1))

        print()
        print("Detalhamento das transicoes:")
        custo_acumulado = 0.0
        for i in range(len(caminho) - 1):
            origem_id = caminho[i]
            destino_id = caminho[i + 1]
            custo_trans = 0
            for t in grafo.transicoes:
                if t.origem == origem_id and t.destino == destino_id:
                    custo_trans = t.custo
                    break
            custo_acumulado += custo_trans
            print("  " + str(i+1) + ". [" + origem_id + "] -> [" + destino_id + "] | custo: " + str(custo_trans) + " | acumulado: " + str(custo_acumulado))

        print()
        print("Por que este fluxo e mais eficiente?")
        print("  - O algoritmo de Dijkstra garante o caminho de MENOR CUSTO.")
        print("  - Cada transicao foi escolhida para minimizar o tempo total.")
        print("  - O custo representa tempo de processamento + esforco operacional.")
        print("  - Ir direto de Lead para Contato (custo 45) e mais caro que")
        print("    Lead -> Qualificacao -> Contato (custo 15 + 20 = 35).")
        print("  - A qualificacao previa reduz o risco de agendar leads nao")
        print("    qualificados, economizando tempo da equipe.")

    print()
    print("=" * 60)
    print("Sistema funcionando corretamente!")
    print("=" * 60)


if __name__ == "__main__":
    main()
