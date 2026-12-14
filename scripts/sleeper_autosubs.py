"""Read assigned NFL AutoSubs using the signed-in Sleeper web API."""

import json
from urllib.request import Request, urlopen


def fetch_assignments(league_id, week, token):
    request = Request(
        'https://sleeper.com/graphql',
        data=json.dumps({
            'operationName': 'matchup_legs',
            'query': (
                'query matchup_legs { matchup_legs('
                f'league_id: "{int(league_id)}", round: {int(week)}) '
                '{ roster_id subs } }'
            ),
            'variables': {},
        }).encode(),
        headers={
            'Authorization': token,
            'Content-Type': 'application/json',
            'X-Sleeper-GraphQL-Op': 'matchup_legs',
        },
    )
    with urlopen(request, timeout=20) as response:
        payload = json.load(response)
    rows = (payload.get('data') or {}).get('matchup_legs')
    if payload.get('errors') or not rows:
        raise RuntimeError('Sleeper AutoSubs lookup failed. Check league access and session token.')
    return {str(row['roster_id']): row['subs'] or {} for row in rows}


def projected_subs(row, assignments, players, finished, scheduled, projections, reserve):
    """Return projections for out starters whose assigned sub has yet to play."""
    inactive = {'Out', 'IR', 'PUP', 'Suspended', 'NA'}
    result = {}
    for slot, starter in enumerate(row['starters']):
        sub = assignments.get(starter)
        if not sub or sub not in row['players'] or sub in row['starters'] or sub in reserve:
            continue
        if players[starter].get('injury_status') not in inactive:
            continue
        if players[sub].get('injury_status') in inactive:
            continue
        if players[sub].get('team') not in scheduled - finished or projections.get(sub, 0) <= 0:
            continue
        if row['starters_points'][slot] == 0:
            result[str(slot)] = sub
    return result
