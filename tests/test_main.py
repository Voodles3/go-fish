import runpy
from pathlib import Path

import pytest

from src import main as main_module


def test_main_prints_welcome_and_starts_input_loop(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    captured_engines = []
    monkeypatch.setattr(
        main_module,
        "handle_user_input",
        lambda engine: captured_engines.append(engine),
    )

    main_module.main()

    assert "Welcome to Go Fish!" in capsys.readouterr().out
    assert len(captured_engines) == 1
    assert captured_engines[0].config.computer_name == "Bot"


def test_main_module_entrypoint_runs_main(monkeypatch: pytest.MonkeyPatch) -> None:
    def stop_at_input(prompt: str) -> str:
        raise SystemExit

    monkeypatch.setattr("builtins.input", stop_at_input)

    with pytest.raises(SystemExit):
        runpy.run_path(str(Path(main_module.__file__)), run_name="__main__")
