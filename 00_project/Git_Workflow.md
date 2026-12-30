# Git workflow and scientific checkpoints

The reconciliation branch `codex/evidence-reconciliation-phases-1-2` starts at `94027335de5c215287e141a8c0a9aba9bbbb2524` on the aqueous class expansion line. The first-round rank reference remains `e4c300c4220a8c671d899149ae079336dabfbebc`. The earlier `codex/systematic-antioxidant-evidence-20261117` branch records a search milestone. Its date does not specify the current evidence version.

Before sharing a result, check the current branch, its upstream and the exact commit. Use the branch or commit link to [Latest results](../Latest_Results.md) after verifying it is published. The default branch can point to an earlier analysis.

```sh
git status -sb
git branch -vv
git log -1 --oneline
git ls-remote --heads origin refs/heads/main refs/heads/codex/evidence-reconciliation-phases-1-2
```

Review the working changes and run the [checks](../07_quality_control/README.md) before a selective commit. Keep licensed exports, source PDFs and record-level machine screening files under the ignored local data directory. Push the reviewed branch separately. Integration into main requires a separate decision. Preserve the frozen evidence, the original approval states and historical comparisons. The [branch inventory](../07_quality_control/result/qc/table/audit/branch_inventory.json) describes the reorganization snapshot only.
