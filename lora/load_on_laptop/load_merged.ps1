# Run in the folder that holds the six files from Google Drive (evbench_lora):
#   qwen2.5-<size>-ev-q4km.gguf   (base + LoRA, merged)   -> Ollama model qwen2.5-ev:<size>
#   qwen2.5-<size>-base-q4km.gguf (same base, no LoRA)     -> Ollama model qwen2.5-own:<size>  (check / control)
# Each new model copies the chat template and settings of Ollama's own qwen2.5:<size>, so only the weights differ.
foreach ($s in "0.5b","1.5b","3b") {
  $mf = ollama show "qwen2.5:$s" --modelfile
  ($mf | Select-String '^FROM ').Line | ForEach-Object { "Ollama's own qwen2.5:$s file: $_" }
  foreach ($kind in @(@("ev","ev"), @("base","own"))) {
    $file = "qwen2.5-$s-$($kind[0])-q4km.gguf"
    if (-not (Test-Path $file)) { "MISSING: $file (download it from Google Drive into this folder)"; continue }
    $m = $mf -replace '^FROM .*', "FROM ./$file"
    $path = Join-Path (Get-Location) "Modelfile-$($kind[1])-$s"
    [IO.File]::WriteAllLines($path, $m)
    ollama create "qwen2.5-$($kind[1]):$s" -f $path
  }
}
ollama list
