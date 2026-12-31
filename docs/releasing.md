# Versions and releases

Pagurus has its own version, by [semantic versioning](https://semver.org). It says nothing about hadolint's
version, which the README has. Below 1.0, a breaking change raises the minor version, and so does a feature.

## Make a release

1. Merge pull requests. Each becomes one commit on `main`, with the title of the pull request as its message.
2. [Birgus](https://github.com/hemocyte/birgus) keeps a pull request open with the next
   version, the changelog, and the version in every file that has one. `feat`, `fix` and `perf` commits and
   breaking changes lead to a release, and others wait for the next one. CI runs the full check on this pull
   request.
3. Merge that pull request when you want to release.
4. The workflow [release.yml](../.github/workflows/release.yml) does the rest. It makes the tag and a draft
   release. Then it builds and tests the programs on each platform. At the end it adds the archives, `SHA256SUMS`
   and attestations, and publishes the release. Then it starts the build of
   [the documentation](https://hemocyte.github.io/pagurus/), which shows the pages of the newest release.

Nothing can change in a release after it's published, and nobody can move or delete its tag.

The builds test with thousands of Dockerfiles from GitHub. One job gets those from the cache that CI fills, and
hands them to the builds, which check each SHA-256 again. The builds use no cache themselves, because another
run could have put something else in it.

## When a job fails

- **Before the tag exists**, fix the cause in a pull request. The next push to `main` tries again.
- **When GitHub had no machine free**, which happens with macOS, wait. GitHub cancels the job after 15 minutes,
  and [restart.yml](../.github/workflows/restart.yml) starts it again, up to five times. After that, do what
  the next point says.
- **After the tag exists, and the code is fine**, open the run and choose "Re-run failed jobs". This is right
  when a download failed. "Re-run all jobs" works too. It finds the draft again and starts from the tag. GitHub
  allows this for 30 days.
- **After the tag exists, and the code is wrong**, delete the draft release and fix it in a pull request. The
  fix gets the next patch version, because the tag has to stay. Don't start the old run again after you deleted
  the draft, and don't start the workflow by hand either. Both make the draft again.
- **When publishing failed halfway**, run it again as long as the release is a draft. It replaces the files.
- **When only the job for the documentation failed**, the release is fine. The site is also built once a day.

## Where the version is

[birgus.toml](../birgus.toml) names the files, and `scripts/check-version` fails if they disagree. Each
`package.blood` has its own version. The README, `docs/site/install.mdx` and `docs/site/use.md` keep the last stable
version during a prerelease.

`birgus preview` shows the next version and every line that would change.

## What it needs on GitHub

The workflow uses a private GitHub App for the pull request, the tag and the draft. CI wouldn't start on a
pull request from the workflow's own token. There's no key, because the App trusts this workflow
on `main`. [hemocyte/.github](https://github.com/hemocyte/.github) has the settings of this repository, and
[explains the App](https://github.com/hemocyte/.github/blob/main/docs/releasing.md).

## Dependencies of the workflows

Each action is pinned to a commit. Dependabot opens one pull request a week for newer ones. Some come from
hemocyte/.github, which all repositories of Hemocyte share.

The workflows install the version of Blood that `workspace.blood` names. `docs/site/install.mdx`, CONTRIBUTING.md and
`scripts/check` name it too. [These steps](../.claude/skills/hemocyte-blood/references/upgrade.md) move the project to
a newer one.
