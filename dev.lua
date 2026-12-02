-- Init file of a Schemify dev build on this machine: `schemify -u dev.lua edit .`
-- Schemify's local services (services/dev.sh up), whose models run on your Claude Code login.
schemify.opt.gateway_url = "http://127.0.0.1:8782"
schemify.opt.backend_url = "http://127.0.0.1:8781"
-- A dev build has no store by default: the release's.
schemify.opt.store_index = "https://scouren.github.io/schemify-index/index"
-- The agent may run Python it wrote: sandboxed, and you allow each script.
schemify.opt.agent_python = "ask"
