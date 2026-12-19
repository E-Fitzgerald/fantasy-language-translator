from fantasy_lang import cli


def test_main_prints_deprecation_notice(monkeypatch, capsys):
    monkeypatch.setattr(cli, "run_menu", lambda lang: None)
    cli.main()
    assert "deprecated" in capsys.readouterr().err
    assert "fantasy-lang-ui" in cli.DEPRECATION_MESSAGE
