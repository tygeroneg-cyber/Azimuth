"""Azimuth impact scores.

Story score: each story is rated on six factors (whole numbers) and the score
follows from them, so it is not picked by feel.

  r  reach          0 one city or community, 1 one country, 2 a region or several
                    countries, 3 the whole world
  g  gravity        0 ceremonial or trivia, 1 minor, 2 notable, 3 serious (deaths,
                    a major policy change, a big company), 4 severe (escalation
                    of a war, a blockade, a crisis), 5 historic or systemic
  m  markets        measured effect on markets or the economy: 0 none, 1 small
                    (index < 1%, commodity < 2%), 2 clear (index 1-2%, commodity
                    2-4%), 3 large (index 2-4%, commodity 4-8%), 4 extreme
                    (index > 4% in a day, commodity > 8%, crash)
  n  novelty        0 scheduled or routine, 1 a new development in a known
                    story, 2 a surprise, a turning point or a first
  d  durability     0 days, 1 weeks to months, 2 years or structural
  ro Romania        1 if it directly affects Romania (prices, rates, security,
                    Romanian politics), else 0

  score = 1 + 9 * (3*g/5 + 2*r/3 + 2*m/4 + 1*n/2 + 1.5*d/2 + 0.5*ro) / 10

Day score: not an average. It starts from the strongest story of the day and
every other story pushes it further towards 10, more the stronger it is
(stories at 4 or below add nothing):

  w_i  = 0.25 * ((s_i - 4) / 6) ** 1.5     for every story except the strongest
  day  = s_1 + (10 - s_1) * (1 - prod(1 - w_i))

A quiet day with a top story of 4.5 stays near 4.5; a day with one 8 and
several 5-7 stories lands around 8.5; only a day with several historic
events gets close to 10.
"""
import math

WEIGHTS = dict(g=(3, 5), r=(2, 3), m=(2, 4), n=(1, 2), d=(1.5, 2), ro=(0.5, 1))
TOTAL = sum(w for w, _ in WEIGHTS.values())


def story_score(f):
    for k, (_, mx) in WEIGHTS.items():
        v = f.get(k, 0)
        if not isinstance(v, int) or v < 0 or v > mx:
            raise ValueError(f"factor {k}={v!r} must be an integer 0..{mx}")
    x = sum(w * f.get(k, 0) / mx for k, (w, mx) in WEIGHTS.items()) / TOTAL
    return round(1 + 9 * x, 1)


def day_score(scores):
    s = sorted(scores, reverse=True)
    if not s:
        return None, 0.0, 0.0
    peak = s[0]
    keep = 1.0
    for v in s[1:]:
        keep *= 1 - 0.25 * (max(0.0, v - 4) / 6) ** 1.5
    day = round(peak + (10 - peak) * (1 - keep), 1)
    return day, peak, round(day - peak, 1)


if __name__ == "__main__":
    print(story_score(dict(r=3, g=5, m=4, n=2, d=2, ro=1)))  # 10.0
    print(story_score(dict(r=1, g=0, m=0, n=0, d=0, ro=1)))  # Romanian ceremony
    print(day_score([4.5, 3.8, 3.5, 3.0]))
    print(day_score([8.0, 7.0, 6.5, 6.0, 5.5, 5.0, 4.5]))
