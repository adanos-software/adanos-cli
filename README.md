# adanos-cli

[![PyPI version](https://img.shields.io/pypi/v/adanos-cli.svg)](https://pypi.org/project/adanos-cli/)

`adanos-cli` is the command-line client for the [Adanos Market Sentiment API](https://adanos.com/docs).

It is built for three use cases:
- traders who want fast stock and crypto sentiment reports
- analysts who want repeatable CLI workflows
- agents and automation that need stable JSON output

The CLI is versioned independently from the API backend. It uses the Python SDK and supports [API 1.60.1](https://adanos.com/docs).
The default API host is `https://api.adanos.com`. Explicit `.org` or custom base URLs in saved settings, `ADANOS_BASE_URL`, or `--base-url` still take precedence.

## Install

### Recommended

```bash
pipx install adanos-cli
```

### cURL

```bash
curl -fsSL https://raw.githubusercontent.com/adanos-software/adanos-cli/main/install.sh | bash
```

The shell installer downloads the latest standalone binary for:
- macOS arm64
- macOS x86_64
- Linux x86_64

By default it installs to `~/.local/bin`. Override with `ADANOS_INSTALL_DIR=/your/path`.

### Homebrew (macOS / Linux)

```bash
brew install adanos-software/tap/adanos-cli
```

### PowerShell (Windows)

```powershell
irm https://raw.githubusercontent.com/adanos-software/adanos-cli/main/install.ps1 | iex
```

### Plain pip

```bash
python3 -m pip install adanos-cli
```

### From source

```bash
git clone https://github.com/adanos-software/adanos-cli.git
cd adanos-cli
python3 -m pip install -e ".[dev]"
```

## Quick Start

If you already have an API key:

```bash
adanos login  # paste the key at the hidden prompt
adanos whoami
adanos doctor
```

First market checks:

```bash
adanos stock TSLA
adanos compare NVDA TSLA AAPL
adanos trending stocks --limit 5
adanos consensus TSLA
adanos explain TSLA --profile investor
adanos scan stocks --style daytrader --top 10
```

Crypto:

```bash
adanos crypto BTC
adanos crypto BTC/ETH
```

## Start Modes

`adanos` shows a compact start screen with the CLI header and next actions.

```bash
adanos
```

Explicit interactive shell:

```bash
adanos shell
```

The shell prompt shows the latest monthly API request balance. Run `/quota` to
refresh it on demand; normal commands do not spend an extra request on quota
lookups.

One-shot command mode:

```bash
adanos stock NVDA
```

## Authentication

Accounts and API keys live on adanos.com. Sign up at https://adanos.com/register
(email code, Google or Apple), then create a key on https://adanos.com/account.
`adanos onboard register` prints these steps.

Persist the key locally:

```bash
adanos login  # interactive hidden prompt
adanos login --api-key-file ~/.config/adanos-cli/key.txt
```

Lost your key? Log in at https://adanos.com/login and rotate it on
https://adanos.com/account. `adanos onboard recover` prints these steps.

Use profiles:

```bash
adanos auth login --profile prod
adanos auth login --profile staging
adanos auth switch prod
adanos auth current --json
```

Priority order:
- `--api-key`
- `ADANOS_API_KEY`
- stored credentials in the active profile

Recommended secret input for automation is `--api-key-stdin` or `--api-key-file`. `--api-key` and `ADANOS_API_KEY` remain supported, but they are easier to leak through shell history or process inspection.

Use `--no-input` in CI or agents to make missing prompts fail fast:

```bash
adanos --no-input login --api-key-stdin
```

## Common Workflows

Stock report:

```bash
adanos stock TSLA
```

Cross-platform consensus:

```bash
adanos consensus TSLA
```

Compare stocks across News, Reddit, X/Twitter, and Polymarket:

```bash
adanos compare NVDA TSLA AAPL
```

Common crypto symbols are detected automatically:

```bash
adanos compare BTC ETH
```

Search and trending use all relevant sources by default. Add `--platform` only when you want one source:

```bash
adanos search Tesla
adanos trending stocks --limit 5
adanos trending crypto --limit 10
adanos search Tesla --platform news-stocks
```

Sentiment screener:

```bash
adanos scan stocks --style daytrader --top 10
adanos scan crypto --min-buzz 60 --min-volume 50
```

Narrative explanation:

```bash
adanos explain TSLA --profile investor
```

Watchlists:

```bash
adanos watchlist add core --asset stocks --symbols TSLA NVDA AAPL
adanos watchlist report core --asset stocks
adanos watch core --kind watchlist --asset stocks --refresh 60 --iterations 1
```

Destructive local operations prompt in an interactive terminal and require `--force` in scripts or JSON mode:

```bash
adanos auth logout --profile staging --force
adanos watchlist delete core --force
adanos config clear --force
```

Raw endpoint access:

```bash
adanos endpoint list
adanos endpoint list --platform polymarket-stocks
adanos endpoint list --search mentions
adanos endpoint call root.health
adanos endpoint call reddit-stocks.trending --limit 10
adanos endpoint call reddit-stocks.market-sentiment --from 2026-05-01 --to 2026-05-07
adanos endpoint call reddit-stocks.stock.mentions --ticker TSLA --from 2026-05-01 --to 2026-05-07 --limit 10 --offset 10 --include-inherited
adanos endpoint call x-stocks.stock.explain --ticker TSLA
adanos endpoint call sentiment.analyze --text "TSLA looks like a short squeeze setup"
adanos endpoint call sentiment.analyze --text "Apple beats estimates while Tesla falls" --target Apple
```

Polymarket keeps separate keys for ETFs. A `null` comparison score means the score is unavailable. Raw `strike_price` is `null` for company-value or reported-figure thresholds, such as market capitalization or capex.

Polymarket endpoint output includes both `market_count` for selected-window breadth and `current_market_count` for live-only active-market breadth.
For API `1.45.1+`, Polymarket `top_mentions` in stock detail output are representative sentiment evidence, not a liquidity leaderboard. When market status is available, the CLI shows `market_status` alongside the evidence. For API `1.46.0+`, human summaries prefer `daily_trend[].bullish_pct` and `daily_trend[].bearish_pct` over deprecated positive/negative/neutral count fields.
Polymarket `unique_traders` can be `null` when retained wallet-level trades do not fully cover the requested window. Across platforms, each `trend_history` value represents its own UTC calendar day; the current partial day's value is not expected to equal the top-level period `buzz_score`.

Period-capable commands and endpoint calls accept `--from YYYY-MM-DD` and `--to YYYY-MM-DD` as inclusive UTC date windows. `--days N` is a shortcut for the last N UTC days, ending on `--to` or today. The CLI turns it into a `from` date, because the API no longer documents `days`. Do not combine `--days` with `--from`. Search commands are the exception: they accept only `--limit` and use the API-managed recent summary window.

## AI / Automation

The CLI supports explicit machine-readable output via `--output json` or `--quiet`.

```bash
adanos --quiet capabilities
adanos --quiet whoami
adanos --quiet doctor
adanos --quiet ask "How does TSLA look?"
adanos --quiet endpoint call news-stocks.trending --limit 3
```

Output modes:
- default auto: human text on a TTY, JSON when stdout is piped
- `--output text`: force human text, even when stdout is redirected
- `--plain`: force plain text and disable auto JSON
- `--output json`, `--json`, or `--quiet`: force JSON
- `--no-color`: disable ANSI color output; `NO_COLOR=1` is also honored

JSON conventions:
- object payloads include a stable `kind`
- command wrappers include `command`, and `subcommand` when relevant
- endpoint-backed payloads include `platform`, `route`, `endpoint`, `path`, and `data`
- raw endpoint payloads are available with `--json` / `--output json`; human mode prints compact tables or summaries

Exit codes:
- `0`: success
- `1`: runtime or network/API failure
- `2`: usage, auth, or missing configuration error

This CLI is a research and workflow tool, not investment advice.

## Diagnostics

Identity and runtime context:

```bash
adanos whoami
```

Problem-focused self-check:

```bash
adanos doctor
adanos doctor --verbose
```

## Releases

Tagged releases build standalone archives for:
- macOS arm64
- macOS x86_64
- Linux x86_64

The repo also generates a Homebrew formula artifact for each tagged binary release and can publish it to `adanos-software/homebrew-tap` when `HOMEBREW_TAP_TOKEN` is configured.

PyPI publishing also happens from this repo, not from the API monorepo.

## Uninstall

Use the matching installer:

```bash
pipx uninstall adanos-cli
brew uninstall adanos-cli
python3 -m pip uninstall adanos-cli
```

For the standalone installer, remove `~/.local/bin/adanos`. Local profiles and watchlists remain under `${XDG_CONFIG_HOME:-~/.config}/adanos-cli` until you explicitly remove them.

## Development

Install the repo in editable mode:

```bash
python3 -m pip install -e ".[dev]"
```

Run tests:

```bash
python3 -m pytest tests -q
```

Build wheel and sdist:

```bash
python3 -m build
```

Build a standalone binary archive locally:

```bash
python3 scripts/build_cli_binary.py --output-dir dist-binaries
```

Generate a Homebrew formula:

```bash
VERSION=$(python3 - <<'PY'
import re
from pathlib import Path
text = Path("src/adanos_cli/__init__.py").read_text(encoding="utf-8")
print(re.search(r'__version__\s*=\s*"([^"]+)"', text).group(1))
PY
)

python3 scripts/generate_homebrew_formula.py \
  --version "$VERSION" \
  --darwin-arm64-url "https://example.com/adanos-cli-${VERSION}-darwin-arm64.tar.gz" \
  --darwin-arm64-sha256 <sha256> \
  --darwin-x86_64-url "https://example.com/adanos-cli-${VERSION}-darwin-x86_64.tar.gz" \
  --darwin-x86_64-sha256 <sha256> \
  --linux-x86_64-url "https://example.com/adanos-cli-${VERSION}-linux-x86_64.tar.gz" \
  --linux-x86_64-sha256 <sha256> \
  --output dist/homebrew/adanos-cli.rb
```

## License

MIT

## Reddit subreddit history

Each result represents one asset in one subreddit on one UTC day. Pass up to 25 comma-separated subreddit names. Use `limit` and `offset` to page through rows ordered by date, subreddit and asset. History before the first available UTC day returns HTTP 422.

```bash
adanos endpoint call reddit-stocks.trending.subreddits.tickers --from 2026-12-05 --to 2026-12-05 --subreddits wallstreetbets --limit 10
adanos endpoint call reddit-crypto.trending.subreddits.tokens --from 2026-12-05 --to 2026-12-05 --subreddits cryptocurrency --limit 10
```

## API 1.60.1 compatibility

X, News and Polymarket now use the same ticker for a company. A listing such as `GOOG` can return `GOOGL`. Use the response's `ticker` for later requests. Search also finds former symbols such as `BK` for `BNY` and lists the current holder first. News and Polymarket stock details also include `type` (`stock` or `etf`).

- Use `BRK` for Berkshire on these three services. Share classes such as `BRK.B` return HTTP 422. Reddit Stocks still accepts share classes.
- Listings work with or without a [country suffix](https://adanos.com/ticker-database/country-suffixes/), for example `SAP.DE`. Unknown or ambiguous symbols return 404 on detail and mentions. A temporary lookup failure returns 503.
- Compare allows ten distinct spellings, ignoring case. `GOOG` and `goog` count once. `GOOG` and `GOOGL` count twice and share one result. Match rows by ticker.
- The CLI drops one leading `$` from ticker and token arguments, including `endpoint call --ticker` and `--symbol`. It keeps the `$` in `MS$F`. The API rejects that spelling in a path and gives it a zero-activity row in a comparison. Search text stays unchanged.

If you stored X tickers before API 1.60, search by company name to refresh them. For example, Airbus now uses `AIR.PA`. Refresh saved X history after the recount. Market Buzz now estimates the rest of the current UTC day from comparable weekdays or weekend days.

```bash
adanos endpoint call x-stocks.stock --ticker GOOG --days 1
adanos endpoint call x-stocks.compare --tickers GOOG,GOOGL --days 1
```

## API 1.57.0 behavior

API 1.57.0 reports Buzz independently of sentiment. Compare Buzz within the same API version. Stored daily values can still use the earlier formula. Trending without qualifying rows returns an empty list. A null sentiment score or share means the API has no rating for that result. News can also return null scores and labels for individual mentions. Health counters can be null. X exposes `unique_authors` on trending, detail and compare. On Reddit Crypto `/market-sentiment`, read `active_symbols` for the number of active symbols. The deprecated `active_tickers` alias stays in the response with the same value.

Search accepts 1 to 100 characters and matches single characters against exact symbols only. The maximum pagination offset is 2,147,483,647. Raw mentions return HTTP 404 for unsupported Reddit or X assets. For temporary lookup failures, handle HTTP 503.
