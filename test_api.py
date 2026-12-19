from google import genai

client = genai.Client()  # reads GEMINI_API_KEY from the environment

alert = {
    "ip": "203.0.113.7",
    "failed": 14,
    "window_min": 3,
    "usernames": ["root", "admin", "oracle"],
    "success_after": False,
}

resp = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=f"Summarize this SSH alert for a SOC analyst: {alert}",
)
print(resp.text)
