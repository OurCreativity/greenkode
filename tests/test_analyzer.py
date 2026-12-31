"""Tes untuk pemeriksa kode (analyzer) dan penghitung emisi (engine)."""

from pathlib import Path

import pytest

from greenkode.analyzer import CodeInspector
from greenkode.engine import GreenEngine

TESTS = Path(__file__).parent


def temuan(sumber):
    """Kembalikan daftar (id aturan, nomor baris) dari hasil pemeriksaan."""
    return [(t["id"], t["line"]) for t in CodeInspector(str(sumber)).analyze()]


def test_kode_boros_ketahuan():
    # Perulangan di dalam perulangan ada di baris 8.
    assert ("GK001", 8) in temuan(TESTS / "scenarios" / "dirty_code.py")


def test_kode_hemat_lolos():
    assert temuan(TESTS / "scenarios" / "green_code.py") == []


def test_contoh_yang_ditandai_harus_ketahuan():
    # Berkas ini berisi contoh pola boros dan pasangannya yang hemat.
    ids = [id_ for id_, _ in temuan(TESTS / "test_analyzer_phase1.py")]
    assert ids.count("GK001") == 1
    assert ids.count("GK003") == 1
    assert ids.count("GK004") == 1


@pytest.mark.parametrize("kode", ["import pandas", "from numpy import array"])
def test_import_berat_ketahuan(kode):
    assert temuan(kode) == [("GK002", 1)]


def test_kode_salah_ketik_dilaporkan_bukan_crash():
    assert temuan("def rusak(:")[0][0] == "ERR"


def test_mode_simulasi_menghitung_emisi():
    engine = GreenEngine()
    engine.start_tracking(simulate=True)
    engine.metrics["start_time"] -= 3600  # anggap sudah jalan satu jam
    hasil = engine.stop_tracking()

    # 30 watt selama satu jam = 0,03 kWh, dikali 0,475 kg CO2 per kWh.
    assert hasil["simulated"] is True
    assert hasil["cpu_energy"] == pytest.approx(0.03, rel=1e-2)
    assert hasil["emissions_kg"] == pytest.approx(0.01425, rel=1e-2)


@pytest.mark.parametrize(
    "gram, nilai",
    [(0, "A+"), (0.0005, "A"), (0.005, "B"), (0.05, "C"), (0.5, "D"), (1, "F")],
)
def test_nilai_emisi(gram, nilai):
    assert GreenEngine().get_grade(gram) == nilai
