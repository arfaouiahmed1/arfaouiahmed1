"""Refreshes scripts/stats.json with public GitHub counts. Needs the gh command line tool, signed in."""
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

USER = 'arfaouiahmed1'
FILE = Path(__file__).with_name('stats.json')
# Short names for the towers, in the order they stand. New repositories join on the right.
LABELS = {'signalrank': 'signalrank', 'NewBot-AI': 'newsbot', 'RepForge': 'repforge', 'huntflow': 'huntflow',
          'Data-Farmers-FarmWise-4DS3': 'farmwise', 'awcc-controls': 'awcc', 'PitWall-ML': 'pitwall', USER: 'profile', 'pursivo': 'pursivo'}
TOWERS = 9


def search(kind, query):
    command = ['gh', 'api', '-X', 'GET', f'search/{kind}', '-f', f'q={query}', '-F', 'per_page=100']
    for wait in (2, 65, 65):  # GitHub allows a limited number of searches a minute
        time.sleep(wait)
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            break
        print(result.stderr, file=sys.stderr)
    else:
        raise SystemExit(f'Search failed: {query}')
    data = json.loads(result.stdout)
    if data['incomplete_results']:
        raise SystemExit(f'GitHub returned a partial count for: {query}')
    return data


def main():
    old = json.loads(FILE.read_text())
    repositories = search('repositories', f'user:{USER} is:public')
    names = [r['name'] for r in repositories['items']]
    counts = {n: search('commits', f'author:{USER} repo:{USER}/{n}')['total_count'] for n in names}
    biggest = sorted((n for n in names if counts[n]), key=counts.get, reverse=True)[:TOWERS]
    order = [n for n in LABELS if n in biggest] + [n for n in biggest if n not in LABELS]
    pulls = f'author:{USER} type:pr is:public'
    new = {
        'commits': search('commits', f'author:{USER} is:public')['total_count'],
        'pull_requests': search('issues', pulls)['total_count'],
        'merged': search('issues', f'{pulls} is:merged')['total_count'],
        'repositories': repositories['total_count'],
        'commits_by_repository': {LABELS.get(n, n.lower()[:12]): counts[n] for n in order},
    }
    if not new['commits'] or not order:
        raise SystemExit('GitHub returned no commits, keeping the old numbers')
    if new == {k: v for k, v in old.items() if k != 'observed'}:
        print('No change')
        return
    today = datetime.now(timezone.utc)
    FILE.write_text(json.dumps({'observed': f'{today.day} {today:%b %Y}', **new}, indent=2) + '\n')
    print(FILE.read_text())


if __name__ == '__main__':
    main()
