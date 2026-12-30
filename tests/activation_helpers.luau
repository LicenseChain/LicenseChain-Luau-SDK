local client = LicenseChainClient.new({
	apiKey = "test-key",
	appName = "test",
	version = "1.0.0",
})

local calls = {}
client._makeRequest = function(_, method, endpoint, data)
	table.insert(calls, { method = method, endpoint = endpoint, data = data })
	return true, { ok = true }
end

local ok, fail = client:activate(" ")
assert(ok == false and fail.message:find("license_key"), "empty key must fail")

ok, fail = client:deactivate("KEY-1", " ")
assert(ok == false and fail.message:find("activation_token"), "empty token must fail")

ok = client:activate("KEY-1", " device-1 ", " Laptop ")
assert(ok == true, "activate should call the API")
assert(calls[1].endpoint == "/licenses/activate", "activate path")
assert(calls[1].data.key == "KEY-1", "activate key")
assert(calls[1].data.hwuid == "device-1", "activate hwuid")
assert(calls[1].data.label == "Laptop", "activate label")

ok = client:deactivate("KEY-1", "lca_token", "device-1")
assert(ok == true, "deactivate should call the API")
assert(calls[2].endpoint == "/licenses/deactivate", "deactivate path")
assert(calls[2].data.activationToken == "lca_token", "deactivate token")

print("activation helpers: ok")
