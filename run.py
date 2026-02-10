#!/usr/bin/python3

import argparse
import subprocess
from pathlib import Path
import sys
import os
from datetime import date

# BENCHMARKS = [
#     "chaos",
#     "fannkuch",
#     "float",
#     "go",
#     "hexiom",
#     "json_dumps",
#     "json_loads",
#     "meteor_contest",
#     "nbody",
#     "nqueens",
#     "pathlib",
#     ("pickle", "pickle"),
#     ("pickle", "pickle_dict"),
#     ("pickle", "pickle_list"),
#     # "pickle_pure_python",
#     "pidigits",
#     "pyflate",
#     # "regex_compile",
#     "regex_dna",
#     "regex_effbot",
#     "regex_v8",
#     "richards",
#     "scimark",
#     "spectral_norm",
#     "telco",
#     "unpack_sequence",
#     ("pickle", "unpickle"),
#     ("pickle", "unpickle_list"),
# ]

BENCHMARKS = [
    "chaos",
    # "fannkuch",
    # "go",
    # "json_dumps",
    # "nbody",
    # # "nqueens",
    # "pathlib",
    # ("pickle", "pickle_list"),
    # "pidigits",
    # "regex_dna",
    # "regex_effbot",
    # "regex_v8",
    # "scimark",
    # "spectral_norm",
    # "telco",
    # "unpack_sequence",
    # ("pickle", "unpickle"),
]

def parse_args():
    parser = argparse.ArgumentParser(
        description="Run pyperformance benchmarks through graalpy."
    )
    parser.add_argument("-m", action="store_true", help="Memory metric")
    parser.add_argument("-r", action="store_true", help="Reset control file")
    parser.add_argument("-i", action="store_true", help="Interpreted only")
    parser.add_argument("-s", action="store_true", help="Don't delete existing JSONs")
    parser.add_argument("-n", action="store_true", help="Specify benchmark run number for today (creates benchmark-<date>-<n> directory)")
    return parser.parse_args()

def determine_base_dir(n: bool) -> Path:
    today_str = date.today().isoformat()
    base_pattern = f"benchmark-{today_str}-"
    cwd = Path.cwd()
    candidates = [p for p in cwd.iterdir() if p.is_dir() and p.name.startswith(base_pattern)]
    if not candidates:
        base_dir = cwd / f"benchmark-{today_str}-1"
        base_dir.mkdir(parents=True, exist_ok=True)
        return base_dir
    else:
        if n:
            def suffix_num(p: Path) -> int:
                try:
                    return int(p.name.split('-')[-1])
                except ValueError:
                    return 0
            latest = suffix_num(candidates[-1])
            new_path = cwd / f"benchmark-{today_str}-{latest + 1}"
            new_path.mkdir(parents=True, exist_ok=True)
            return new_path
        else:
            return candidates[-1]

def main():
    args = parse_args()
    # metric = "memory" if args.m else "time"
    base_dir = determine_base_dir(args.n)
    print(base_dir)

    for metric in ["memory", "time"]:
        for interpreted in [True, False]:
            interpreted_only = interpreted
            dont_delete = args.s

            current_dir = str(Path.cwd())

            PYTHONS = [
                (current_dir + "/venv-native-dsl/bin/python", {"manual": False, "jvm": False}),
                (current_dir + "/venv-native-manual/bin/python", {"manual": True, "jvm": False}),
                # (current_dir + "/venv-jvm/bin/python", {"manual": False, "jvm": True}),
                # (current_dir + "/venv-jvm/bin/python", {"manual": True, "jvm": True}),
            ]

            for python in PYTHONS:
                method = "jvm" if python[1]["jvm"] else "native"
                type_ = "manual" if python[1]["manual"] else "dsl"
                prefix = f"{type_}_{method}_{metric}"

                control_file = Path(base_dir, f"{prefix}_control_file.txt")
                if interpreted_only:
                    control_file = Path(base_dir, f"{prefix}_control_file_interpreted.txt")

                control_file.touch(exist_ok=True)
                if args.r:
                    control_file.write_text("")
                    print(f"control file {control_file} reset, rerun without -r flag to start")
                    return

                completed = {line.strip() for line in control_file.read_text().splitlines() if line.strip()}

                for bench in BENCHMARKS:
                    bench_dir: str = bench
                    multi_bench = False

                    if isinstance(bench, tuple):
                        multi_bench = True
                        bench_dir = bench[0]
                        bench = bench[1]
                    if bench in completed:
                        print(f"Already finished: {bench}")
                        continue
                    if interpreted_only:
                        out_dir = base_dir / f"{bench}-out" / type_ / method / metric / "interpreted"
                    else:
                        out_dir = base_dir / f"{bench}-out" / type_ / method / metric

                    out_dir.mkdir(exist_ok=True, parents=True)
                    json_full_path = out_dir / f"{prefix}_{bench}.json"
                    old_json = json_full_path
                    if old_json.exists():
                        if dont_delete:
                            print(f"Would delete: {old_json}")
                        else:
                            print(f"Removing: {old_json}")
                            old_json.unlink()

                    print(f"Running {bench} for {prefix} python {python} in {base_dir}")

                    # set different pycache for manual interpreter
                    my_env = os.environ.copy()
                    if python[1]["manual"] and python[1]["jvm"]:
                        my_env["PYTHONPYCACHEPREFIX"] = ".normalpyccache"

                    # set interpreter only options
                    cmd: list[str] = [python[0]]
                    if interpreted_only:
                        cmd += ["--experimental-options", "--engine.Compilation=false"]

                    # set Bytecode DSL options for JVM
                    if python[1]["jvm"]:
                        if python[1]["manual"]:
                            cmd.append("--vm.Dpython.EnableBytecodeDSLInterpreter=false")
                        else:
                            cmd.append("--vm.Dpython.EnableBytecodeDSLInterpreter=true")

                    cmd.append(f"{current_dir}/pyperformance/pyperformance/data-files/benchmarks/bm_{bench_dir}/run_benchmark.py")
                    if multi_bench:
                        cmd.append(bench)
                    if metric == "memory":
                        cmd.append("--track-memory")

                    if not interpreted_only:
                        cmd.append("-w 32")
                    else:
                        cmd.append("-w 16")

                    cmd.append("-p 20") # runs
                    cmd.append("-n 15") # values
                    cmd.append("-l 20") # loops

                    cmd += ["--output", str(out_dir / f"{prefix}_{bench}.json")]

                    result = subprocess.run(cmd, env=my_env)

                    if result.returncode != 0:
                        print(f"Benchmark {bench} failed with exit code {result.returncode}")
                    with control_file.open("a") as f:
                        f.write(bench + "\n")

if __name__ == "__main__":
    main()
