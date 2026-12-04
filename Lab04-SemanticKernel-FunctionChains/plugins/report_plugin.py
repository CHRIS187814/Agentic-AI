"""ReportPlugin: final summary (chain step 5)."""
from collections import Counter
from typing import Annotated

from semantic_kernel.functions import kernel_function

from .common import unpack


class ReportPlugin:
    @kernel_function(
        name="generate_report",
        description="Turn classified player records into a readable text performance report.",
    )
    def generate_report(
        self, data_json: Annotated[str, "JSON payload from classify_players"]
    ) -> Annotated[str, "Plain-text report"]:
        payload = unpack(data_json)
        players = payload["records"]
        meta = payload["meta"]
        if any("role" not in p for p in players):
            raise ValueError("Records have no 'role'. Run classify_players first.")

        lines = ["BATTING PERFORMANCE REPORT", "=" * 62]
        lines.append(f"Source file      : {meta.get('source', 'unknown')}")
        lines.append(f"Rows loaded      : {meta.get('rows_loaded', '?')}")
        lines.append(f"Rows after clean : {meta.get('rows_after_cleaning', '?')}")
        for reason, count in meta.get("cleaning_report", {}).items():
            lines.append(f"  dropped ({reason}): {count}")
        lines += ["", f"{'Player':<15}{'Inn':>4}{'Runs':>6}{'Avg':>7}{'SR':>8}  Role", "-" * 62]
        for p in players:
            lines.append(
                f"{p['player']:<15}{p['innings']:>4}{p['runs']:>6}"
                f"{p['average']:>7.2f}{p['strike_rate']:>8.2f}  {p['role']}"
            )

        qualified = [p for p in players if p["role"] != "Insufficient data"] or players
        top_runs = max(players, key=lambda p: p["runs"])
        best_avg = max(qualified, key=lambda p: p["average"])
        best_sr = max(qualified, key=lambda p: p["strike_rate"])
        best_bnd = max(qualified, key=lambda p: p["boundary_pct"])
        lines += [
            "",
            "HIGHLIGHTS",
            f"  Most runs        : {top_runs['player']} ({top_runs['runs']})",
            f"  Best average     : {best_avg['player']} ({best_avg['average']:.2f})",
            f"  Best strike rate : {best_sr['player']} ({best_sr['strike_rate']:.2f})",
            f"  Most boundary-reliant: {best_bnd['player']} ({best_bnd['boundary_pct']:.1f}% of runs in 4s/6s)",
            "",
            "ROLE DISTRIBUTION",
        ]
        for role, n in Counter(p["role"] for p in players).most_common():
            lines.append(f"  {role:<24}{n}")
        return "\n".join(lines)
