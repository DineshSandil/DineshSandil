# Profile dashboard workflows

This branch updates the profile README and adds two scheduled GitHub Actions:

- **Generate 3D contribution profile**: writes the 3D contribution SVGs to `profile-3d-contrib/`.
- **Generate contribution snake**: publishes light and dark snake SVGs to the `output` branch.

## Before merging

1. Review the README and workflow changes in this pull request.
2. In the repository, open **Settings → Actions → General → Workflow permissions**.
3. Confirm **Read and write permissions** is selected.
4. Merge this pull request into `main`.
5. Open **Actions** and manually run both workflows once.

The schedules are 18:17 UTC (23:47 IST) for the 3D graph and 18:37 UTC (00:07 IST) for the snake. The snake workflow creates/updates the `output` branch. The 3D workflow commits generated SVGs to the default branch.

No Projects & interests section or project cards are included, as requested.
