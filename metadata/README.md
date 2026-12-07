# metadata

Files that describe the raw data. They are small, written by hand (or by a
script named below) and committed.

## sources.tsv

Where each raw file comes from. Columns: `name`; `url` (download link);
`md5` (checksum published by the provider: the NCBI SRA locator
(`locate.ncbi.nlm.nih.gov/sdl/2/retrieve`) for the `.sra` runs, copied
2026-12-07; NCBI's `md5checksums.txt` for the assembly, copied 2026-11-27);
`unpack` (`none` = keep the file as is); `dest` (where it goes in the project).

## checksums.sha256

SHA-256 checksum of every raw file we keep. Checked by
`scripts/download_data.py`; by hand: `sha256sum -c metadata/checksums.sha256`.

## samples.tsv

One row per isolate (the sample sheet of the workflow).

| Column | Meaning |
|--------|---------|
| sample | Name used in all result files |
| strain | Strain name given by the submitters |
| phenotype | Methicillin phenotype reported by the submitters (`MRSA` or `MSSA`) |
| country | Country of isolation |
| study | ENA/NCBI BioProject |
| biosample | BioSample accession |
| run_or_assembly | INSDC run accession (SRA/ENA/DDBJ), or NCBI assembly accession |
| fastq_1, fastq_2 | FASTQ files made from the run by `scripts/sra_to_fastq.py` (empty for an assembly) |
| assembly | Assembly file (empty for samples with reads) |

Phenotypes come from the BioSample titles: "Clinical isolate of Methicillin
resistant *Staphylococcus aureus*" (PRJDB10125), "WGS of MSSA recovered in
Dublin hospital" (PRJNA818983). USA300_FPR3757 is the published MRSA
reference genome (Diep et al. 2006).

## expected_results.tsv

The main results of a run on the author's computer (written with
`python scripts/check_results.py --write`): resistance genes per isolate
(ResFinder and NCBI AMRFinder databases), mecA present or not, and assembly
length. `pixi run check-results` compares a new run with them.
