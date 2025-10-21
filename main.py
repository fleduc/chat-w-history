import boto3
import json

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------
SERVICE_PARAMS = {
    "name": "bedrock-runtime",
    "region": "us-east-1"
}

# Define model configurations (easily extendable)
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
            "top_p": 0.9,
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

# Choose which model to use
MODEL = MODEL_CONFIGS["titan"]

# Initialize the Bedrock Runtime client
client = boto3.client(
    service_name=SERVICE_PARAMS["name"],
    region_name=SERVICE_PARAMS["region"]
)

conversation_history = []


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------
def get_history() -> str:
    """Return the full conversation history as a formatted string."""
    return "\n".join(conversation_history)


def build_request_body() -> str:
    """
    Build a JSON request body for the selected model.
    Automatically uses the model's expected input key (e.g., 'inputText', 'prompt', or 'messages').
    """
    input_key = MODEL["input_key"]
    generation_config = MODEL.get("generation_config", {})

    # Adapt to the model's input format
    if input_key == "messages":
        # Example for Claude
        payload = {
            "messages": [
                {"role": "user", "content": get_history()}
            ],
            **generation_config
        }
    else:
        # Generic models like Titan or Llama
        payload = {
            input_key: get_history(),
            "textGenerationConfig": generation_config
        }

    return json.dumps(payload)


def generate_response(user_input: str) -> str:
    """Send user input to the model and return the generated text."""
    conversation_history.append(f"User: {user_input}")

    response = client.invoke_model(
        body=build_request_body(),
        modelId=MODEL["id"],
        accept="application/json",
        contentType="application/json"
    )

    response_body = json.loads(response.get("body").read())
    results = response_body.get("results") or response_body.get("completions")

    if not results:
        raise ValueError("Unexpected response structure from model.")

    output_text = results[0].get("outputText") or results[0].get("text", "").strip()

    conversation_history.append(f"Bot: {output_text}")
    return output_text


# ---------------------------------------------------------------------
# Chat loop
# ---------------------------------------------------------------------
def chat_loop():
    """Run the chat session interactively."""
    print("Bot: Hello! I’m ready to chat. Type 'exit' to quit.")

    while True:
        user_input = input("User: ").strip()
        if user_input.lower() == "exit":
            print("Bot: Goodbye!")
            break

        try:
            print(generate_response(user_input))
        except Exception as e:
            print(f"Error: {e}")


# ---------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------
if __name__ == "__main__":
    chat_loop()
