import unittest
from crm_grafo_dijkstra import (
    GrafoCRM, Etapa, Transicao, Lead,
    dijkstra, todos_caminhos, construir_grafo_crm
)


class TestTarefa1_Grafo(unittest.TestCase):
    def setUp(self):
        self.grafo = GrafoCRM()

    def test_adicionar_etapa(self):
        self.grafo.adicionar_etapa("lead", "Captacao de Lead")
        self.assertIn("lead", self.grafo.nos)
        self.assertEqual(self.grafo.nos["lead"].nome, "Captacao de Lead")

    def test_adicionar_transicao(self):
        self.grafo.adicionar_etapa("a", "Etapa A")
        self.grafo.adicionar_etapa("b", "Etapa B")
        self.grafo.adicionar_transicao("a", "b", 10)
        vizinhos = self.grafo.vizinhos("a")
        self.assertEqual(len(vizinhos), 1)
        self.assertEqual(vizinhos[0], ("b", 10))

    def test_grafo_direcionado(self):
        self.grafo.adicionar_etapa("a", "A")
        self.grafo.adicionar_etapa("b", "B")
        self.grafo.adicionar_transicao("a", "b", 5)
        self.assertEqual(len(self.grafo.vizinhos("a")), 1)
        self.assertEqual(len(self.grafo.vizinhos("b")), 0)

    def test_grafo_crm_completo(self):
        grafo = construir_grafo_crm()
        etapas_esperadas = ["lead", "qualif", "contato", "agenda", "confirma", "atend", "pos", "contrato"]
        for etapa in etapas_esperadas:
            self.assertIn(etapa, grafo.nos)

    def test_transicoes_tem_custo_positivo(self):
        grafo = construir_grafo_crm()
        for t in grafo.transicoes:
            self.assertGreater(t.custo, 0)


class TestTarefa2_Dijkstra(unittest.TestCase):
    def setUp(self):
        self.grafo = construir_grafo_crm()

    def test_caminho_lead_confirmacao_existe(self):
        caminho, custo = dijkstra(self.grafo, "lead", "confirma")
        self.assertIsNotNone(caminho)
        self.assertIsNotNone(custo)
        self.assertEqual(caminho[0], "lead")
        self.assertEqual(caminho[-1], "confirma")

    def test_custo_eh_numero(self):
        _, custo = dijkstra(self.grafo, "lead", "confirma")
        self.assertIsInstance(custo, float)
        self.assertGreater(custo, 0)

    def test_caminho_mais_curto_que_forca_bruta(self):
        caminho_d, custo_d = dijkstra(self.grafo, "lead", "confirma")
        todos = todos_caminhos(self.grafo, "lead", "confirma")
        if todos:
            menor_custo_fb = min(custo for _, custo in todos)
            self.assertEqual(custo_d, menor_custo_fb)

    def test_caminho_sem_destino(self):
        caminho, custo = dijkstra(self.grafo, "lead", "inexistente")
        self.assertIsNone(caminho)
        self.assertIsNone(custo)

    def test_caminho_sem_origem(self):
        caminho, custo = dijkstra(self.grafo, "inexistente", "confirma")
        self.assertIsNone(caminho)
        self.assertIsNone(custo)

    def test_mesmo_origem_destino(self):
        caminho, custo = dijkstra(self.grafo, "lead", "lead")
        self.assertEqual(caminho, ["lead"])
        self.assertEqual(custo, 0)

    def test_caminho_lead_contrato_tambem_funciona(self):
        caminho, custo = dijkstra(self.grafo, "lead", "contrato")
        self.assertIsNotNone(caminho)
        self.assertIsNotNone(custo)
        self.assertEqual(caminho[0], "lead")
        self.assertEqual(caminho[-1], "contrato")


class TestTarefa3_Interpretacao(unittest.TestCase):
    def setUp(self):
        self.grafo = construir_grafo_crm()

    def test_caminho_tem_etapas_coerentes(self):
        caminho, _ = dijkstra(self.grafo, "lead", "confirma")
        self.assertEqual(caminho[0], "lead")
        self.assertEqual(caminho[-1], "confirma")
        self.assertGreaterEqual(len(caminho), 2)

    def test_custo_menor_que_soma_maxima(self):
        _, custo = dijkstra(self.grafo, "lead", "confirma")
        soma_total = sum(t.custo for t in self.grafo.transicoes)
        self.assertLess(custo, soma_total)


class TestClassesDados(unittest.TestCase):
    def test_etapa_hash(self):
        e1 = Etapa("a", "A")
        e2 = Etapa("a", "A diferente")
        self.assertEqual(hash(e1), hash(e2))
        self.assertEqual(e1, e2)

    def test_lead_normalizado(self):
        l = Lead(1, "Joao Silva", "(11) 98765-4321", "JOAO@EMAIL.COM", "123.456.789-00")
        nome, tel, email, cpf = l.normalizado()
        self.assertEqual(nome, "joao silva")
        self.assertEqual(tel, "11987654321")
        self.assertEqual(email, "joao@email.com")
        self.assertEqual(cpf, "12345678900")


if __name__ == '__main__':
    unittest.main(verbosity=2)
