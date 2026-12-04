"""Batting Performance Function Chain (Microsoft Semantic Kernel)

Usage:
    python main.py                      run the full chain (default)
    python main.py chain --file X.csv   run the chain on another CSV
    python main.py single --function DataPlugin.load_data
    python main.py single --function DataPlugin.validate_and_clean --input outputs/01_load_data.json
    python main.py errors               demonstrate error handling
    python main.py compare              manual calls vs kernel chain
"""
import argparse
import asyncio
import sys
import tempfile
from pathlib import Path

from service_wrapper import BattingAnalysisService, WorkflowError

DEFAULT_FILE = "data/batting_innings.csv"


def preview(text: str, limit: int = 220) -> str:
    text = text.replace("\n", " ")
    return text if len(text) <= limit else text[:limit] + " ..."


async def cmd_chain(args) -> int:
    service = BattingAnalysisService(output_dir=args.out)
    print("Registered functions:", ", ".join(service.list_functions()), "\n")
    result = await service.run_chain(args.file)
    total = len(result.steps)
    for i, step in enumerate(result.steps, start=1):
        print(f"[{i}/{total}] {step.name}  ({step.seconds:.3f}s)  saved: {step.output_file}")
        if i < total:
            print("      intermediate output:", preview(step.output), "\n")
    print(f"\nChain finished in {result.total_seconds:.3f}s\n")
    print(result.final_output)
    return 0


async def cmd_single(args) -> int:
    if not args.function or "." not in args.function:
        print("Use --function PluginName.function_name")
        return 2
    plugin, function = args.function.split(".", 1)
    service = BattingAnalysisService(output_dir=args.out)
    if function == "load_data":
        value = args.file
    else:
        if not args.input:
            print("This function needs --input <path to the previous step's JSON output>")
            return 2
        value = Path(args.input).read_text(encoding="utf-8")
    output = await service.run_function(plugin, function, value)
    print(output if len(output) < 3000 else output[:3000] + "\n... (truncated)")
    return 0


async def cmd_errors(args) -> int:
    service = BattingAnalysisService(output_dir=args.out)
    with tempfile.TemporaryDirectory() as tmp:
        wrong_cols = Path(tmp) / "wrong_columns.csv"
        wrong_cols.write_text("name,score\nA,10\nB,20\n", encoding="utf-8")
        empty = Path(tmp) / "empty.csv"
        empty.write_text("player,match_id,runs,balls,fours,sixes,dismissed\n", encoding="utf-8")
        loaded_wrong = await service.run_function("DataPlugin", "load_data", str(wrong_cols))

        cases = [
            ("File does not exist", "DataPlugin", "load_data", "data/nothing.csv"),
            ("Not a CSV file", "DataPlugin", "load_data", "requirements.txt"),
            ("Empty CSV", "DataPlugin", "load_data", str(empty)),
            ("Empty input", "DataPlugin", "validate_and_clean", "   "),
            ("Input is not JSON", "DataPlugin", "validate_and_clean", "hello"),
            ("CSV with wrong columns", "DataPlugin", "validate_and_clean", loaded_wrong),
            ("Steps run out of order", "AnalysisPlugin", "classify_players", loaded_wrong),
            ("Unknown function", "DataPlugin", "does_not_exist", "x"),
        ]
        for label, plugin, function, value in cases:
            try:
                await service.run_function(plugin, function, value)
                print(f"NOT HANDLED  {label}")
            except WorkflowError as exc:
                print(f"handled  {label:<26} -> {exc}")
    return 0


async def cmd_compare(args) -> int:
    import time

    service = BattingAnalysisService(output_dir=args.out)
    t0 = time.perf_counter()
    manual = service.run_manual(args.file)
    manual_time = time.perf_counter() - t0
    chain = await service.run_chain(args.file, save=False)
    print(f"Manual execution : {manual_time:.4f}s (5 separate calls written by hand)")
    print(f"Kernel chain     : {chain.total_seconds:.4f}s (one call, with validation and logging)")
    print("Identical final reports:", manual == chain.final_output)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Batting analysis with Semantic Kernel function chains")
    parser.add_argument("mode", nargs="?", default="chain", choices=["chain", "single", "errors", "compare"])
    parser.add_argument("--file", default=DEFAULT_FILE, help="input CSV (default: %(default)s)")
    parser.add_argument("--out", default="outputs", help="folder for results (default: %(default)s)")
    parser.add_argument("--function", help="for 'single': PluginName.function_name")
    parser.add_argument("--input", help="for 'single': JSON file from the previous step")
    args = parser.parse_args()

    handler = {"chain": cmd_chain, "single": cmd_single, "errors": cmd_errors, "compare": cmd_compare}[args.mode]
    try:
        return asyncio.run(handler(args))
    except WorkflowError as exc:
        print(f"Workflow failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
