import json

from conftest import SETID, VERSION

from precheck.cli import main


def test_check_in_rules_mode_writes_report_and_vault_payload(data_root, piece_pdf, tmp_path, capsys):
    out, vault = tmp_path / "report.json", tmp_path / "vault.json"
    code = main(["check", str(piece_pdf), "--setid", SETID, "--version", str(VERSION), "--mode", "rules",
                 "--out", str(out), "--vault-out", str(vault), "--quiet"])
    assert code == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["run"]["mode"] == "rules" and report["claims"]
    assert json.loads(vault.read_text(encoding="utf-8"))["api_version"] == "v26.3"
    assert "NIKTIMVO label v5" in capsys.readouterr().out


def test_check_reports_missing_labels_cleanly(data_root, piece_pdf, capsys):
    assert main(["check", str(piece_pdf), "--setid", SETID, "--version", "99", "--mode", "rules"]) == 1
    assert "error:" in capsys.readouterr().err


def test_label_and_parity_commands(data_root, tmp_path, capsys):
    assert main(["label", SETID, "--version", str(VERSION)]) == 0
    assert json.loads(capsys.readouterr().out)["brand"] == "NIKTIMVO"
    target = tmp_path / "parity.json"
    assert main(["parity", "--out", str(target)]) == 0
    parity = json.loads(target.read_text(encoding="utf-8"))
    assert parity["tokenizer"]["cases"][0]["tokens"][0] == "niktimvo" and parity["measurements"]
