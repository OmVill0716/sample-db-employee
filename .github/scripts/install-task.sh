#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -euo pipefail

archive="$RUNNER_TEMP/task_linux_amd64.tar.gz"
bin_dir="$RUNNER_TEMP/task-bin"

curl --fail --location --silent --show-error --retry 3 \
  https://github.com/go-task/task/releases/download/v3.55.0/task_linux_amd64.tar.gz \
  --output "$archive"
printf '%s  %s\n' \
  '82ed42072d958476ee5da1619366bcc6bff06cc567eb1403e83be3b03a21dd03' \
  "$archive" | sha256sum --check --status
mkdir -p "$bin_dir"
tar -xzf "$archive" -C "$bin_dir" task
printf '%s\n' "$bin_dir" >> "$GITHUB_PATH"
"$bin_dir/task" --version
