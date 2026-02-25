name: Connection Harvester
description: A recursive web scraper for building a local Markdown knowledge base from documentation sites.
instructions: |

# Connection Harvester

"The Laser" - Precision extraction of documentation from web sources.

## Usage

Run the harvester from the repo root:

```bash
python3 skills/connection_harvester/harvester.py
```

## Configuration

Targets are defined in `TARGETS` dict within `harvester.py`.

- Railway Docs
- Antigravity (Google)
- Codex (OpenAI)
- Cursor Agents

## Output

Saves clean Markdown files to `kb/<target_name>/`.

## Dependencies

- requests
- beautifulsoup4
- markdownify
