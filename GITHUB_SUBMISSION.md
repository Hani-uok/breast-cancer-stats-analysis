# GitHub publication and group verification

The included Git bundle preserves the actual local iterative development history, three feature branches, and two release tags. No GitHub PR or multi-member authorship has been fabricated. The configured local Git identity produced the implementation commits. Each student should review and make a genuine contribution under their own GitHub account.

## Quick publication (preserves local merges, all branches and tags)

1. On github.com/new create an empty **public** repository called breast-cancer-stats-analysis. Do not initialize a README.
2. Open PowerShell inside the extracted submission folder (the folder containing project_history.bundle).
3. Run these commands, replacing OWNER with the real GitHub username:

```powershell
git clone --bare project_history.bundle publish.git
cd publish.git
git remote set-url origin https://github.com/OWNER/breast-cancer-stats-analysis.git
git push -u origin --all
git push origin --tags
```

This publishes the real local history, but does not create GitHub pull request records.
## Preferred approach for actual GitHub pull requests
A team member should publish the initial scaffold as main and the feature branch heads one by one, then open and merge real GitHub PRs, in this order:
1. feature/eda-descriptive
2. feature/probability-inferential
3. feature/gui-app

Because the local feature branches are based on local merge commits, GitHub may show the earlier merge commits in the next PR; inspect the actual changed files, do not change history or invent authors. After each merge, check main. Publish the two release tags only after verifying their commits contain the intended versions. Use GitHub Releases > Draft a new release to attach the notebook and GUI release artifacts.

## Group contributions
Suggested real contributions:
- Hani: run and verify the GUI, document usability and screenshots.
- Haryad: verify the probability and inference formulas, add an independently checked interpretation.
- Hastyar: review descriptive statistics, plots and report wording.

Have each member commit their genuine edits on their own branch and open a PR. Explain their changes in the presentation.

## Final submission checklist
- analysis.ipynb (executed)
- final_report.pdf
- presentation_final.pptx
- Public GitHub URL, Git history, actual PRs and releases
- app.py, stats_core.py, dataset folder, requirements and screenshot documentation
- All three group members understand and can present their calculations.

