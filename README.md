# TON Weather archive

A daily archive of TON Weather issues: the largest notable on-chain movement on
TON (The Open Network) for each UTC day, the short post text and the day's ten
largest fans. Issues start on 9 Nov 2026; a new one is added every day.

Issues are published by [Feel the Block](https://feeltheblock.cc/weather) and
copied here as is. They are not edited after publication.

## Layout

```
issues/2026/2026-12-11.md    readable issue
issues/2026/2026-12-11.json  the same issue as data
```

## JSON fields

| Field | Meaning |
|---|---|
| `date` | UTC day of the issue, `YYYY-MM-DD` |
| `cutoff` | Data cutoff time, UTC |
| `has_story` | `false` when no event met the criteria that day |
| `main_story.type` | Kind of movement, e.g. `exchange` |
| `main_story.address` | Main wallet, raw form |
| `main_story.amount_ton` | Amount in TON (GRAM) |
| `main_story.summary` | One-paragraph description |
| `post_text` | Short post text with hashtags |
| `fans[]` | Up to ten largest fans of the day, largest first |
| `fans[].type` | `fan_out`: one sender, many receivers; `fan_in`: many senders, one receiver; `new_wallet_funding`: new wallets funded together |
| `fans[].total_ton` | Total moved, TON |
| `fans[].participant_count` | Wallets taking part |
| `url` | Full issue page |

Amounts are rounded in summaries; exact values are in the JSON.

## How it is updated

`fetch.py` runs once a day as a GitHub Action. It calls the public
`get_daily_digest` tool at `https://feeltheblock.cc/mcp` (no key needed) and
saves every issue newer than the last saved one. Run it locally with
`python3 fetch.py`; it needs only the Python standard library.

## License

[CC BY 4.0](LICENSE). Attribution: Feel the Block, https://feeltheblock.cc.
The license covers the issue texts and tables; it does not claim ownership of
public blockchain facts.
