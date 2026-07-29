#!/usr/bin/env bash

# Keep a wedged AeroSpace IPC request from living forever. macOS does not ship
# `timeout`, but an alarm set by Perl survives exec and terminates the client.
AEROSPACE_QUERY_TIMEOUT_SECONDS="${AEROSPACE_QUERY_TIMEOUT_SECONDS:-3}"
AEROSPACE_BIN="${AEROSPACE_BIN:-/opt/homebrew/bin/aerospace}"

run_with_timeout() {
  local timeout_seconds="$1"
  shift

  /usr/bin/perl -e '
    my $timeout = shift @ARGV;
    alarm $timeout;
    exec @ARGV;
    exit 127;
  ' "$timeout_seconds" "$@"
}

aerospace_query() {
  run_with_timeout "$AEROSPACE_QUERY_TIMEOUT_SECONDS" "$AEROSPACE_BIN" "$@"
}
