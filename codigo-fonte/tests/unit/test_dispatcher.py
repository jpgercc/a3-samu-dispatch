import unittest

from samu.domain import Ambulance, AmbulanceStatus, Severity
from samu.services import Dispatcher
from samu.structures import Graph


def line_city() -> Graph:
    """A --2-- B --3-- C --4-- D"""
    g = Graph()
    g.add_edge("A", "B", 2)
    g.add_edge("B", "C", 3)
    g.add_edge("C", "D", 4)
    return g


class DispatcherTest(unittest.TestCase):
    def test_most_severe_first_then_fifo(self):
        d = Dispatcher(line_city(), [Ambulance("V1", "A"), Ambulance("V2", "D")])
        d.report_incident("B", Severity.LIGHT)       # #1
        d.report_incident("B", Severity.CRITICAL)    # #2
        d.report_incident("C", Severity.CRITICAL)    # #3
        order = [x.incident.id for x in d.dispatch_all()]
        self.assertEqual(order[:2], [2, 3])           # críticos primeiro, FIFO entre eles
        self.assertEqual(d.pending_count, 1)          # o leve espera

    def test_chooses_nearest_available_ambulance(self):
        d = Dispatcher(line_city(), [Ambulance("PERTO", "B"), Ambulance("LONGE", "D")])
        dispatch = None
        d.report_incident("A", Severity.SERIOUS)
        dispatch = d.dispatch_next()
        self.assertEqual(dispatch.ambulance_id, "PERTO")
        self.assertEqual(dispatch.eta_minutes, 2)
        self.assertEqual(dispatch.route, ["B", "A"])  # da viatura até o chamado

    def test_busy_ambulance_is_skipped(self):
        d = Dispatcher(line_city(), [Ambulance("PERTO", "B"), Ambulance("LONGE", "D")])
        d.report_incident("A", Severity.CRITICAL)
        d.report_incident("A", Severity.CRITICAL)
        first, second = d.dispatch_all()
        self.assertEqual((first.ambulance_id, second.ambulance_id), ("PERTO", "LONGE"))
        self.assertEqual(second.eta_minutes, 9)

    def test_no_ambulance_keeps_incident_in_queue(self):
        d = Dispatcher(line_city(), [Ambulance("V1", "A")])
        d.report_incident("B", Severity.LIGHT)
        d.report_incident("C", Severity.LIGHT)
        self.assertEqual(len(d.dispatch_all()), 1)
        self.assertIsNone(d.dispatch_next())
        self.assertEqual(d.pending_count, 1)

    def test_complete_mission_frees_ambulance(self):
        d = Dispatcher(line_city(), [Ambulance("V1", "A")])
        d.report_incident("C", Severity.LIGHT)
        d.report_incident("D", Severity.LIGHT)
        d.dispatch_all()
        self.assertEqual(d.available_count, 0)
        ambulance = d.complete_mission("V1")
        self.assertEqual(ambulance.status, AmbulanceStatus.AVAILABLE)
        self.assertEqual(d.dispatch_next().incident.location, "D")

    def test_validation_errors(self):
        d = Dispatcher(line_city(), [Ambulance("V1", "A")])
        with self.assertRaises(ValueError):
            d.report_incident("NAO_EXISTE", Severity.LIGHT)
        with self.assertRaises(KeyError):
            d.complete_mission("XX")
        with self.assertRaises(ValueError):
            d.complete_mission("V1")  # não está em atendimento
        with self.assertRaises(ValueError):
            Dispatcher(line_city(), [Ambulance("V1", "A"), Ambulance("V1", "B")])
        with self.assertRaises(ValueError):
            Dispatcher(line_city(), [Ambulance("V9", "NOWHERE")])

    def test_unreachable_ambulance_is_not_dispatched(self):
        city = line_city()
        city.add_node("ILHA")
        d = Dispatcher(city, [Ambulance("V1", "A")])
        d.report_incident("ILHA", Severity.CRITICAL)
        self.assertIsNone(d.dispatch_next())
        self.assertEqual(d.pending_count, 1)


if __name__ == "__main__":
    unittest.main()
