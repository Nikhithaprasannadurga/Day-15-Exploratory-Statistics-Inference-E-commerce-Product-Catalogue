import json
from pathlib import Path
from src.analysis import run_analysis

def main():
    cfg=json.loads(Path("config/settings.json").read_text(encoding="utf-8"))
    result=run_analysis(cfg["input_csv"],cfg["output_dir"],cfg["record_limit"],cfg["anova_alpha"])
    print(f"Records processed: {result['records_processed']:,}")
    print(f"Elapsed time: {result['elapsed_seconds']:.4f} seconds")
    print(f"Throughput: {result['records_per_second']} records/second")
    print(f"ANOVA p-value: {result['anova_p_value']:.6g}")
    print(f"Significant at alpha={cfg['anova_alpha']}: {result['anova_significant']}")
    print("Outputs:",cfg["output_dir"])

if __name__=="__main__": main()
