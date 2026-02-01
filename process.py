# import pandas as pd
# import json
# from pathlib import Path
import subprocess

# from pandas.core.interchange.dataframe_protocol import DataFrame

BENCHMARKS = [
    "chaos",
    "fannkuch",
    "float",
    "go",
    "hexiom",
    "json_dumps",
    "json_loads",
    "meteor_contest",
    "nbody",
    "nqueens",
    "pathlib",
    "pickle",
    "pickle_dict",
    "pickle_list",
    # "pickle_pure_python",
    "pidigits",
    "pyflate",
    # "regex_compile",
    "regex_dna",
    "regex_effbot",
    "regex_v8",
    "richards",
    "scimark",
    "spectral_norm",
    "telco",
    "unpack_sequence",
    "unpickle",
    "unpickle_list",
]

# for type_ in ("manual", "dsl"):
for metric in ("time","memory"):
    print(f"==== Metric: {metric} ====")
    for interpreted_only in (True,):
        for bench in BENCHMARKS:
            prefix = f"%s_{metric}"

            if interpreted_only:
                json_full_path = f"{prefix}_{bench}-out/interpreted/{prefix}_{bench}.json"
            else:
                json_full_path = f"{prefix}_{bench}-out/{prefix}_{bench}.json"

            print(f"==============================")
            print(f"Comparing {bench}:")

            # data = json.load(open(json_full_path))
            # df: DataFrame = pd.DataFrame(data["benchmarks"][0]["runs"])
            # df["sum_of_values"] = df["values"].apply(
            #     lambda x: sum(x) if isinstance(x, list) else float("nan")
            # )
            # # df["sum_total"] = df["sum_of_values"].sum()
            # # print(df["sum_of_values"])
            # print(df["sum_of_values"].mean())

            cmd = [
                "pyperf",
                "compare_to",
                json_full_path % ("manual", "manual"),
                json_full_path % ("dsl", "dsl"),
            ]

            subprocess.run(cmd)



print(f"==============================")
