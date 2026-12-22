"""Reads the public numbers behind the cards from the GitHub GraphQL API."""
import datetime as dt
import json
import os
import subprocess
import urllib.request

TZ = dt.timezone(dt.timedelta(hours=7))  # Vietnam

CAL = """query($u:String!,$a:DateTime!,$b:DateTime!){user(login:$u){
 contributionsCollection(from:$a,to:$b){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""

REPOS = """query($u:String!){user(login:$u){id createdAt
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{name isEmpty
  languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""

TIMES = """query($u:String!,$r:String!,$id:ID!,$c:String){repository(owner:$u,name:$r){defaultBranchRef{target{... on Commit{
 all:history{totalCount} history(first:100,after:$c,author:{id:$id}){totalCount pageInfo{hasNextPage endCursor} nodes{authoredDate}}}}}}}"""


def _token():
    t = os.environ.get("GITHUB_TOKEN")
    return t or subprocess.check_output(["gh", "auth", "token"], text=True).strip()


def _gql(token, query, **v):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": v}).encode(),
        {"Authorization": "bearer " + token, "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    if d.get("errors"):
        raise RuntimeError(d["errors"])
    return d["data"]


def fetch(user, skip=()):
    token = _token()
    u = _gql(token, REPOS, u=user)["user"]
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)

    days, a = {}, created
    while a < now:  # the API serves at most one year per call
        b = min(a + dt.timedelta(days=364), now)
        c = _gql(token, CAL, u=user, a=a.isoformat(), b=b.isoformat())["user"]
        for w in c["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = max(days.get(d["date"], 0), d["contributionCount"])
        a = b if b == now else b + dt.timedelta(seconds=1)

    repos, hours = [], [0] * 24
    for r in u["repositories"]["nodes"]:
        if r["isEmpty"] or r["name"] in skip:
            continue
        mine = total = 0
        cur = None
        while True:
            t = _gql(token, TIMES, u=user, r=r["name"], id=u["id"], c=cur)["repository"]["defaultBranchRef"]["target"]
            total, h = t["all"]["totalCount"], t["history"]
            mine = h["totalCount"]
            for n in h["nodes"]:
                hours[dt.datetime.fromisoformat(n["authoredDate"].replace("Z", "+00:00")).astimezone(TZ).hour] += 1
            if not h["pageInfo"]["hasNextPage"]:
                break
            cur = h["pageInfo"]["endCursor"]
        repos.append({"name": r["name"], "commits": total, "mine": mine,
                      "langs": {e["node"]["name"]: e["size"] for e in r["languages"]["edges"]}})
    return {"created": created.astimezone(TZ).date().isoformat(),
            "today": now.astimezone(TZ).date().isoformat(),
            "days": dict(sorted(days.items())), "repos": repos, "hours": hours}
