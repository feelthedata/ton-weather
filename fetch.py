"""Save every daily TON Weather issue from feeltheblock.cc as JSON and Markdown, one pair per UTC day.

Starts from the day after the last saved issue, so a missed run is caught up by the next one.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

ENDPOINT = 'https://feeltheblock.cc/mcp'
SITE = 'https://feeltheblock.cc'
FIRST = date(2026, 11, 9)
ROOT = Path(__file__).parent / 'issues'
FAN_TYPES = {'fan_out': 'one sender, many receivers', 'fan_in': 'many senders, one receiver',
             'new_wallet_funding': 'new wallets funded together'}


def digest(day: date | None) -> dict[str, Any]:
    """One issue from the public get_daily_digest tool; None means the latest issue."""
    args = {} if day is None else {'date': day.isoformat()}
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': 'tools/call',
                       'params': {'name': 'get_daily_digest', 'arguments': args}}).encode()
    req = urllib.request.Request(ENDPOINT, body, {'Content-Type': 'application/json', 'Accept': 'application/json',
                                                  'User-Agent': 'ton-weather-archive'})
    for _ in range(3):  # TLS handshakes to the site occasionally time out
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                # JSON-RPC answer from our own endpoint; its shape is checked by the key lookups below.
                result: dict[str, Any] = json.load(resp)['result']
            break
        except urllib.error.URLError as error:
            print(f'{day}: {error}, retrying')
            time.sleep(30)
    else:
        raise RuntimeError(f'{day}: feeltheblock.cc did not answer three times')
    if result.get('isError'):
        raise RuntimeError(f'{day}: {result["content"][0]["text"]}')
    issue: dict[str, Any] = result['structuredContent']
    return {k: issue[k] for k in ('date', 'cutoff', 'has_story', 'main_story', 'post_text', 'fans', 'url')}


def markdown(issue: dict[str, Any]) -> str:
    day = date.fromisoformat(issue['date'])
    lines = [f'# TON Weather · {day.day} {day:%b %Y} UTC', '']
    story = issue['main_story']
    if story is None:
        lines += ['No events met TON Weather criteria on this day.', '']
    else:
        wallet = f'{SITE}/wallets/{urllib.parse.quote(story["address"], safe="")}'
        lines += [story['summary'], '',
                  f'- Main story: {story["type"]}, ≈{story["amount_ton"]:,.0f} GRAM',
                  f'- Wallet: [{story["address"]}]({wallet})']
    lines += [f'- Full issue: [{issue["url"]}]({issue["url"]})', f'- Data cutoff: {issue["cutoff"]}', '']
    if issue['fans']:
        lines += ['## Largest fans of the day', '', 'A fan is a burst of TON transfers between one wallet and many.', '',
                  '| Fan | Type | Total, GRAM | Wallets |', '|---|---|---:|---:|']
        lines += [f'| `{f["id"]}` | {FAN_TYPES.get(f["type"], f["type"])} | {f["total_ton"]:,.0f} | {f["participant_count"]} |'
                  for f in issue['fans']]
        lines.append('')
    lines += [f'Source: [Feel the Block]({SITE}), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).', '']
    return '\n'.join(lines)


def main() -> None:
    latest = date.fromisoformat(digest(None)['date'])
    saved = sorted(ROOT.glob('*/*.json'))
    day = date.fromisoformat(saved[-1].stem) + timedelta(days=1) if saved else FIRST
    while day <= latest:
        issue = digest(day)
        path = ROOT / str(day.year) / day.isoformat()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.with_suffix('.json').write_text(json.dumps(issue, ensure_ascii=False, indent=2) + '\n')
        path.with_suffix('.md').write_text(markdown(issue))
        print(f'{datetime.now():%H:%M:%S} saved {day}')
        day += timedelta(days=1)
        time.sleep(3)  # the endpoint allows 30 calls a minute per IP


if __name__ == '__main__':
    main()
