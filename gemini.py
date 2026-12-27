"""Handles all communication with the Gemini API for TripSmart."""

import json
import os

import requests
import streamlit as st

# Models selectable in the app's "Gemini model" dropdown.
# Keep this in sync with https://ai.google.dev/gemini-api/docs/models
AVAILABLE_MODELS = [
    ("gemini-3.8-flash", "Gemini 3.8 Flash (recommended — fast, current)"),
    ("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite (cheapest/fastest)"),
    ("gemini-4-argon", "Gemini 4 Argon (most capable, costs more)"),
    ("gemini-2.5-flash", "Gemini 2.5 Flash (older — needs prior account access)"),
    ("gemini-2.5-pro", "Gemini 2.5 Pro (older — needs prior account access)"),
]

RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "destination": {"type": "string"},
        "tripSummary": {"type": "string"},
        "currency": {"type": "string"},
        "budgetBreakdown": {
            "type": "object",
            "properties": {
                "lodging": {"type": "number"},
                "food": {"type": "number"},
                "activities": {"type": "number"},
                "transport": {"type": "number"},
            },
            "required": ["lodging", "food", "activities", "transport"],
        },
        "budgetNote": {"type": "string"},
        "days": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "dayNumber": {"type": "number"},
                    "title": {"type": "string"},
                    "activities": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "time": {"type": "string"},
                                "name": {"type": "string"},
                                "note": {"type": "string"},
                            },
                            "required": ["time", "name", "note"],
                        },
                    },
                    "food": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "name": {"type": "string"},
                                "type": {"type": "string"},
                                "note": {"type": "string"},
                                "priceLevel": {"type": "string"},
                            },
                            "required": ["name", "type", "note", "priceLevel"],
                        },
                    },
                },
                "required": ["dayNumber", "title", "activities", "food"],
            },
        },
        "alternateDestinations": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "reason": {"type": "string"},
                },
                "required": ["name", "reason"],
            },
        },
    },
    "required": [
        "destination", "tripSummary", "currency", "budgetBreakdown",
        "budgetNote", "days", "alternateDestinations",
    ],
}


def _api_key():
    """Looks for the key in Streamlit secrets first, then environment variables."""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY")


def _build_prompt(form: dict) -> str:
    destination = (form.get("destination") or "").strip()
    if destination:
        destination_line = f"Destination: {destination}"
    else:
        destination_line = (
            "Destination: not chosen yet — pick a real, well-matched destination for "
            "this budget and these interests, and explain the pick in tripSummary."
        )

    interests = form.get("interests") or []
    interests_line = ", ".join(interests) if interests else "general sightseeing"

    return f"""You are a meticulous, budget-aware trip planner. Build a realistic, specific trip plan — real neighborhoods, real-sounding venues and dishes, no placeholder names like "Local Restaurant."

{destination_line}
Trip length: {form['days']} days
Travelers: {form['travelers']}
Total budget: {form['currency']} {form['budget']} for the whole trip, all travelers combined
Interests: {interests_line}
Pace: {form['pace']}

Requirements:
- budgetBreakdown values are amounts in {form['currency']} and must sum to approximately the total budget.
- budgetNote is one sentence on whether this budget is tight, comfortable, or generous for this trip, and why.
- Each day needs 2-4 activities with a rough time and a one-sentence note, plus 1-2 food picks with a price level ("$", "$$", or "$$$") that fits the remaining budget.
- alternateDestinations: 2 short suggestions of other places that would suit this budget and these interests better or similarly well, each with a one-sentence reason. If the user already picked a great-fitting destination, these can be close variants (e.g. a nearby region) rather than replacements.
- Keep every note to one short sentence. Be specific, not generic."""


def generate_trip_plan(form: dict) -> dict:
    """Calls Gemini and returns the parsed trip plan dict. Raises RuntimeError on failure."""
    api_key = _api_key()
    if not api_key:
        raise RuntimeError(
            "No Gemini API key found. Add GEMINI_API_KEY to .streamlit/secrets.toml "
            "(or set it as an environment variable), then restart the app."
        )

    model = form.get("model") or AVAILABLE_MODELS[0][0]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    body = {
        "contents": [{"role": "user", "parts": [{"text": _build_prompt(form)}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": RESPONSE_SCHEMA,
            "temperature": 0.9,
        },
    }

    try:
        res = requests.post(url, params={"key": api_key}, json=body, timeout=60)
    except requests.RequestException as e:
        raise RuntimeError(f"Could not reach Gemini: {e}") from e

    if not res.ok:
        raise RuntimeError(
            f"Gemini request failed ({res.status_code}) using model \"{model}\". "
            f"If this says the model wasn't found or isn't accessible, try a different "
            f"model from the dropdown. {res.text[:200]}"
        )

    data = res.json()
    try:
        text = data["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError):
        raise RuntimeError("Gemini returned an empty response. Try again.")

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        raise RuntimeError("Could not parse the plan Gemini returned. Try again.")
