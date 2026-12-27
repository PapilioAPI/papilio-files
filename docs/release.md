# Release checklist

1. Configure the GitHub pypi environment and PyPI Trusted Publishing for ci.yml.
   Configure TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL and PAPILIO_RELAY_PROJECTS.
2. Match the project version, changelog heading and v-prefixed tag. Verify the
   wheel, sdist and release notes locally with the contributing instructions and
   `bash scripts/release-notes.sh v0.1.0` for the first release.
3. After authorization, push the reviewed tag and dispatch CI against that tag
   with publish enabled. Ordinary pushes and pull requests only verify the package.
4. The workflow tests installed wheels on Python 3.11–3.14, publishes with OIDC,
   creates the GitHub release and calls Papilio Relay. Check each outcome.
   Use the manual announcement workflow only to retry a missing notification.
