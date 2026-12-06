## Ollama setup instructions

#### Download and install Ollama
https://ollama.com/download

#### Pull a model (qwen3:4b)
```shell
ollama pull qwen3:4b
```

### Demo
1. Login to the app to authenticate the user.
2. Click 'Generate AI-insights' button on the dashboard.
3. Select `month` or `week` for period bounds, and type an optional focus if you like.
4. Click 'Generate insight' button
  #### Success
  - Wait for the model's response.
  #### AI-down, timed out, interrupted
  - If Ollama is not running, or you stop the model in middle of response.
