import json

import httpx
import pytest
import respx

from adanos_cli.main import main


@pytest.mark.parametrize(
    ("platform", "path_suffix"),
    [("reddit-stocks", "stocks/v1/trending/subreddits/tickers"),
     ("reddit-crypto", "crypto/v1/trending/subreddits/tokens")],
)
@respx.mock
def test_subreddit_history_from_cli(platform, path_suffix, isolated_config, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("ADANOS_API_KEY", "synthetic-test-key")
    route = respx.get(f"https://api.adanos.com/reddit/{path_suffix}").mock(
        return_value=httpx.Response(200, json=[])
    )
    endpoint = f"{platform}.trending.subreddits.{path_suffix.rsplit('/', 1)[-1]}"
    argv = ["--json", "endpoint", "call", endpoint, "--from", "2026-12-05", "--to", "2026-12-05",
            "--subreddits", "r/stocks,investing", "--limit", "1", "--offset", "0"]
    result = main(argv)
    captured = capsys.readouterr()
    assert result == 0, captured.err
    assert json.loads(captured.out)["data"] == []
    request = route.calls.last.request
    params = dict(request.url.params)
    assert params == {
        "from": "2026-12-05", "to": "2026-12-05", "subreddits": "r/stocks,investing", "limit": "1", "offset": "0",
    }
    assert request.headers["X-API-Key"] == "synthetic-test-key"
    (tmp_path / "subreddit-history.json").write_text(json.dumps({
        "argv": argv, "path": request.url.path, "params": params, "exit_code": result, "rows": [],
    }))
