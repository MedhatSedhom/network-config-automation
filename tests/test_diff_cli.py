from netauto.cli import main
from netauto.diff import config_diff, has_drift


def test_diff_ignores_comments_and_blank_lines():
    assert not has_drift("hostname a\n!\n\n", "! header\nhostname a\n")


def test_diff_shows_changes():
    out = config_diff("hostname a\nntp server 1.1.1.1\n", "hostname a\nntp server 2.2.2.2\n", "a")
    assert "-ntp server 1.1.1.1" in out and "+ntp server 2.2.2.2" in out


def test_cli_check_passes(capsys):
    assert main(["check"]) == 0
    assert "0 finding(s)" in capsys.readouterr().out


def test_cli_diff_detects_sample_drift(capsys):
    assert main(["diff", "--fail-on-drift"]) == 2
    out = capsys.readouterr().out
    assert "DRIFT yvr-core-rtr01" in out
    assert "OK    yvr-core-rtr02" in out
    assert "SKIP yvr-acc-sw02" in out


def test_cli_render(tmp_path, capsys):
    assert main(["render", "-o", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*.cfg"))) == 4
