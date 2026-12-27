import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_ai_client():
    """Create and return an OpenRouter API client."""
    api_key = os.getenv("OPENROUTER_API_KEY")
    base_url = os.getenv(
        "OPENROUTER_BASE_URL",
        "https://openrouter.ai/api/v1"
    )

    if not api_key:
        raise ValueError(
            "OPENROUTER_API_KEY is missing. Check your .env file."
        )

    return OpenAI(
        api_key=api_key,
        base_url=base_url
    )


def generate_ai_response(prompt, system_prompt=None):
    """Generate a response using the configured AI model."""
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")

    if system_prompt is None:
        system_prompt = (
            "You are LeadPilot AI, an intelligent B2B sales "
            "and lead management assistant. Give clear, "
            "professional, practical responses."
        )

    client = get_ai_client()

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": str(prompt)}
        ]
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The AI model returned an empty response.")

    return content.strip()


def generate_lead_summary(lead):
    """Generate a short summary of a lead."""
    lead_data = json.dumps(lead, ensure_ascii=False, indent=2, default=str)

    prompt = f"""
    Analyze the following sales lead and write a concise summary
    in 2-3 sentences.

    Only use the information provided. Do not invent facts.

    Lead information:
    {lead_data}
    """

    return generate_ai_response(prompt)


def generate_personalized_email(lead, purpose="Introduce our services"):
    """Generate a personalized sales email for a lead."""
    lead_data = json.dumps(lead, ensure_ascii=False, indent=2, default=str)

    prompt = f"""
    Write a professional and personalized B2B sales email.

    Email purpose: {purpose}

    Lead information:
    {lead_data}

    Requirements:
    - Use the contact person's name if available.
    - Mention the company name if available.
    - Keep the email friendly and professional.
    - Include a suitable subject line.
    - Avoid unsupported claims or invented information.
    - Do not pretend the email has already been sent.
    """

    return generate_ai_response(prompt)


def generate_next_action(lead):
    """Recommend the next sales action for a lead."""
    lead_data = json.dumps(lead, ensure_ascii=False, indent=2, default=str)

    prompt = f"""
    Analyze this sales lead and recommend the most appropriate
    next action for the sales team.

    Lead information:
    {lead_data}

    Provide:
    1. Recommended action
    2. Reason for this recommendation
    3. Suggested priority (High, Medium, or Low)

    Keep the recommendation practical and concise.
    Do not invent information.
    """

    return generate_ai_response(prompt)
