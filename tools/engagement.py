"""Read-only: dump every top-level post on the account with its engagement,
so posting choices can be compared. Prints one JSON line per post."""
import json, os
from atproto import Client

c = Client()
c.login(os.environ["BSKY_HANDLE"], os.environ["BSKY_APP_PASSWORD"])
me = c.me.did
prof = c.get_profile(me)
print("PROFILE", json.dumps({"followers": prof.followers_count, "follows": prof.follows_count, "posts": prof.posts_count}))
cursor, items = None, []
while True:
    r = c.get_author_feed(actor=me, cursor=cursor, limit=100, filter="posts_with_replies")
    items += r.feed
    cursor = r.cursor
    if not cursor or not r.feed:
        break
replies_by_root = {}
for it in items:
    rec = it.post.record
    if it.post.author.did == me and getattr(rec, "reply", None):
        root = rec.reply.root.uri
        replies_by_root.setdefault(root, []).append(it.post)
for it in items:
    p, rec = it.post, it.post.record
    if it.reason is not None:  # a repost by me
        print("REPOST", json.dumps({"at": str(it.reason.indexed_at), "of": p.author.handle}))
        continue
    if p.author.did != me:
        continue
    reply = getattr(rec, "reply", None)
    tags = [f.features[0].tag for f in (rec.facets or []) if f.features and getattr(f.features[0], "tag", None)]
    emb = p.embed.py_type.split("#")[0].split(".")[-1] if p.embed else None
    out = {
        "uri": p.uri, "created": rec.created_at, "text": (rec.text or "")[:90], "len": len(rec.text or ""),
        "likes": p.like_count, "reposts": p.repost_count, "replies": p.reply_count, "quotes": p.quote_count,
        "tags": tags, "embed": emb, "is_reply": bool(reply),
        "reply_to_self": bool(reply) and reply.root.uri.split("/")[2] == me,
        "thread_parts": 1 + len(replies_by_root.get(p.uri, [])),
        "langs": rec.langs,
    }
    print("POST", json.dumps(out, ensure_ascii=False))
