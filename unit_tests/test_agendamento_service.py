from datetime import datetime

from src.modules.agendamento import AgendamentoService


def test_buscar_agendamentos_applies_filters_and_maps_model_fields():
    timestamp = datetime(2026, 12, 3, 10, 30)
    row = (
        12,
        7,
        "Atendimento",
        4,
        9,
        2,
        timestamp,
        "Atendido",
        "Sim",
        "P-01",
        True,
        1,
        "observação",
    )

    class FakeDatabase:
        def execute_query(self, query, params, fetch_all):
            self.query = query
            self.params = params
            assert fetch_all is True
            return ([], [row])

    database = FakeDatabase()
    result = AgendamentoService(database).buscar_agendamentos(
        id_pessoa=7,
        status="Atendido",
        id_evento=4,
    )

    assert database.params == (7, "Atendido", 4)
    assert "id_pessoa = %s AND status = %s AND id_evento = %s" in database.query
    assert len(result) == 1
    assert result[0].id == 12
    assert result[0].id_pessoa == 7
    assert result[0].id_evento == 4
    assert result[0].compareceu == "Sim"
    assert result[0].data_hora == timestamp
