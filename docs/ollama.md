## Ollama setup and demo

### 1. Download and install Ollama
https://ollama.com/download

### 2. Pull a model into ollama
In terminal type the following command. Tested using qwen3:4b.
```shell
ollama pull qwen3:4b
```

### Demo / Testing
1. Login to the app.  If you don't have an account: [Create first user](../README.md#create-first-user)
2. Click 'Generate AI-insights' button on the dashboard or click 'Insights' from the top navigation.
3. Select `month` or `week` for period bounds, and add an optional `focus` if you like.
4. Click 'Generate insight' button
  #### Success
  - Wait for the model's response.
  #### AI-down, timed out, interrupted
  - If Ollama is not running, or you stop the model in middle of response.


### env variables
| Variable               | Default value                     | Description                                 |
| ---------------------- | --------------------------------- | ------------------------------------------- |
| AI_PROVIDER            | ollama                            | Only ollama supported                       |
| OLLAMA_MODEL           | qwen3:4b                          | Model used to test with                     |
| OLLAMA_TIMEOUT_SECONDS | 30                                | Increase this if you keep getting timed out |
| OLLAMA_BASE_URL        | http://host.docker.internal:11434 | Using Docker container's (default)          |
|                        |                                   |                                             |
| OLLAMA_BASE_URL        | http://locahost:11434             | Local testing (not documented) if you are not using Docker.              |


