# Publication and maintenance

This project is published at [fcecin/aifixer](https://github.com/fcecin/aifixer)
under the [MIT license](LICENSE).

## Repository

- Git remote: `origin`, pointing to `fcecin/aifixer` on GitHub.
- Maintained branch: `main`.
- Workflow: run offline checks (`python3 -m unittest discover -s tests -v`,
  `bash -n install.sh`, `git diff --check`) and relevant isolated blind evals
  (`python3 evals/run_eval.py --mode abp --include-references`) before pushing
  changes to `origin/main`.
