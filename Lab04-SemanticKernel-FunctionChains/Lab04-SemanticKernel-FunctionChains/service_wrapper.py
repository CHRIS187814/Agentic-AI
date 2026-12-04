"""Service wrapper: owns the Semantic Kernel instance and runs functions/chains.

Responsibilities
- create the Kernel and register the plugins
- run one function by name (with input validation)
- run the full function chain, passing each output to the next step
- time each step, save intermediate results, convert failures into WorkflowError
"""
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from semantic_kernel import Kernel
from semantic_kernel.functions import KernelArguments

from plugins import AnalysisPlugin, DataPlugin, ReportPlugin


class WorkflowError(Exception):
    """A function or chain failed; says which step and why."""

    def __init__(self, step: str, message: str):
        super().__init__(f"[{step}] {message}")
        self.step = step
        self.message = message


@dataclass
class StepResult:
    name: str
    seconds: float
    output: str
    output_file: str = ""


@dataclass
class ChainResult:
    steps: List[StepResult] = field(default_factory=list)
    total_seconds: float = 0.0

    @property
    def final_output(self) -> str:
        return self.steps[-1].output if self.steps else ""


class BattingAnalysisService:
    # (plugin, function, name of the input argument)
    CHAIN = [
        ("DataPlugin", "load_data", "file_path"),
        ("DataPlugin", "validate_and_clean", "data_json"),
        ("AnalysisPlugin", "calculate_player_stats", "data_json"),
        ("AnalysisPlugin", "classify_players", "data_json"),
        ("ReportPlugin", "generate_report", "data_json"),
    ]

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        self.kernel = Kernel()
        self.kernel.add_plugin(DataPlugin(), plugin_name="DataPlugin")
        self.kernel.add_plugin(AnalysisPlugin(), plugin_name="AnalysisPlugin")
        self.kernel.add_plugin(ReportPlugin(), plugin_name="ReportPlugin")

    # ------------------------------------------------------------------
    def list_functions(self) -> List[str]:
        return [f"{p}.{f}" for p, f, _ in self.CHAIN]

    def _arg_name(self, plugin: str, function: str) -> str:
        for p, f, arg in self.CHAIN:
            if (p, f) == (plugin, function):
                return arg
        raise WorkflowError(f"{plugin}.{function}", f"Unknown function. Available: {self.list_functions()}")

    # ------------------------------------------------------------------
    async def run_function(self, plugin: str, function: str, value: str) -> str:
        """Run ONE registered function through the kernel."""
        name = f"{plugin}.{function}"
        arg_name = self._arg_name(plugin, function)
        if not isinstance(value, str) or not value.strip():
            raise WorkflowError(name, "Input must be a non-empty string.")
        try:
            result = await self.kernel.invoke(
                plugin_name=plugin,
                function_name=function,
                arguments=KernelArguments(**{arg_name: value}),
            )
        except Exception as exc:  # Semantic Kernel wraps the original error
            cause = exc.__cause__ or exc
            raise WorkflowError(name, f"{type(cause).__name__}: {cause}") from exc
        return str(result)

    # ------------------------------------------------------------------
    async def run_chain(self, file_path: str, save: bool = True) -> ChainResult:
        """Run load -> clean -> stats -> classify -> report; each output feeds the next step."""
        if save:
            self.output_dir.mkdir(parents=True, exist_ok=True)
        chain = ChainResult()
        started = time.perf_counter()
        current = file_path
        for number, (plugin, function, _) in enumerate(self.CHAIN, start=1):
            t0 = time.perf_counter()
            current = await self.run_function(plugin, function, current)
            step = StepResult(f"{plugin}.{function}", time.perf_counter() - t0, current)
            if save:
                suffix = ".txt" if function == "generate_report" else ".json"
                out = self.output_dir / f"{number:02d}_{function}{suffix}"
                out.write_text(current, encoding="utf-8")
                step.output_file = str(out)
            chain.steps.append(step)
        chain.total_seconds = time.perf_counter() - started
        return chain

    # ------------------------------------------------------------------
    def run_manual(self, file_path: str) -> str:
        """Same five functions called directly (no kernel), for comparison."""
        data, ana, rep = DataPlugin(), AnalysisPlugin(), ReportPlugin()
        x = data.load_data(file_path)
        x = data.validate_and_clean(x)
        x = ana.calculate_player_stats(x)
        x = ana.classify_players(x)
        return rep.generate_report(x)
