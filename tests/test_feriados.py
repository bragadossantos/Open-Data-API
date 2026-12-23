from collections import Counter
from datetime import date

import holidays
import pytest

from app.feriados import Tipo, dias_do_ano, pascoa


@pytest.mark.parametrize(
    "esperada",
    [
        date(2019, 4, 21),
        date(2024, 3, 31),
        date(2025, 4, 20),
        date(2026, 4, 5),
        date(2027, 3, 28),
        date(2038, 4, 25),
    ],
)
def test_pascoa(esperada: date) -> None:
    assert pascoa(esperada.year) == esperada


def datas(ano: int, tipo: Tipo) -> list[date]:
    return [d.data for d in dias_do_ano(ano) if d.tipo is tipo]


def test_contagens_da_lei() -> None:
    contagens = Counter(d.tipo for d in dias_do_ano(2027))
    assert (contagens[Tipo.FERIADO], contagens[Tipo.CELEBRACAO]) == (12, 8)


def test_pontes_de_2027() -> None:
    assert datas(2027, Tipo.PONTE) == [
        date(2027, 2, 5),
        date(2027, 2, 8),
        date(2027, 3, 22),
        date(2027, 11, 1),
        date(2027, 11, 12),
    ]


def test_carnaval_e_sexta_feira_santa_de_2027() -> None:
    assert {date(2027, 2, 9), date(2027, 3, 26)} <= set(datas(2027, Tipo.FERIADO))


def test_ponte_do_ano_novo_cai_no_ano_anterior() -> None:
    # 1 de Janeiro de 2030 é terça-feira.
    assert date(2029, 12, 31) in datas(2029, Tipo.PONTE)


def test_nao_ha_ponte_num_dia_que_ja_e_feriado() -> None:
    for ano in range(2019, 2101):
        assert not set(datas(ano, Tipo.PONTE)) & set(datas(ano, Tipo.FERIADO))


def test_fim_de_semana_nao_passa_para_segunda() -> None:
    # 4 de Abril de 2027 é domingo.
    assert date(2027, 4, 5) not in [d.data for d in dias_do_ano(2027)]


def test_antes_de_2019_e_recusado() -> None:
    with pytest.raises(ValueError, match="2019"):
        dias_do_ano(2018)


@pytest.mark.parametrize("ano", range(2019, 2051))
def test_concorda_com_a_biblioteca_holidays(ano: int) -> None:
    nossas = {d.data for d in dias_do_ano(ano) if d.tipo is not Tipo.CELEBRACAO}
    assert nossas == set(holidays.country_holidays("AO", years=ano))
