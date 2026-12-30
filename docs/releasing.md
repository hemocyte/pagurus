# Versions and releases

Pagurus has its own version, by [semantic versioning](https://semver.org). It says nothing about hadolint's
version, which the README has. Below 1.0, a breaking change raises the minor version, and so does a feature.

## Make a release

1. Merge pull requests. Each becomes one commit on `main`, with the title of the pull request as its message.
2. [release-please](https://github.com/googleapis/release-please) keeps a pull request open with the next
   version, the changelog, and the version in every file that has one. `feat`, `fix` and `perf` commits and
   breaking changes lead to a release, and others wait for the next one. CI runs the full check on this pull
   request.
3. Merge that pull request when you want to release.
4. The workflow [release.yml](../.github/workflows/release.yml) does the rest. It makes the tag and a draft
   release. Then it builds and tests the programs on each platform. At the end it adds the archives, `SHA256SUMS`
   and attestations, and publishes the release.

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
  fix gets the next patch version, because the tag has to stay.
- **When publishing failed halfway**, run it again as long as the release is a draft. It replaces the files.

## Where the version is

`scripts/check-version` lists the files and fails if they disagree. Each `package.blood` has its own.
release-please knows the lines by the comment `x-release-please-version`, or in the README by the comments around a block. It changes
every version number inside such a block, so the version of Blood has to be outside.

`.release-please-manifest.json` has the last release. It's empty before the first one.

## What it needs on GitHub

The workflow uses a private GitHub App for the pull request, the tag and the draft. CI wouldn't start on a
pull request from the workflow's own token. `scripts/github-settings` has all the other settings of the
repository. It shows what differs, and changes that with `--apply`.

The order matters:

1. Run `scripts/github-settings --apply`. It makes the environment `release`, which only `main` can use.
2. Make the App, with a private key and without a webhook. It needs the right to read and write contents,
   issues and pull requests. Install it on this repository only.
3. Set the variable `RELEASE_APP_ID` to the App ID: `gh variable set RELEASE_APP_ID --body ID`
4. Give the environment the key: `gh secret set RELEASE_APP_PRIVATE_KEY --env release < FILE.pem`
5. Run `scripts/github-settings --apply` again. Now it also lets the App make tags for releases. Without this,
   the first release fails.
6. Set the variable `RELEASE_APP_CLIENT_ID` to the Client ID, which switches the workflow on:
   `gh variable set RELEASE_APP_CLIENT_ID --body ID`
7. Start the workflow for the first time: `gh workflow run release.yml`

## Dependencies of the workflows

Each action is pinned to a commit. Dependabot opens one pull request a week for newer ones. It leaves Blood's
action alone, because that belongs to the version of Blood. To change Blood, change `workspace.blood`, the
commits and the checksum in [action.yml](../.github/actions/setup/action.yml), and the version in the README
and in CONTRIBUTING.md.
