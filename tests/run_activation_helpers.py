#!/usr/bin/env python3
"""Load the Roblox-style client into the standalone Luau interpreter and run the helper check."""

import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
MODULES = [
    "src/Error.lua",
    "src/Utils.lua",
    "src/LicenseValidator.lua",
    "src/WebhookVerifier.lua",
    "src/LicenseChain.lua",
]


def luau_string(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r") + '"'


def main() -> int:
    sources = ",\n".join(
        f"  [{luau_string(path)}] = {luau_string((ROOT / path).read_text())}" for path in MODULES
    )
    checks = (ROOT / "tests/activation_helpers.luau").read_text()
    bundle = f"""
local sources = {{
{sources}
}}
local cache = {{}}
local siblings = {{
  Error = "src/Error.lua",
  Utils = "src/Utils.lua",
  LicenseValidator = "src/LicenseValidator.lua",
  WebhookVerifier = "src/WebhookVerifier.lua",
}}
local game = {{
  PlaceId = 1,
  JobId = "job",
  GetService = function(_, name)
    if name == "Players" then
      return {{ LocalPlayer = {{ UserId = 1 }} }}
    end
    if name == "HttpService" then
      return {{
        JSONEncode = function() return "{{}}" end,
        JSONDecode = function() return {{}} end,
      }}
    end
    return {{}}
  end,
}}
local function load_module(path)
  if cache[path] ~= nil then
    return cache[path]
  end
  local chunk = assert(loadstring(sources[path], path))
  local script
  if path == "src/LicenseChain.lua" then
    script = siblings
  else
    script = {{ Parent = siblings }}
  end
  setfenv(chunk, setmetatable({{
    script = script,
    game = game,
    tick = function() return 1 end,
    require = load_module,
  }}, {{ __index = getfenv(0) }}))
  local result = chunk()
  cache[path] = result
  return result
end
local LicenseChainClient = load_module("src/LicenseChain.lua")
{checks}
"""
    with tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False) as handle:
        handle.write(bundle)
        bundle_path = handle.name
    return subprocess.call(["luau", bundle_path])


if __name__ == "__main__":
    sys.exit(main())
