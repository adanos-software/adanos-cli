"""Run the CLI against a local HTTP server with stock API response contracts."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import subprocess
import sys
from threading import Thread
from urllib.parse import urlparse, parse_qs

import pytest


@pytest.fixture
def api_server():
    state = {"status": 200, "payload": {}, "paths": []}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            state["paths"].append(self.path)
            self.send_response(state["status"])
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(state["payload"]).encode())

        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}", state
        finally:
            server.shutdown()
            thread.join()


def run_cli(base_url, tmp_path, *args):
    env = {**os.environ, "ADANOS_API_KEY": "test-key", "ADANOS_BASE_URL": base_url,
           "ADANOS_CLI_DISABLE_UPDATE_CHECK": "1", "XDG_CONFIG_HOME": str(tmp_path / "config")}
    result = subprocess.run(
        [sys.executable, "-m", "adanos_cli", "--json", *args],
        env=env, text=True, capture_output=True, timeout=20,
    )
    (tmp_path / "cli-result.json").write_text(json.dumps({
        "command": [sys.executable, "-m", "adanos_cli", "--json", *args],
        "base_url": base_url, "returncode": result.returncode,
        "stdout": result.stdout, "stderr": result.stderr,
    }, indent=2))
    return result


@pytest.mark.parametrize("ticker,status,payload,message", [
    ("PTY", 404, {"detail": {"error_code": "unsupported_ticker", "message": "Unsupported ticker PTY."}}, "Unsupported ticker PTY."),
    ("BRK.B", 422, {"detail": [{"loc": ["path", "ticker"], "msg": "Invalid Graph key", "type": "string_pattern_mismatch"}]}, "Invalid Graph key"),
    ("BRK", 503, {"detail": "Polymarket identity lookup unavailable"}, "Polymarket identity lookup unavailable"),
])
def test_polymarket_errors_exit_nonzero_without_success_output(api_server, tmp_path, ticker, status, payload, message):
    base_url, state = api_server
    state.update(status=status, payload=payload)
    result = run_cli(base_url, tmp_path, "endpoint", "call", "polymarket-stocks.stock.mentions", "--ticker", ticker)
    assert result.returncode != 0
    assert result.stdout == ""
    error = json.loads(result.stderr)
    assert message in error["error"]["message"]
    assert urlparse(state["paths"][0]).path == f"/polymarket/stocks/v1/stock/{ticker}/mentions"


def test_polymarket_compare_preserves_graph_keys_and_nullable_metrics(api_server, tmp_path):
    base_url, state = api_server
    row = {"ticker": "PTY", "buzz_score": None, "trade_count": 0, "market_count": 0,
           "current_market_count": 0, "total_liquidity": 0.0, "trend_history": []}
    state["payload"] = {"period_days": 7, "stocks": [row]}
    result = run_cli(base_url, tmp_path, "compare", "BNY", "SAP.DE", "PTY", "--platform", "polymarket-stocks")
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""
    payload = json.loads(result.stdout)
    assert payload["data"]["stocks"][0]["buzz_score"] is None
    assert "company_name" not in payload["data"]["stocks"][0]
    assert parse_qs(urlparse(state["paths"][0]).query)["tickers"] == ["BNY,SAP.DE,PTY"]


@pytest.mark.parametrize(("endpoint", "alias", "key", "asset_type"), [
    ("news-stocks", "PHG.US", "PHIA", "stock"),
    ("polymarket-stocks", "SPY.US", "SPY", "etf"),
])
def test_stock_detail_keeps_alias_request_and_canonical_response(api_server, tmp_path, endpoint, alias, key, asset_type):
    base_url, state = api_server
    state["payload"] = {"ticker": key, "found": False, "type": asset_type}
    result = run_cli(base_url, tmp_path, "endpoint", "call", f"{endpoint}.stock", "--ticker", alias, "--days", "1")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["data"] == state["payload"]
    assert urlparse(state["paths"][0]).path == f"/{endpoint.split('-')[0]}/stocks/v1/stock/{alias}"


def test_endpoint_help_documents_listing_aliases(api_server, tmp_path):
    result = run_cli(api_server[0], tmp_path, "endpoint", "call", "--help")
    assert result.returncode == 0
    assert "news-stocks.stock --ticker SAP.DE" in result.stdout
    assert "x-stocks.compare --tickers GOOG,GOOGL" in result.stdout
    assert "canonical ticker" in result.stdout


def test_x_compare_allows_fewer_results_than_inputs(api_server, tmp_path):
    base_url, state = api_server
    row = {"ticker": "GOOGL", "buzz_score": None, "mentions": 0, "unique_tweets": 0, "total_upvotes": 0}
    state["payload"] = {"period_days": 1, "stocks": [row]}
    result = run_cli(base_url, tmp_path, "endpoint", "call", "x-stocks.compare", "--tickers", "$GOOG,GOOGL", "--days", "1")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["data"] == state["payload"]
    request, = state["paths"]
    assert parse_qs(urlparse(request).query)["tickers"] == ["GOOG,GOOGL"]


@pytest.mark.parametrize(("platform", "path", "assets", "field", "row"), [
    ("news-stocks", "/news/stocks/v1/compare", ["GOOG", "GOOGL"], "stocks",
     {"ticker": "GOOGL", "buzz_score": None, "mentions": 0, "source_count": 0}),
    ("reddit-stocks", "/reddit/stocks/v1/compare", ["MS$F", "MSFT"], "stocks",
     {"ticker": "MS$F", "buzz_score": 0, "mentions": 0, "unique_posts": 0, "subreddit_count": 0, "total_upvotes": 0}),
    ("reddit-crypto", "/reddit/crypto/v1/compare", ["BTC", "ETH"], "tokens",
     {"symbol": "BTC", "buzz_score": None, "mentions": 0, "unique_posts": 0, "subreddit_count": 0, "total_upvotes": 0}),
])
def test_compare_handles_omitted_history_in_one_request(api_server, tmp_path, platform, path, assets, field, row):
    base_url, state = api_server
    state["payload"] = {"period_days": 1, field: [row]}
    result = run_cli(base_url, tmp_path, "compare", *assets, "--platform", platform,
                     "--from", "2026-12-01", "--to", "2026-12-01")
    assert result.returncode == 0, result.stderr
    item, = json.loads(result.stdout)["data"][field]
    assert item["buzz_score"] == row["buzz_score"]
    assert item.get("trend_history", []) == []
    request, = state["paths"]
    assert urlparse(request).path == path
    key = "symbols" if field == "tokens" else "tickers"
    assert parse_qs(urlparse(request).query) == {key: [",".join(assets)], "from": ["2026-12-01"], "to": ["2026-12-01"]}


def test_cross_platform_compare_keeps_news_and_reddit_when_history_is_omitted(api_server, tmp_path):
    base_url, state = api_server
    row = {"ticker": "GOOGL", "buzz_score": None, "mentions": 0, "source_count": 0,
           "unique_posts": 0, "subreddit_count": 0, "total_upvotes": 0}
    state["payload"] = {"period_days": 1, "stocks": [row]}
    result = run_cli(base_url, tmp_path, "compare", "GOOG", "GOOGL", "--asset", "stocks", "--days", "1")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    for service in ("news", "reddit"):
        assert report[service]["ok"] is True
        assert report[service]["data"]["stocks"][0]["ticker"] == "GOOGL"
    assert len(state["paths"]) == 4


def test_cross_platform_compare_keeps_api_error_message(api_server, tmp_path):
    base_url, state = api_server
    state.update(status=503, payload={"detail": "Temporary lookup failure"})
    result = run_cli(base_url, tmp_path, "compare", "GOOG", "GOOGL", "--asset", "stocks")
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert report["news"] == {"ok": False, "error": "Temporary lookup failure", "data": state["payload"]}
    assert len(state["paths"]) == 4


@pytest.mark.parametrize("extra", [[], ["--platform", "news-stocks"]])
def test_compare_applies_cashtag_shorthand_once(api_server, tmp_path, extra):
    base_url, state = api_server
    state["payload"] = {"period_days": 1, "stocks": []}
    result = run_cli(base_url, tmp_path, "compare", "$$GOOG,MS$F", "$TSLA", "tsla", "--days", "1", *extra)
    assert result.returncode == 0, result.stderr
    assert len(state["paths"]) == (1 if extra else 4)
    for path in state["paths"]:
        assert parse_qs(urlparse(path).query)["tickers"] == ["$GOOG,MS$F,TSLA"]
