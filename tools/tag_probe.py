"""Read-only: posts per tag over the last 7 days for a list of tags (argv)."""
import datetime, os, sys
from atproto import Client
since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
c = Client(); c.login(os.environ["BSKY_HANDLE"], os.environ["BSKY_APP_PASSWORD"])
for tag in sys.argv[1:]:
    n, cur = 0, None
    while n < 3000:
        r = c.app.bsky.feed.search_posts({"q": f"#{tag}", "tag": [tag], "since": since, "limit": 100, "cursor": cur})
        n += len(r.posts); cur = r.cursor
        if not cur or not r.posts:
            break
    print(f"PROBE #{tag} {n}{'+' if n >= 3000 else ''}", flush=True)
