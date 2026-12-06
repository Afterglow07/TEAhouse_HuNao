"""Portable launcher for the verified release snapshot (standard library only)."""
from pathlib import Path
import argparse, os, runpy, sys

ROOT = Path(__file__).resolve().parent
APP = ROOT / "project/output/tea-card-watercolor-v25/deploy-public-v1"
parser = argparse.ArgumentParser(description="Run Hunao Teahouse")
parser.add_argument("--host", default="127.0.0.1")
parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "3000")))
args = parser.parse_args()
os.environ["PORT"] = str(args.port)
os.environ["TEAHOUSE_BIND_HOST"] = args.host
sys.path.insert(0, str(APP))
if __name__ == "__main__":
    print(f"Open http://{args.host}:{args.port}/", flush=True)
    runpy.run_path(str(APP / "deploy_server.py"), run_name="__main__")
