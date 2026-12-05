#!/usr/bin/env bash
# Validates the package with Home Assistant's own config check, with and without the optional
# backlight file, then checks the dashboard against the package. Needs Docker.
set -euo pipefail
cd "$(dirname "$0")/.."
IMAGE="${HA_IMAGE:-ghcr.io/home-assistant/home-assistant:2026.11.2}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

make_config() { # $1 = folder, $2 = "backlight" to include the optional file
  mkdir -p "$1/packages"
  cp packages/patio_art.yaml "$1/packages/"
  printf 'default_config:\nhomeassistant:\n  packages: !include_dir_named packages\n' > "$1/configuration.yaml"
  if [ "${2:-}" = backlight ]; then
    cp optional/patio_art_backlight.yaml "$1/packages/"
    cat > "$1/secrets.yaml" <<'EOF'
patio_tv_ip_backlight_get: '{"jsonrpc":"2.0","id":1,"method":"backlightControl","params":{"AccessToken":"test"}}'
patio_tv_ip_backlight_set: '{"jsonrpc":"2.0","id":1,"method":"backlightControl","params":{"AccessToken":"test","backlight":{{ level | int }}}}'
EOF
  fi
}

check() { # $1 = folder, $2 = label
  out="$(docker run --rm --entrypoint python3 -v "$1:/config" "$IMAGE" -m homeassistant --script check_config -c /config 2>&1)"
  if echo "$out" | grep -qiE "error|invalid|disabled"; then echo "$out"; echo "✗ config check failed: $2"; exit 1; fi
  echo "✓ config check: $2"
}

make_config "$work/base";      check "$work/base" "package"
make_config "$work/backlight" backlight; check "$work/backlight" "package + optional backlight"
docker run --rm --entrypoint python3 -v "$PWD:/repo:ro" "$IMAGE" /repo/tests/check_repo.py /repo
