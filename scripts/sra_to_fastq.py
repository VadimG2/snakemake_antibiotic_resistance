"""Turn the raw SRA runs into gzipped FASTQ files for the workflow.

Reads   metadata/samples.tsv     run accession (run_or_assembly) and the FASTQ
                                 paths the workflow expects (fastq_1, fastq_2)
Input   data/raw/sra/<run>.sra   downloaded by scripts/download_data.py
Writes  data/processed/fastq/<run>_1.fastq.gz and <run>_2.fastq.gz

Runs fasterq-dump (sra-tools, Pixi environment `sra`), then gzip. The reads
and base qualities are the same as in the ENA FASTQ files of these runs;
only the read names differ. Files that already exist are kept.

Run it with:  pixi run sra-to-fastq
"""

import argparse
import csv
import gzip
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "metadata" / "samples.tsv"
RAW = ROOT / "data" / "raw" / "sra"


def gzip_file(src, dest):
    part = dest.with_name(dest.name + ".part")  # no half-written output on failure
    with open(src, "rb") as fin, open(part, "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=6, mtime=0) as fout:
            shutil.copyfileobj(fin, fout, 1 << 20)
    part.replace(dest)


def convert(run, outputs, threads):
    sra = RAW / f"{run}.sra"
    if not sra.exists():
        sys.exit(f"ERROR {run}: {sra.relative_to(ROOT)} is missing; run `pixi run download` first")
    outputs[0].parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=outputs[0].parent) as tmp:
        subprocess.run(
            ["fasterq-dump", "--split-files", "--threads", str(threads),
             "--temp", tmp, "--outdir", tmp, str(sra)],
            check=True,
        )
        for read, dest in zip(("1", "2"), outputs):
            gzip_file(Path(tmp) / f"{run}_{read}.fastq", dest)
            print(f"  wrote {dest.relative_to(ROOT)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--threads", type=int, default=4, help="fasterq-dump threads (default 4)")
    args = parser.parse_args()

    with open(SAMPLES, newline="") as fh:
        samples = [row for row in csv.DictReader(fh, delimiter="\t") if row["fastq_1"]]
    for row in samples:
        run = row["run_or_assembly"]
        outputs = [ROOT / row["fastq_1"], ROOT / row["fastq_2"]]
        if all(path.exists() for path in outputs):
            print(f"{run}: FASTQ files already present")
            continue
        print(f"{run}: converting {RAW.relative_to(ROOT)}/{run}.sra", flush=True)
        convert(run, outputs, args.threads)
    print(f"OK: FASTQ files for {len(samples)} runs in data/processed/fastq/")


if __name__ == "__main__":
    main()
