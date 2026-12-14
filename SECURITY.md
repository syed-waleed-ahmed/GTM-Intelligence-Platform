# Security Policy

## Supported versions

This is a small prototype without releases: only the latest commit on `main` is supported.

## Reporting a vulnerability

Please do not open a public issue for a security problem. Report it privately through GitHub's private
vulnerability reporting: open the repository's **Security** tab and choose **Report a vulnerability**. You can
expect an acknowledgement within a few business days.

## Secrets

The only secret is `SLACK_WEBHOOK_URL`, which `slack_digest.py` reads from the environment. Keep it in your shell or
in a CI secret, never in a committed file: anyone who has the URL can post to the channel. If it leaks, remove the
webhook in Slack and create a new one.
