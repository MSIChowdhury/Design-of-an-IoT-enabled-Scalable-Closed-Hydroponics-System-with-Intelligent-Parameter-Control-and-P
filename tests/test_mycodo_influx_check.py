import importlib

import pytest

fixture = importlib.import_module("scripts.106_mycodo_influx_check")


@pytest.mark.parametrize(("age", "range_text"), [
    (360, "range(start: -360s)"), (299.9, "range(start: -299s)"),
    (0, "range(start: -99999d)"), (None, "range(start: -99999d)"),
])
def test_unmodified_query_generation(age, range_text):
    queries = []
    with fixture.original_helper(lambda query: queries.append(query) or []) as helper:
        assert helper.read_influxdb_single("test", "pH", "0",
            measure="ion_concentration", duration_sec=age) == [None, None]
    assert len(queries) == 1
    assert range_text in queries[0]
    assert 'r["device_id"] == "test"' in queries[0]
    assert 'r["channel"] == "0"' in queries[0]
    assert 'r["measure"] == "ion_concentration"' in queries[0]
    assert queries[0].endswith("|> last()")


def test_database_csv_and_original_response_parsing():
    body = ('#datatype,string,long,dateTime:RFC3339,double\n'
            ',result,table,_time,_value\n'
            ',_result,0,2024-01-01T11:54:00Z,7.0\n')
    with fixture.original_helper(lambda query: fixture.parse_flux_csv(body)) as helper:
        assert helper.read_influxdb_single("test", "pH", "0", duration_sec=360) == [fixture.NOW-360, 7.0]
    assert fixture.parse_flux_csv("") == []


def test_fixture_preserves_point_identity_and_visibility():
    first = fixture.row(20, 7, "first")
    last = fixture.row(20, 8, "last")
    delayed = fixture.row(10, 9, "delayed", available_delay=100)
    assert fixture.visible_points([first, last, delayed]) == [last]
    assert len(fixture.fixture_cases()) == 20
    assert len({case["case"] for case in fixture.fixture_cases()}) == 20


def test_missing_image_identity_refuses_before_output(monkeypatch, tmp_path):
    monkeypatch.delenv("MYCODO_INFLUX_IMAGE_ID", raising=False)
    destination = tmp_path / "never_created"
    monkeypatch.setattr("sys.argv", ["fixture", "--out", str(destination)])
    with pytest.raises(SystemExit) as error:
        fixture.main()
    assert error.value.code == 2
    assert not destination.exists()
