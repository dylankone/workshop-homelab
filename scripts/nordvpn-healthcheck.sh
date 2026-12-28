#!/bin/bash
set -u

LOCK_FILE="/run/nordvpn-healthcheck.lock"
FAIL_FILE="/run/nordvpn-fail-count"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  exit 0
fi

check_wan() {
  ping -c 2 -W 3 1.1.1.1 >/dev/null 2>&1 || ping -c 2 -W 3 8.8.8.8 >/dev/null 2>&1
}

is_nord_healthy() {
  nordvpn status 2>/dev/null | grep -q 'Status: Connected' && check_wan
}

if is_nord_healthy; then
  echo 0 >"$FAIL_FILE"
  exit 0
fi

count=0
if [[ -f "$FAIL_FILE" ]]; then
  count=$(cat "$FAIL_FILE" 2>/dev/null || echo 0)
  [[ "$count" =~ ^[0-9]+$ ]] || count=0
fi
count=$((count + 1))
echo "$count" >"$FAIL_FILE"

if [[ "$count" -lt 2 ]]; then
  logger -t nordvpn-healthcheck "NordVPN/WAN health check failed ($count/2); waiting for next check before recovering"
  exit 0
fi

logger -t nordvpn-healthcheck "NordVPN health check failed $count times; starting automatic failover recovery"

timeout 15 nordvpn disconnect >/dev/null 2>&1 || true
sleep 3

if ip link show nordlynx >/dev/null 2>&1 || nft list table inet nordvpn >/dev/null 2>&1; then
  logger -t nordvpn-healthcheck "Stale nordlynx/firewall still present after disconnect; restarting nordvpnd"
  systemctl restart nordvpnd || true
  sleep 3
  timeout 15 nordvpn disconnect >/dev/null 2>&1 || true
  sleep 2
fi

if ! check_wan; then
  logger -t nordvpn-healthcheck "WAN still offline; leaving NordVPN disconnected until next check"
  exit 0
fi

if ! timeout 30 nordvpn connect >/dev/null 2>&1; then
  logger -t nordvpn-healthcheck "nordvpn connect failed; will retry on next timer tick"
  exit 1
fi
sleep 2

if ! is_nord_healthy; then
  logger -t nordvpn-healthcheck "NordVPN reconnected but tunnel ping failed; will retry on next timer tick"
  exit 1
fi

ip -4 rule show | grep -q "^5205:" || ip -4 rule add pref 5205 to 100.64.0.0/10 lookup 52 || true
BOUND_SERVICE="${VPN_BOUND_SERVICE:-}"; [[ -n "$BOUND_SERVICE" ]] && systemctl restart "$BOUND_SERVICE" || true

echo 0 >"$FAIL_FILE"
logger -t nordvpn-healthcheck "Automatic failover recovery succeeded; NordVPN reconnected"
exit 0
