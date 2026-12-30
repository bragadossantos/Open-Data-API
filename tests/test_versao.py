import re

from app import __version__


def test_versao_segue_o_versionamento_semantico() -> None:
    assert re.fullmatch(r"\d+\.\d+\.\d+", __version__)
