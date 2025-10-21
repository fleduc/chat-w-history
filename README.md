### AWS Hands-on Tutorial

# Chat bot with history

A tiny Python CLI app that talks to an AWS Bedrock text model while **keeping a running history** of the conversation.  
Each new question is sent **with the full Q/A history** as context, so the model can stay on topic across turns.

---

## 1) Prerequisites

### AWS account + Bedrock access
- Enable **Amazon Bedrock** in your AWS account & region.
- Request access to the models you’ll use (e.g., **Titan Text**, **Llama**, **Claude**) from the **Bedrock Model Catalog**.  
  👉 Bedrock Model Catalog → [Open console](https://us-east-1.console.aws.amazon.com/bedrock/home?region=us-east-1#/model-catalog)

### AWS credentials
Your local environment must be authorized to call AWS services:
- `aws configure` (creates `~/.aws/credentials` and `~/.aws/config`)
- or environment variables: `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, (optional) `AWS_SESSION_TOKEN`
- or SSO profiles / instance profiles

### Python dependencies
```bash
pip install -r requirements.txt
```

## 2) Project structure (minimal)
```bash
chat-w-history/
├─ main.py                 # CLI app (chat loop)
├─ requirements.txt        # boto3 (and others if needed)
└─ README.md
```

## 3) Configuration
```bash
SERVICE_PARAMS = {
    "name": "bedrock-runtime",
    "region": "us-east-1",  # change if needed
}

MODEL_CONFIGS = {
    "titan": {
        "id": "amazon.titan-text-express-v1",
        "input_key": "inputText",
        "generation_config": {
            "maxTokenCount": 4096,
            "stopSequences": [],
            "temperature": 0.0,
            "topP": 1.0
        }
    },
    "llama": {
        "id": "meta.llama3-70b-instruct-v1",
        "input_key": "prompt",
        "generation_config": {
            "max_tokens": 2048,
            "temperature": 0.7,
            "top_p": 0.9
        }
    },
    "claude": {
        "id": "anthropic.claude-3-sonnet-20240229-v1:0",
        "input_key": "messages",
        "generation_config": {
            "max_tokens": 1024,
            "temperature": 0.5,
            "system": "You are a helpful assistant."
        }
    }
}

# Choose the active model profile
MODEL = MODEL_CONFIGS["titan"]
```

###  Change region
Set SERVICE_PARAMS["region"] to a Bedrock-supported region where your selected model is available (e.g., us-east-1, eu-central-1).

###  Switch model
```bash
MODEL = MODEL_CONFIGS["llama"]   # or "claude"
```

###  Tune generation
Adjust temperature, topP, and token limits in the selected profile’s generation_config.

* Lower temperature (0–0.3) → more deterministic answers
* Higher temperature → more creative / variable answers

## 4) Run
###  From your IDE
Shift-F10 (PyCharm default “Run”) to start the bot.

###  From the terminal
```bash
python main.py
```
You’ll see:
```bash
Bot: Hello! I am a chatbot. I can help you with anything you want to talk about.
User:

```
###  To Stop the process
Simply type: exit

## 5) How it works
* The app keeps an in-memory list conversation_history.

* On each turn:

   * Append User: <your message> to history

  * Build a request using the model’s expected input key (inputText, prompt, or messages) + its generation_config

  * Call bedrock:InvokeModel

  * Parse the response (e.g., results[0].outputText, completions[0].text)

  * Append Bot: <reply> to history and print it

* This keeps the entire thread as context for subsequent questions.

Link to tutorial: [Udemy - amazon-bedrock-aws-generative-ai](https://www.udemy.com/course/amazon-bedrock-aws-generative-ai/learn/lecture/42772622#overview)

## 6) Safety & costs

* Each Bedrock request incurs cost; keep token limits reasonable.

* Consider truncating very long histories to stay within model limits.

* Never hardcode secrets in the repo; rely on the AWS credentials chain.