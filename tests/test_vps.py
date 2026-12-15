import pytest
import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----


def test_round_up_kg_minimum_and_whole_numbers():
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_chargeable_weight_uses_higher_weight():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_includes_slab_start():
    assert [billing.discount_percent(a) for a in (4999, 5000, 19999, 20000)] == [0, 5, 5, 10]


def test_add_line_starts_new_list_each_time():
    billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]


def test_invoice_total_counts_every_line():
    result = billing.invoice_total([{"amount": 3000}, {"amount": 2500}])
    assert result == {"subtotal": 5500, "discount": 275, "gst": 940, "total": 6165}
    assert billing.invoice_total([{"amount": 4000}])["total"] == 4720
    assert billing.invoice_total([]) == {"subtotal": 0, "discount": 0, "gst": 0, "total": 0}


# ---- algorithms.py ----
def test_binary_search_missing_and_empty():
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], 4) == -1
    assert algorithms.binary_search([], 5) == -1
    assert algorithms.binary_search([3, 8, 15, 21, 34, 55], 55) == 5


def test_merge_sort_is_stable_and_keeps_input():
    data = [("VPS1003", "Karur"), ("VPS1001", "Madurai"), ("VPS1011", "Madurai")]
    result = algorithms.merge_sort(data, key=lambda r: r[1])
    assert [r[0] for r in result] == ["VPS1003", "VPS1001", "VPS1011"]
    numbers = [42, 7, 19, 7, 3, 25]
    assert algorithms.merge_sort(numbers) == [3, 7, 7, 19, 25, 42]
    assert numbers == [42, 7, 19, 7, 3, 25]


def test_find_duplicates_and_top_k():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    parcels = [("VPS1003", 12), ("VPS1012", 18.4), ("VPS1013", 12), ("VPS1002", 0.8)]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert len(algorithms.top_k_heaviest(parcels, 99)) == 4


def _graph():
    return vps.load_graph("data/roads.csv")


def test_shortest_route_cases():
    graph = _graph()
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165, ["Tiruchirappalli", "Dindigul", "Madurai"])
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])


def test_shortest_route_unknown_town():
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(_graph(), "Trichy", "Madurai")


# ---- models.py ----
def test_charges_for_all_services():
    assert models.make_parcel("VPS1002", "K", "T", 0.8, " Express ").charge() == 90
    fragile = models.make_parcel("VPS1003", "A", "K", 12, "fragile")
    assert fragile.charge() == 305
    assert isinstance(fragile, models.StandardParcel)


@pytest.mark.parametrize("pid, weight", [
    ("VPS12", 1), ("VPS1001", 0), ("VPS1001", 30.5), ("VPS1001", -2),
    ("VPS1001", True), ("VPS1001", "5"),
])
def test_parcel_rejects_bad_input(pid, weight):
    with pytest.raises(ValueError):
        models.StandardParcel(pid, "A", "B", weight)


def test_unknown_service():
    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1001", "A", "B", 1, "overnight")


def test_status_changes_and_errors():
    p = models.make_parcel("VPS1001", "A", "B", 2.5, "standard")
    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()
    for _ in range(3):
        p.advance()
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]
    with pytest.raises(models.InvalidStatusError):
        p.advance()


def test_hub_revenue_duplicates_and_status_counts():
    hub = models.Hub("Trichy")
    for args in [("VPS1001", "A", "Madurai", 2.5, "standard"),
                 ("VPS1002", "B", "Thanjavur", 0.8, "express"),
                 ("VPS1003", "C", "Karur", 12, "fragile")]:
        hub.add(models.make_parcel(*args))
    assert len(hub) == 3
    assert hub.total_revenue() == 495
    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "B", "X", 1, "standard"))
    assert hub.find("VPS9999") is None
    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}
    assert [p.parcel_id for p in hub.parcels_for("Karur")] == ["VPS1003"]


# ---- vps.py ----
def test_load_bookings_rejected_lines():
    hub, rejected = vps.load_bookings("data/bookings.csv")
    assert len(hub) == 11
    assert [r["line"] for r in rejected] == [5, 9, 10, 12, 13, 18, 20]
    assert hub.find("VPS1003").sender == "Arul Pharma"


def test_summary_prints_four_lines(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines == ["Valid bookings: 11", "Rejected rows: 7", "Total charge: Rs 2085",
                     "By service: express=4, fragile=3, standard=4"]


def test_export_creates_folder_and_json(tmp_path):
    import json
    target = tmp_path / "out" / "report.json"
    assert vps.main(["export", "data/bookings.csv", str(target)]) == 0
    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["valid_count"] == 11 and data["total_charge"] == 2085
    assert data["parcels"][0]["parcel_id"] == "VPS1001"


def test_route_command_outputs(capsys):
    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert "Tiruchirappalli -> Dindigul -> Madurai (165 km)" in capsys.readouterr().out
    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert "No route from Tiruchirappalli to Rameswaram" in capsys.readouterr().out


def test_cli_errors_go_to_stderr(capsys):
    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    assert "Error: Unknown town: Trichy" in capsys.readouterr().err
    assert vps.main(["summary", "missing.csv"]) == 1
    assert "Error: file not found: missing.csv" in capsys.readouterr().err
