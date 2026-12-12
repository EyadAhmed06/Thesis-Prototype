"""Download the exact model file that `ollama pull qwen2.5:<size>` downloads, and check its SHA-256.
Usage: python3 get_ollama_model.py 0.5b model.gguf"""
import hashlib, json, sys, urllib.request

size, out = sys.argv[1], sys.argv[2]
base = "https://registry.ollama.ai/v2/library/qwen2.5"
req = urllib.request.Request(f"{base}/manifests/{size}",
                             headers={"Accept": "application/vnd.docker.distribution.manifest.v2+json"})
manifest = json.load(urllib.request.urlopen(req, timeout=60))
layer = next(l for l in manifest["layers"] if l["mediaType"] == "application/vnd.ollama.image.model")
digest = layer["digest"]                      # "sha256:..."
print(f"qwen2.5:{size} model layer {digest} ({layer['size'] / 1e9:.2f} GB)")

h = hashlib.sha256()
with urllib.request.urlopen(f"{base}/blobs/{digest}", timeout=600) as r, open(out, "wb") as f:
    while chunk := r.read(1 << 20):
        h.update(chunk); f.write(chunk)
if "sha256:" + h.hexdigest() != digest:
    sys.exit(f"SHA-256 mismatch: got {h.hexdigest()}")
print("SHA-256 OK (same file as on the laptop and the phone)")
with open("model_digest.txt", "w") as f:
    f.write(digest + "\n")
