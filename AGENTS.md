# Instructions for agents

Read [CONTRIBUTING.md](CONTRIBUTING.md) first. It has the commands, the packages and the rules for changes.

## What you may do on GitHub

You may push branches and open pull requests. Only the maintainer does these, also when your login could:

- approve workflow runs of outside contributors
- merge pull requests, and turn on auto-merge
- make tags and releases, and merge the pull request of a release
- change the settings of the repository. They're in [hemocyte/.github](https://github.com/hemocyte/.github).

Never push to `main`.

## Rules

- hadolint 2.17.0 is right. If Pagurus differs, Pagurus is wrong until you've proved otherwise.
- Never weaken or skip a test, special-case an input, or widen `docs/known-differences.toml` just to pass.
- Never build or run a Dockerfile from `.tools/corpus`, or a script in one.
- Pagurus starts no other program. No package may have the capability `.Process`, and only `pagurus` reads and
  writes files.
- A mistake in an `SC` finding may be one in Limulus. Fix it there and not with a special case here.
- Run `scripts/check --quick` before you open a pull request, and give it a title that's a conventional
  commit.
- Files that a script writes: `*_tests.blood` where the first lines say so, `docs/upstream-tests.md`, and the
  part of `docs/site/speed.mdx` with the table and charts. Change the script instead.
- Keep the version in all files as it is, and don't write in `CHANGELOG.md`. Birgus changes both.
- Give actions in workflows as a full commit with the version in a comment. Pass titles, branch names and
  other outside text to shell commands in environment variables.
