# Security

Please report a security problem
[in private on GitHub](https://github.com/hemocyte/pagurus/security/advisories/new), not in an issue.
Include a Dockerfile or command that shows it. Fixes go into the newest version only.

Pagurus reads Dockerfiles that may come from anyone. It never builds or runs them, it starts no other program for
them, and it should finish for any input without crashing. Only `pagurus update` starts others, such as `curl`. These are examples of security problems:

- a Dockerfile that makes it crash, or use far more time or memory than others of its size
- reading or writing a file that hadolint wouldn't with the same options
- output that lets a Dockerfile control the terminal in a way that hadolint's doesn't

If a shell script alone causes the problem, it may be one in
[Limulus](https://github.com/hemocyte/limulus/security/advisories/new). Either place is fine.

A mistake that Pagurus doesn't find in a Dockerfile isn't one. Please open an issue for that.
