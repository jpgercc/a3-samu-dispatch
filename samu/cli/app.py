"""Interface de linha de comando: modo demonstração e modo interativo."""

from __future__ import annotations

import argparse
import unicodedata
from typing import Callable, Optional, Sequence

from samu.data import build_city_graph, build_fleet
from samu.domain import Dispatch, Severity
from samu.services import Dispatcher
from samu.structures import Graph

_SEVERITY_ALIASES = {
    "1": Severity.CRITICAL, "critico": Severity.CRITICAL,
    "2": Severity.SERIOUS, "grave": Severity.SERIOUS,
    "3": Severity.MODERATE, "moderado": Severity.MODERATE,
    "4": Severity.LIGHT, "leve": Severity.LIGHT,
}

HELP_TEXT = """Comandos:
  chamado <gravidade> <bairro>   ex.: chamado critico Bom Fim   (critico|grave|moderado|leve)
  despachar                      despacha todos os chamados possíveis
  finalizar <viatura>            ex.: finalizar SAMU-01
  status                         mostra fila e frota
  bairros                        lista os bairros do mapa
  ajuda | sair"""


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return decomposed.encode("ascii", "ignore").decode().lower().strip()


def resolve_location(city: Graph, text: str) -> str:
    """Aceita o nome do bairro sem se importar com acentos/maiúsculas."""
    wanted = _normalize(text)
    for node in city.nodes():
        if _normalize(str(node)) == wanted:
            return str(node)
    raise ValueError(f"bairro desconhecido: {text!r} (use 'bairros' para listar)")


def parse_severity(text: str) -> Severity:
    try:
        return _SEVERITY_ALIASES[_normalize(text)]
    except KeyError:
        raise ValueError("gravidade inválida (use critico, grave, moderado ou leve)") from None


def format_dispatch(dispatch: Dispatch) -> str:
    inc = dispatch.incident
    return (
        f"  [{inc.severity.label:<8}] Chamado #{inc.id} em {inc.location:<17} "
        f"<- {dispatch.ambulance_id} | ETA {dispatch.eta_minutes:>4.0f} min | "
        f"rota: {' -> '.join(dispatch.route)}"
    )


def run_demo(out: Callable[[str], None] = print) -> list[Dispatch]:
    """Cenário fixo que mostra prioridade, desempate FIFO e fila de espera."""
    dispatcher = Dispatcher(build_city_graph(), build_fleet())
    scenario = [
        ("Tristeza", Severity.LIGHT),
        ("Bom Fim", Severity.CRITICAL),
        ("Navegantes", Severity.MODERATE),
        ("Independência", Severity.SERIOUS),
        ("Azenha", Severity.CRITICAL),
        ("Cidade Baixa", Severity.LIGHT),
        ("Cavalhada", Severity.SERIOUS),
    ]
    out("=== 1) Chegada dos chamados (fora de ordem de gravidade) ===")
    for location, severity in scenario:
        incident = dispatcher.report_incident(location, severity)
        out(f"  Chamado #{incident.id}: {incident.location} ({severity.label})")

    out(f"\n=== 2) Despacho: {dispatcher.available_count} viaturas livres, "
        f"{dispatcher.pending_count} chamados na fila ===")
    first_round = dispatcher.dispatch_all()
    for dispatch in first_round:
        out(format_dispatch(dispatch))
    out(f"  -> Ainda aguardando: {dispatcher.pending_count} chamado(s) (viaturas esgotadas)")

    out("\n=== 3) SAMU-01 finaliza a missão e o próximo da fila é despachado ===")
    dispatcher.complete_mission(first_round[0].ambulance_id)
    second_round = dispatcher.dispatch_all()
    for dispatch in second_round:
        out(format_dispatch(dispatch))
    out(f"  -> Ainda aguardando: {dispatcher.pending_count} chamado(s)")
    return first_round + second_round


def run_interactive(
    input_fn: Callable[[str], str] = input, out: Callable[[str], None] = print
) -> None:
    city = build_city_graph()
    dispatcher = Dispatcher(city, build_fleet())
    out("SAMU Dispatch - modo interativo. Digite 'ajuda' para ver os comandos.")
    while True:
        try:
            line = input_fn("samu> ").strip()
        except EOFError:
            break
        if not line:
            continue
        command, _, rest = line.partition(" ")
        command = command.lower()
        try:
            if command in ("sair", "exit", "quit"):
                break
            elif command == "ajuda":
                out(HELP_TEXT)
            elif command == "bairros":
                out(", ".join(sorted(str(n) for n in city.nodes())))
            elif command == "chamado":
                sev_text, _, place = rest.strip().partition(" ")
                incident = dispatcher.report_incident(
                    resolve_location(city, place), parse_severity(sev_text)
                )
                out(f"Chamado #{incident.id} registrado: {incident.location} "
                    f"({incident.severity.label})")
            elif command == "despachar":
                dispatches = dispatcher.dispatch_all()
                for dispatch in dispatches:
                    out(format_dispatch(dispatch))
                if not dispatches:
                    out("Nada a despachar (fila vazia ou sem viaturas livres).")
            elif command == "finalizar":
                ambulance = dispatcher.complete_mission(rest.strip().upper())
                out(f"{ambulance.id} disponível em {ambulance.base}.")
            elif command == "status":
                out(f"Fila: {dispatcher.pending_count} chamado(s) | "
                    f"Viaturas livres: {dispatcher.available_count}")
                for amb in dispatcher.fleet():
                    out(f"  {amb.id} ({amb.base}): {amb.status.value}")
            else:
                out("Comando desconhecido. Digite 'ajuda'.")
        except (ValueError, KeyError) as error:
            out(f"Erro: {error.args[0] if error.args else error}")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="samu", description="Despacho inteligente de ambulâncias")
    parser.add_argument("mode", nargs="?", default="demo", choices=["demo", "interactive"])
    args = parser.parse_args(argv)
    if args.mode == "demo":
        run_demo()
    else:
        run_interactive()
    return 0
