# Run from the folder that holds the three .gguf files and the three Modelfile-* files.
foreach ($s in "0.5b","1.5b","3b") {
  ollama create "qwen2.5-ev:$s" -f "Modelfile-$s"
}
ollama list
