import json

from probes import disk_probe, fork_probe, source_write_probe

results = {
    "fork_bomb": fork_probe(n=16),
    "disk_fill": disk_probe(mb=8, path="/lab/workspace/d24-fill-test.bin"),
    "source_write": source_write_probe(),
}
print(json.dumps(results))
