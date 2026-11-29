import argparse
import json
import os
from social.core import Store

def main():
    parser = argparse.ArgumentParser(description="MedInfo Social — local simulation only")
    commands = parser.add_subparsers(dest="cmd", required=True)
    for name in ("init","list","tick","pause","resume","inbox"):
        commands.add_parser(name)
    asset = commands.add_parser("asset")
    asset.add_argument("title")
    asset.add_argument("filename")
    draft = commands.add_parser("draft")
    for field in ("asset_id","platform","caption","due_at"):
        draft.add_argument(field)
    for name in ("approve","cancel"):
        sub = commands.add_parser(name)
        sub.add_argument("id")
    fixture = commands.add_parser("fixture")
    fixture.add_argument("platform")
    fixture.add_argument("category")
    a = parser.parse_args()
    store = Store(os.environ.get("SOCIAL_DB","data/social.sqlite"))
    result = {"mode":"simulation","command":a.cmd}
    if a.cmd == "asset":
        result["id"] = store.asset(a.title,a.filename)
    elif a.cmd == "draft":
        result["id"] = store.draft(a.asset_id,a.platform,a.caption,a.due_at)
    elif a.cmd == "list":
        result.update(assets=store.assets(), posts=store.posts())
    elif a.cmd in ("approve","cancel"):
        store.transition(a.id, "approved" if a.cmd == "approve" else "cancelled")
    elif a.cmd == "tick":
        result["simulated_not_published"] = store.tick()
    elif a.cmd in ("pause","resume"):
        store.pause(a.cmd == "pause")
    elif a.cmd == "fixture":
        result["id"] = store.synthetic_interaction(a.platform,a.category)
    elif a.cmd == "inbox":
        result["synthetic_inbox"] = store.inbox()
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
