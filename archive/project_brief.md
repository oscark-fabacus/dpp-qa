## Product Passport Q&A API — POC

## What we're building

An API endpoint that accepts a user's natural language question and a product's digital passport JSON, then returns an answer derived from the passport data. A guardrail classifies off-topic questions before they reach the Q&A agent.

The API is deployed as an AWS Lambda behind API Gateway. A simple local HTML page acts as a test harness — it is not part of the deployment.

## Architecture

```
[Local HTML test page]
    → POST /ask { "question": "...", "passport_data": { ... } }
    → [API Gateway → Lambda]
        → Guardrail agent: on-topic / off-topic classification
        → Q&A agent (if on-topic): answers using the passport data from the request
    → { "answer": "...", "on_topic": true/false }
```

## Tech stack

- Python, Pydantic AI with Claude sonnet 4.6 through bedrock as the model
- FastAPI + Mangum (Mangum adapts FastAPI to run as a Lambda handler)
- AWS SAM for deployment (template.yaml, `sam build`, `sam deploy`)
- API Gateway provides the public HTTPS URL

## API

Single endpoint:

`POST /ask`

Request body:
```json
{
  "question": "Can I wash this at 30 degrees?",
  "passport_data": { ... }
}
```

Response body:
```json
{
  "answer": "Yes, the care instructions recommend washing at 30°C or below.",
  "on_topic": true
}
```

If off-topic:
```json
{
  "answer": "I can only answer questions about this product.",
  "on_topic": false
}
```

The Lambda must return CORS headers (Access-Control-Allow-Origin, etc.) so the endpoint can be called from a locally served HTML page.

## Agents

Two Pydantic AI agents:

1. **Guardrail agent** — classifies whether the question relates to the product (materials, care, origin, sustainability, traceability, sizing, packaging, durability, certifications, repair/reuse). Rejects anything else.

2. **Q&A agent** — receives the passport JSON in its system prompt context. Answers based solely on the passport data. If the information isn't present in the passport, says so.

## Passport data structure

The passport is a JSON array of section objects. A sample can be found at test/passport.json. Each section has a `type`, `title`, `style`, and an `info` array whose shape varies by section. The key sections are:

- **Product Description** — name, description, size, composition, images
- **Trace My Steps** — supply chain traceability with ordered steps per fabric composition (factory, country, transport, distances)
- **My Product Footprint** — environmental metrics (carbon kg CO2e, water m3 eq, fossil fuel MJ, eutrophication g P eq) with per-phase breakdowns
- **Durability** — test results for colour fastness, pilling, shrinkage (scale-based, may be empty)
- **Certifications** — may be empty
- **Packaging** — recycled/recyclable info
- **Care Instructions** — care symbols and tips (wash temp, drying method, etc.)
- **My Finer Details** — flat key/value metadata (style number, GTIN, country of origin, colour, size)
- **Repair & Reuse** — links to rental, takeback, repair, and pre-loved partner services

The `info` array is polymorphic — its inner object shape changes per section. Some fields may be empty strings when data is unavailable. Country values use ISO 2-letter codes.

The Q&A agent does not need to understand the UI rendering fields (style, colour hex codes, icon URLs, collapse states). It should extract and reason over the textual content: labels, values, descriptions, counts, units, and step metadata.

## Local test page

A standalone HTML file (not deployed) with:
- Text input + submit button
- Web Speech API microphone button for voice input (Chrome, Edge, Safari support via webkit prefix fallback)
- Hardcoded Lambda endpoint URL (editable const at top of file)
- Sends the question + a hardcoded sample passport JSON to the endpoint
- Displays the response

Serve locally with `python -m http.server` (Web Speech API requires localhost or HTTPS).

## Project structure

```
dpp-qa/
├── lambda/
│   ├── app.py
│   ├── requirements.txt
│   └── template.yaml
├── test/
│   ├── passport.json
│   └── index.html
└── README.md
```

## Constraints

- Keep the Lambda to a single Python file
- Keep the test page to a single HTML file
- No database, no auth, no streaming
- Prioritise simplicity and readability