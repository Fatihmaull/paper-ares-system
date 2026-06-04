# ARES Proposal Workspace

Monorepo untuk dua jalur proposal yang saling terkait:

| Folder | Isi |
|--------|-----|
| [`proposal-paper/`](proposal-paper/) | Seluruh implementasi riset, pipeline evaluasi, dan naskah proposal paper (IEEE-style) |
| [`proposal-kampus/`](proposal-kampus/) | *(kosong)* — nanti diisi versi proposal sesuai format kampus |

## Mulai dari sini

Semua perintah Python, LaTeX, dan environment (`pip install -e .`, `compile.ps1`, `run_all.py`) dijalankan dari **`proposal-paper/`**:

```powershell
cd proposal-paper
```

Detail setup, hipotesis H1–H3, dan struktur kode: [`proposal-paper/README.md`](proposal-paper/README.md).

## Build PDF (dari root)

```powershell
.\compile.ps1
```

Atau langsung di dalam `proposal-paper/`.
