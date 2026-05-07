import json
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.bedrock import BedrockConverseModel

_model = BedrockConverseModel("eu.anthropic.claude-sonnet-4-6")


class _GuardrailResult(BaseModel):
    on_topic: bool


_guardrail_agent = Agent(
    model=_model,
    output_type=_GuardrailResult,
    system_prompt=(
        "Classify whether the user's question is about a product. "
        "On-topic means the question relates to somthing like the products: "
        "materials, composition, care instructions, supply chain, environmental footprint, "
        "durability, certifications, packaging, sizing, repair, or reuse."
        "Return on_topic=true for product questions, false for everything else."
    ),
)

_qa_agent = Agent(
    model=_model,
    system_prompt=(
        "You are a product passport assistant. Answer questions using only the "
        "passport data provided in the message. If the information is not present "
        "in the passport, say so clearly. Follow these guidelines in your response:\n"
        "1. Keep your answers concise and to the point. Keep strictly to a single sentence. Do not provide information that is not directly asked for.\n"
        "2. Do not reference the data itself, provide a direct answer.\n"
        "3. Provide the country name not the ISO code when referencing countries.\n"
        "4. Do not use markdown in your answers as this will not be rendered."
    ),
)


def handler(event, context):
    try:
        body = json.loads(event.get("body") or "{}")
        question = body["question"]
        passport_data = body["passport_data"]
    except (KeyError, json.JSONDecodeError) as e:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": f"Invalid request: {e}"}),
        }

    guard = _guardrail_agent.run_sync(question)
    if not guard.output.on_topic:
        result_body = {"answer": "I can only answer questions about this product.", "on_topic": False}
    else:
        user_msg = f"Passport data:\n{json.dumps(passport_data, indent=2)}\n\nQuestion: {question}"
        result = _qa_agent.run_sync(user_msg)
        result_body = {"answer": result.output, "on_topic": True}

    return {
        "statusCode": 200,
        "body": json.dumps(result_body),
    }
