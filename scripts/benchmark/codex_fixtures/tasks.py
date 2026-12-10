"""A small local task list."""
import argparse, json
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--store",required=True,type=Path)
    p.add_argument("command",choices=("add","list"))
    p.add_argument("title",nargs="?")
    a=p.parse_args()
    rows=json.loads(a.store.read_text()) if a.store.exists() else []
    if a.command=="add":
        rows.append({"id":max((r["id"] for r in rows),default=0)+1,"title":a.title})
        a.store.write_text(json.dumps(rows))
    else:
        print(json.dumps(rows))

if __name__=="__main__": main()
