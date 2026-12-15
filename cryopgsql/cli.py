import argparse
import json
from contextlib import closing
from dataclasses import asdict
from .core import demo, open_readonly, query
from .adapters import REGISTRY
from .agents import advise

def main():
    parser = argparse.ArgumentParser(prog="cryopgsql")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("query", "explain"):
        cmd = sub.add_parser(name)
        cmd.add_argument("sql")
        cmd.add_argument("--db")
        cmd.add_argument("--params", default="[]", help="JSON array")
    sub.add_parser("drivers")
    sub.add_parser("studio")
    args = parser.parse_args()
    if args.command == "drivers":
        print(json.dumps({k:v.package for k,v in REGISTRY.items()} | {"cryopgsql":"experimental engine"}, indent=2))
    elif args.command == "studio":
        from .studio import serve
        serve()
    else:
        params = json.loads(args.params)
        if not isinstance(params, list):
            parser.error("--params must be a JSON array")
        with closing(open_readonly(args.db) if args.db else demo()) as conn:
            data = asdict(query(conn,args.sql,params)) if args.command == "query" else advise(conn,args.sql,params)
            print(json.dumps(data, default=str, indent=2))

if __name__ == "__main__":
    main()
