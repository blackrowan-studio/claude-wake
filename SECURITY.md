# Security policy

Claude Wake is a free community tool by Blackrowan Studio. It is not made or supported by Anthropic.

## Supported versions

Only the latest release on the [Releases page](https://github.com/blackrowan-studio/claude-wake/releases) gets fixes. Claude Wake checks for updates once a day unless you turn that off, so please update before reporting.

## Reporting a security problem

Please report security problems privately, not in a public issue:

1. Go to the repository's **Security** tab.
2. Click **Report a vulnerability** and describe what you found and how to reproduce it.

You'll get a reply as soon as possible. This is a one-person project, so please allow a few days. Once a fix is released, the report can be made public with credit to you if you'd like.

Please don't include passwords, sign-in codes or recordings of other people.

## How Claude Wake protects you

- **Speech stays on your PC.** Recognition uses an offline speech model. No audio is sent anywhere until Claude's own voice mode starts, which is the Claude app's own feature.
- **Checked downloads.** The speech model is checked against its SHA-256 before it's used. Updates are downloaded only from this repository's Releases page over HTTPS and installed only if they match the SHA-256 digest GitHub publishes for that file.
- **Built in public.** Every installer is built from this repository's source by GitHub Actions. Each release links to its build log.
- **No admin rights.** It installs and runs as your Windows user only.

What it stores and what it connects to is listed in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md#what-it-touches).
