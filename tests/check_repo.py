"""Checks the dashboard against the package. Runs inside the Home Assistant image (tests/run.sh)."""
import pathlib
import re
import sys

from homeassistant.util.yaml import load_yaml

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
# Entities that come from your TV integrations, not from this package.
FROM_INTEGRATIONS = {"media_player.patio_tv", "media_player.patio_tv_dlna", "media_player.living_room_tv"}
problems = []

pkg = load_yaml(ROOT / "packages/patio_art.yaml")
defined = set(FROM_INTEGRATIONS)
for domain in ("input_select", "input_text", "input_boolean", "input_number", "script"):
    defined |= {f"{domain}.{k}" for k in pkg.get(domain, {})}
defined |= {f"automation.{a['id']}" for a in pkg.get("automation", [])}

pkg_text = (ROOT / "packages/patio_art.yaml").read_text()
dash_text = (ROOT / "dashboard/patio-art.yaml").read_text()
ids = re.compile(r"\b(?:media_player|input_select|input_text|input_boolean|input_number|script)\.[a-z0-9_]+\b")
for name, text in (("package", pkg_text), ("dashboard", dash_text)):
    for eid in sorted(set(ids.findall(text)) - defined):
        if eid.split(".")[1] in ("set_value", "select_option", "turn_on", "turn_off", "play_media", "media_stop", "select_source", "send_magic_packet"):
            continue  # an action, not an entity
        problems.append(f"{name} uses {eid}, which nothing defines")

dash = load_yaml(ROOT / "dashboard/patio-art.yaml")
templates = set(dash.get("button_card_templates", {}))


def walk(node):
    if isinstance(node, dict):
        if node.get("type") == "custom:button-card" and "template" in node:
            if node["template"] not in templates:
                problems.append(f"dashboard uses template {node['template']}, which is not defined")
            f = (node.get("variables") or {}).get("file")
            if f and not (ROOT / "www/art" / f).exists():
                problems.append(f"tile {f} has no picture in www/art/")
        for v in node.values():
            walk(v)
    elif isinstance(node, list):
        for v in node:
            walk(v)


walk(dash)
for script in ("show_tv_art", "art_on_patio_tv", "art_on_living_room_tv"):
    if "image" not in pkg["script"][script].get("fields", {}):
        problems.append(f"script.{script} must take an image field")
if not (ROOT / "www/art/view.html").exists():
    problems.append("www/art/view.html is missing")

for p in problems:
    print("✗", p)
print("✓ dashboard and package agree" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
