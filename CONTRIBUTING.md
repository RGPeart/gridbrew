# Contributing

This is a personal learning project, but the workflow is the same as a team one:

1. Branch from `main` (`feature/<topic>`, `fix/<topic>` or `docs/<topic>`).
2. Make small commits, one logical step each, with an imperative subject and a
   body that says why.
3. Run the checks locally before opening a pull request:
   ```bash
   make test             # pytest
   make build-fixtures   # dbt build on the committed sample
   ```
4. Open a pull request using the template. CI (`ci`) must be green before merge.

Never commit `.env`, API keys, downloaded data (`data/raw/`) or DuckDB files;
`.gitignore` covers them.
