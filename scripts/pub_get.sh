#!/usr/bin/env bash
# Frozen pub get. The optional read-only deploy key for flutter-shared exists only while this script runs.
set -euo pipefail
set +x

key="${FLUTTER_SHARED_DEPLOY_KEY:-}"
unset FLUTTER_SHARED_DEPLOY_KEY
if [[ -z "$key" ]]; then
  exec flutter pub get --enforce-lockfile
fi

work="$(mktemp -d)"
unset SSH_AGENT_PID SSH_AUTH_SOCK
cleanup() {
  if [[ -n "${SSH_AGENT_PID:-}" ]]; then ssh-agent -k >/dev/null; fi
  rm -rf "$work"
}
trap cleanup EXIT

# Published by GitHub: https://api.github.com/meta (ssh_keys)
echo 'github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl' > "$work/known_hosts"
eval "$(ssh-agent -s)" >/dev/null
# printf is a shell builtin: the key reaches ssh-add through a pipe, not argv or a file.
printf '%s\n' "$key" | ssh-add -q -t 900 -
unset key

export GIT_SSH_COMMAND="ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o UserKnownHostsFile=$work/known_hosts -o GlobalKnownHostsFile=/dev/null"
export GIT_CONFIG_COUNT=1
export GIT_CONFIG_KEY_0='url.git@github.com:whitesheep-game-studio/flutter-shared.git.insteadOf'
export GIT_CONFIG_VALUE_0='https://github.com/whitesheep-game-studio/flutter-shared.git'
flutter pub get --enforce-lockfile
