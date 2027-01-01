# Contributing

Pagurus does what hadolint 2.17.0 does, byte for byte. So a rule that hadolint doesn't have, or a better
message, belongs in [hadolint](https://github.com/hadolint/hadolint) first. These help most here:

- a Dockerfile or command line for which the two differ, in
  [an issue](https://github.com/hemocyte/pagurus/issues/new?template=differs.yml)
- a fix for such a difference
- less time or memory for the same output

[Limulus](https://github.com/hemocyte/limulus) finds the problems with an `SC` code. If `limulus` and
`shellcheck` differ on the script alone, please report it
[there](https://github.com/hemocyte/limulus/issues/new?template=differs.yml). If they agree on it, or if you
aren't sure, report it here.

## Set up

You need Linux on x86-64 or arm64, or a Mac with Apple silicon, and these:

- Blood 0.0.30, which its [install script](https://github.com/anomalyco/blood/tree/v0.0.30/tools/install) can
  get for you
- `clang`, `git`, `curl` and Python 3.11 or newer. On arm64, `clang` has to be version 18 or newer, and on a Mac
  Apple's version 17 or newer.
- for `scripts/benchmark` and the full check, Linux and GNU `time` in `/usr/bin/time`

`scripts/check --quick` downloads everything else to `.tools/`: hadolint's program and source, and the
Dockerfiles to compare on. Each download is pinned by its checksum or commit. The first run takes a few minutes,
and later ones about one.

## Make a change

1. Run `scripts/build` and try your change with `build/pagurus`.
2. Add a test beside the code. A difference from hadolint needs a Dockerfile that shows it.
3. If users notice the change, such as a new option or another message, change its page in
   [docs/site](docs/site) too.
4. Run `scripts/check --quick`.
5. Open a pull request. Its title becomes the commit message, so it has to be a
   [conventional commit](https://www.conventionalcommits.org): `fix: ...`, `feat: ...`, `perf: ...`,
   `docs: ...`, `test: ...`, `refactor: ...`, `build: ...`, `ci: ...`, `chore: ...`, `style: ...` or
   `revert: ...`. A `!` before the colon marks a breaking change.

CI runs the quick check on every platform, and builds the site with the pages in `docs/site`. If you haven't
contributed before, or aren't a collaborator, it waits for a maintainer to approve the run.

If GitHub has no Mac free for 15 minutes, that check fails, and starts again by itself.

If the comparison finds a difference, assume that Pagurus is wrong. Please don't weaken a test or widen
[known-differences.toml](docs/known-differences.toml) to get past it. An entry there needs a cause in
hadolint's source and evidence.

Never build or run a Dockerfile from the corpus. They're other people's, and Pagurus only reads them.

## Where things are

```
Dockerfile ─► dockerfile ─► rules ─► report ─► standard output or files
                              │
                              └─► limulus and shell, from Limulus
```

| Package | What it does |
| --- | --- |
| [dockerfile](packages/dockerfile) | Turns text into a list of instructions with line numbers. It knows nothing about rules. |
| [rules](packages/rules) | The `DL` rules, one file each with its tests beside it. [shellcheck.blood](packages/rules/shellcheck.blood) gives the scripts to Limulus. |
| [report](packages/report) | The output formats, one file each. |
| [config](packages/config) | The command line, environment variables, config files and completion. |
| [pagurus](packages/pagurus) | The program. Only this package reads and writes files. |
| [probe](packages/probe) | A development tool for `scripts/compare-shell`. |

- [docs/site](docs/site) has the pages of [hemocyte.github.io/pagurus](https://hemocyte.github.io/pagurus/). A
  change to them is on the site after the next release. To look at it before,
  [run the site](https://github.com/hemocyte/hemocyte.github.io#look-at-it) with your copy.
- [docs/decisions.md](docs/decisions.md) has the reasons behind the design.
- [docs/measurements.md](docs/measurements.md) has what made Pagurus faster, and what was tried without a gain.
- Comments that start with `Blood:` explain where the code works around Blood. Our
  [issues with the label `blood`](https://github.com/hemocyte/.github/issues?q=label%3Ablood) have an example of
  each problem.
- [docs/upstream-tests.md](docs/upstream-tests.md) accounts for each of hadolint's own tests, and
  [docs/known-differences.toml](docs/known-differences.toml) has each difference that's on purpose.
- [docs/releasing.md](docs/releasing.md) explains versions and releases.
- [AGENTS.md](AGENTS.md) and [.claude/skills](.claude/skills) have the rules for coding agents. All projects of
  Hemocyte share most of them, and those come from [hemocyte/.github](https://github.com/hemocyte/.github). CI
  fails if you change that part here.

## Checks

| Command | What it does |
| --- | --- |
| `scripts/check` | Everything below, which takes about ten minutes. `--quick` does a part of the comparisons, and `--job 2/4` the second of four parts of everything. |
| `blood check`, `blood lint`, `blood test` | Types, lints and unit tests |
| `scripts/check-version` | Whether all files have the same version, and all packages of Limulus come from one version |
| `scripts/check-workflows` | actionlint and zizmor on the GitHub workflows, and ShellCheck on the shell scripts here |
| `scripts/port-tests --check` | Whether the tests that are converted from hadolint's are up to date |
| `scripts/test-program` | Whether the program works alone, with an empty `PATH`, and only `pagurus update` can start other programs |
| `scripts/test-docs` | Whether the README and `docs/site` list every option, format, variable and setting, and whether their examples are right |
| `scripts/test-install` | The installer, `pagurus update` and `pagurus update --check`, with a made-up release and without the network |
| `scripts/test-limits` | Extremely nested and long Dockerfiles |
| `scripts/test-clone` | Builds a new clone with an empty Blood cache. It takes the last commit, so commit first. |
| `scripts/compare` | Compares with hadolint on the corpus, `--held-out` also on the files that are set aside, `--mutate N` on random changes, `--cases` on command lines, config files and environments |
| `scripts/compare-shell` | Whether Limulus's parser accepts the same scripts as ShellCheck |
| `scripts/benchmark` | Speed and memory next to hadolint, `--against FILE` also next to another build of Pagurus |

CI does the full check every night and for each release.

## A newer Limulus

Dependabot doesn't know Blood's packages, so this is done by hand:

1. Read the [release notes](https://github.com/hemocyte/limulus/releases), and look up which version of Blood the
   new version needs. If it's another one, change that here too, as
   [docs/releasing.md](docs/releasing.md#dependencies-of-the-workflows) describes.
2. Change the tag in [packages/rules/package.blood](packages/rules/package.blood) and
   [packages/probe/package.blood](packages/probe/package.blood). `limulus`, `shell` and `unicode` have to come from the
   same tag, and `scripts/check-version` fails if they don't.
3. Run `blood pkg lock`, which writes the new commits to `package.lock`.
4. Run `scripts/check`. If the new version follows a newer ShellCheck than the one in hadolint 2.17.0, the
   comparison fails. Then wait for a hadolint that has it too.

`update` from [plasma](https://github.com/hemocyte/plasma) works the same way. Its tag is in
[packages/pagurus/package.blood](packages/pagurus/package.blood), and `scripts/test-install` tests it.

## A newer hadolint

1. Change the versions, commits and checksums in `scripts/setup`, and run it.
2. Change `HADOLINT_VERSION` in [packages/report/report.blood](packages/report/report.blood), which the reports name.
3. Run `scripts/port-tests`, which converts the new tests, and then `scripts/check`, which shows what differs.
4. Look for the old version in the README, `docs`, `AGENTS.md` and `.github/ISSUE_TEMPLATE`.
