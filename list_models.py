from google import genai

from config import gemini_api_key

def main():
    if not gemini_api_key:
        raise ValueError("GEMINI_API_KEY is not set. Please check your .env file.")

    with genai.Client(api_key=gemini_api_key) as client:
        for model in client.models.list():
            print(model.name)

if __name__ == "__main__":
    main()