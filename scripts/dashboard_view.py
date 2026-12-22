"""Render the frozen league forecast as an accessible, buildless dashboard."""
import html
from datetime import datetime
from gotw_view import render as render_gotw

E = html.escape

def pct(p):
    return '>99.9%' if p >= .9995 else '<0.1%' if p < .0005 else f'{100*p:.1f}%'

def render(d, gotw):
    completed = d['completed_week']
    upcoming = d['next_week']
    regular_season_weeks = 'Week 14' if upcoming == 14 else f'Weeks {upcoming}–14'
    if upcoming >= 15:
        round_name = {15: 'quarterfinals', 16: 'semifinals', 17: 'championship'}[upcoming]
        matchup_title = f'Week {upcoming} playoff {round_name}'
        season_model = 'Season odds use the official championship bracket and carry forward completed playoff results. Seeds 1–2 received byes. Seed 1 faces the 4/5 winner, and seed 2 the 3/6 winner.'
        standings_note = 'Regular-season standings are final. Playoff qualification and first-round byes are set. Week projections are shown for teams playing in the championship bracket.'
    else:
        matchup_title = f'Week {upcoming} matchups'
        season_model = f'Season odds simulate {regular_season_weeks} on the real schedule, then a six-team bracket in Weeks 15–17. Seeds 1–2 get byes. Seed 1 faces the 4/5 winner, and seed 2 the 3/6 winner.'
        standings_note = 'Top six qualify. Top two earn a bye. Standings break ties by points for, then points against.'
    in_progress = d.get('in_progress',False)
    progress_notice = f'<p class="note"><strong>Week {upcoming} in progress.</strong> Forecasts include earned points from completed NFL games; remaining starting slots are optimized.</p>' if in_progress else ''
    bracket_notice = '<p class="note">Pairings follow the fixed bracket and completed Sleeper scores. The bracket feed is still updating.</p>' if d.get('bracket_pending') else ''
    score_label = 'projected final pts' if in_progress else 'projected pts'
    rows = ''
    for t in d['standings']:
        record = f"{t['wins']}–{t['losses']}" + (f"–{t['ties']}" if t['ties'] else '')
        odds = ''.join(f'<td class="odds"><b>{f"{t[k]:.0%}" if upcoming >= 15 and k in ("playoffs", "bye") else E(pct(t[k]))}</b><span class="mini-bar" aria-hidden="true"><i style="width:{100*t[k]:.2f}%"></i></span></td>' for k in ('playoffs','bye','champion'))
        projection = f'{t["projected"]:.1f}' if t['projected'] is not None else '—'
        rows += f'<tr class="seed-{t["rank"]}"><td class="rank">{t["rank"]:02}</td><th scope="row">{E(t["name"])}</th><td class="record">{record}</td><td class="num">{t["pf"]:,.2f}</td><td class="num projection">{projection}</td>{odds}</tr>'
    cards = ''
    for m in d['matchups']:
        a,b = m['teams']
        featured = next((g for g in gotw['schedule'] if g['week']==d['next_week'] and {t['name'] for t in g['teams']}=={a['name'],b['name']}), None)
        badge = '<p class="gotw-badge">GAME OF THE WEEK</p>' if featured else ''
        featured_class = ' featured-gotw' if featured else ''
        team_rows = ''.join(f'<div class="match-team"><strong>{E(t["name"])}</strong><span>{t["points"]:.1f}<small>{score_label}</small></span><b>{pct(t["probability"])}<small>win chance</small></b></div>' for t in (a,b))
        selected = ''
        for t in (a,b):
            lineup_rows = ''.join(f'<tr><td>{E(p["slot"])}</td><th scope="row">{E(p["name"])}{' · earned' if p.get('actual') else ' · projected autosub' if p.get('autosub') else ''}</th><td>{p["points"]:.1f}</td></tr>' for p in t['players'])
            selected += f'<div class="selected-team"><h4>{E(t["name"])}</h4><table><caption class="sr-only">Projected starting lineup</caption><thead><tr><th>Slot</th><th>Player</th><th>Pts</th></tr></thead><tbody>{lineup_rows}</tbody></table></div>'
        cards += f'<article class="match-card{featured_class}">{badge}{team_rows}<div class="match-bar" aria-label="{E(a["name"])} {pct(a["probability"])}; {E(b["name"])} {pct(b["probability"])}"><span style="width:{100*a["probability"]:.2f}%"></span></div><details class="lineup-detail"><summary>View projected lineups</summary><div class="selected-lineups">{selected}</div></details></article>'
    trade_notice = '<aside class="league-notice" aria-label="Trade deadline reminder"><strong>Trade deadline</strong><span>End of Week 11</span></aside>' if d['completed_week'] < 11 else ''
    replacement_text = ' · '.join(f'{pos} {points:.1f}' if points is not None else f'{pos} unavailable (fewer than five eligible free agents)' for pos,points in d['replacement_levels'].items())
    timestamp = datetime.fromisoformat(d['as_of']).strftime('%b %d, %Y · %H:%M UTC')
    return f'''<header class="dashboard-head"><div><p class="eyebrow">AFTER WEEK {completed} · 2026 SEASON</p><h1>2026 league dashboard</h1></div><a class="latest-report" href="reports/2026/week-{d.get("latest_report_week",9):02}.html"><span class="eyebrow">LATEST REPORT</span><strong>Week {d.get("latest_report_week",9)} statistical review →</strong><span>Scoring trends &amp; pivotal plays</span></a></header>
<div class="season-strip"><span><b>{max(0,14-completed)}</b> regular-season weeks left</span><span><b>6</b> playoff spots</span><span><b>2</b> first-round byes</span><span>Championship <b>Week 17</b></span></div>
{trade_notice}
{render_gotw(gotw, d['completed_week'], d['next_week'], in_progress)}
<section class="standings-section" aria-labelledby="standings-title"><div class="section-heading"><h2 id="standings-title">Standings &amp; season outlook</h2><span>100,000 simulated seasons</span></div><div class="standings-wrap"><table class="standings"><caption class="sr-only">Standings after Week {completed}, Week {upcoming} projected points, and simulated season probabilities</caption><thead><tr><th scope="col">Rank</th><th scope="col">Team</th><th scope="col">W–L</th><th scope="col">Points for</th><th scope="col">W{upcoming} proj.</th><th scope="col">Playoffs</th><th scope="col">Bye</th><th scope="col">Champion</th></tr></thead><tbody>{rows}</tbody></table></div><p class="note">{standings_note}</p></section>
<section class="next-week" aria-labelledby="matchups-title"><div class="section-heading"><h2 id="matchups-title">{matchup_title}</h2><span>Optimized lineups · replacements included</span></div>{progress_notice}{bracket_notice}<div class="match-grid">{cards}</div></section>
<details class="forecast-notes"><summary>How to read these forecasts</summary><div><p>Week {upcoming} optimizes unplayed starting slots from each current roster, respecting all 12 starting slots. Once an NFL game is final, earned points stay fixed. An assigned autosub for an out starter is projected while the substitute’s game is still ahead. Players marked Out or IR and players on reserve are excluded; questionable players remain eligible. Unavoidable vacancies are filled with generic replacement players, estimated separately each week as the median projection of the top five unrostered players at the needed position. FLEX takes the best eligible replacement baseline. Rostered players are retained wherever they can fill a slot.</p><p><strong>Week {upcoming} replacement points:</strong> {replacement_text}.</p><p>Replacement players carry position-level scoring uncertainty. These are hypothetical fill-ins, not roster moves; competitive waiver access is not modeled.</p><p>{season_model} Future weeks re-optimize each roster using that week’s projections, allowing projected returns and reserve activations. No future trades or new injuries are modeled.</p><p>Player score uncertainty uses position-level projection error from Weeks 1–8. Scores are independent across players and weeks; these are approximate model probabilities, not Sleeper odds. Small differences should not be treated as precise. Forecasts reflect this snapshot and do not refresh automatically.</p><p><a href="methodology.html#season-forecasts">Full forecast methodology &amp; sources →</a></p></div></details><p class="snapshot">Projection snapshot: {timestamp}</p>'''
