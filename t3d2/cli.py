"""CLI for the Day 2 Track 3 product proofs."""
from __future__ import annotations

import argparse
import json

from . import churn_grid, tubecheck, voyageflow


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="t3d2.cli")
    sub = parser.add_subparsers(dest="product", required=True)
    p1 = sub.add_parser("churngrid")
    p1.add_argument("--data", required=True)
    p1.add_argument("--customer", required=True)
    p2 = sub.add_parser("tubecheck")
    p2.add_argument("--reference", required=True)
    p2.add_argument("--image", required=True)
    p3 = sub.add_parser("voyageflow")
    p3.add_argument("--data", required=True)
    p3.add_argument("--booking", required=True)
    args = parser.parse_args(argv)
    try:
        if args.product == "churngrid":
            result = churn_grid.ChurnGridModel.from_csv(args.data).predict(json.loads(args.customer))
        elif args.product == "tubecheck":
            result = tubecheck.TubeReference.from_csv(args.reference).predict(json.loads(args.image))
        else:
            result = voyageflow.VoyageModel.from_csv(args.data).predict(json.loads(args.booking))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0
