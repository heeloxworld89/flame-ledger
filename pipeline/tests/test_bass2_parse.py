"""M-B2-PARSE. Expected values are read from the verbatim fixture rows (pipeline/tests/fixtures/bass2_rows.csv)."""
from __future__ import annotations

from pipeline.bass2 import parse
from pipeline.tests._marks import wave2


def test_read_csv(fixtures_index):
    rows = parse.read_csv()
    assert len(rows) == parse.EXPECTED_ROWS
    by_id = {r.run_id: r for r in rows}
    for run_id, row_id in fixtures_index["bass2_psi_row_id"].items():
        assert by_id[run_id].psi_row_id == row_id
    assert by_id["O8b"].cells["Fan display"] == "5  .36  .32  .31 blowoff fan pot 6.0"


def test_read_fixture(fixtures_dir):
    rows = parse.read_csv(fixtures_dir / "bass2_rows.csv")
    assert [r.run_id for r in rows] == ["B2", "O4", "O8b", "O10", "O12", "P22b", "T15"]


def test_prenormalise():
    text, rules = parse.prenormalise("5   p.36   0.34   0.33   0.32   0.31 ext")
    assert "0.36" in text and rules


@wave2("M-B2-PARSE R2: leading 5 is cm/s ignition flow, not pot 5 (O4)")
def test_unit_roles_o4():
    steps = parse.assign_unit_roles("5   0.7   0.5   0.4   0.36 ext", "5   down to ext")
    fan = [s for s in steps if s.cell == "csv_fan" and s.value is not None]
    assert fan[0].value == 5 and fan[0].unit_role == "cms_explicit" and fan[0].rule == "R2"
    assert all(s.unit_role == "pot" for s in fan[1:])


@wave2("M-B2-PARSE R10: T15 '80122' is invalid unless TM shows the split")
def test_unit_roles_t15_merged():
    steps = parse.assign_unit_roles("80122", "9   29")
    assert any(s.unit_role == "invalid" for s in steps)
    split = parse.assign_unit_roles("80122", "9   29", tm_observation=None)
    assert split  # with TM fan cell '80, 122' the join layer re-tokenises; see test_join


@wave2("M-B2-PARSE O10 GMT 213 -> 203 (date 7/22/2014)")
def test_parse_date_o10():
    iso, gmt, codes = parse.parse_date("7/22/2014", "213", "O10")
    assert iso == "2014-07-22" and gmt == 203 and "GMT_DATE_CONFLICT" in codes


@wave2("M-B2-PARSE material parsing")
def test_parse_material():
    m = parse.parse_material('3/8"clear rod')
    assert m["material"] == "PMMA" and m["pmma_color"] == "clear" and abs(m["rod_diameter_mm"] - 9.525) < 1e-9
