"""Clean rerun of the sealed extension: no bytecode, and the parsed-query pickle is rebuilt from the CSV.

The sealed runner reads cache/study-033/queries-1m.pkl when it exists. This wrapper points the loader at a
fresh, absent pickle path so the query list is re-parsed from snowset-head-1m.csv, then calls the sealed
runner's main() unchanged. Run with python -B and PYTHONDONTWRITEBYTECODE=1.

Usage: python -B scripts/rerun_clean.py <run_dir> <fresh_pickle_path>
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import run_extension  # noqa: E402

run_dir, fresh_pickle = sys.argv[1], sys.argv[2]
if os.path.exists(fresh_pickle):
    sys.exit("fresh pickle path already exists: " + fresh_pickle)
kr = run_extension.kr
kr.load_queries.__defaults__ = (kr.SLICE_CSV, fresh_pickle)
run_extension.main(run_dir)
