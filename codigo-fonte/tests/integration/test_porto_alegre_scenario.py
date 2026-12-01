import unittest

from samu.cli.app import parse_severity, resolve_location, run_demo, run_interactive
from samu.data import build_city_graph
from samu.domain import Severity


class PortoAlegreScenarioTest(unittest.TestCase):
    def test_demo_dispatches_by_priority(self):
        dispatches = run_demo(out=lambda _: None)
        severities = [d.incident.severity for d in dispatches[:5]]
        self.assertEqual(severities, sorted(severities))   # nunca despacha menos grave antes
        self.assertEqual(len(dispatches), 6)               # 5 viaturas + 1 após finalizar missão

    def test_city_map_is_connected(self):
        from samu.algorithms import dijkstra
        city = build_city_graph()
        result = dijkstra(city, "Centro Histórico")
        self.assertEqual(len(result.distances), len(city))

    def test_location_and_severity_parsing(self):
        city = build_city_graph()
        self.assertEqual(resolve_location(city, "centro historico"), "Centro Histórico")
        self.assertEqual(parse_severity("Crítico"), Severity.CRITICAL)
        with self.assertRaises(ValueError):
            resolve_location(city, "Atlantis")

    def test_interactive_session(self):
        commands = iter(["chamado critico bom fim", "despachar", "status", "finalizar samu-01", "sair"])
        output: list[str] = []
        run_interactive(input_fn=lambda _: next(commands), out=output.append)
        text = "\n".join(output)
        self.assertIn("Chamado #1 registrado", text)
        self.assertIn("SAMU-01", text)


if __name__ == "__main__":
    unittest.main()
