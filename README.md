# YouTube to Social Caption Generator

This application takes a YouTube video's transcript and turns it into engaging captions for different social media platforms e.g. LinkedIn, Instagram and Twitter (i.e. X) , making it easier to repurpose video content for posts.

## Getting Started

Required packages are in the requirements.txt file.
Before running the project, create a `.env` file in the project root and add your API key.

You can use either:
- `OPENAI_API_KEY` for OpenAI models, or
- `GEMINI_API_KEY` for Google Gemini models.

Example:

```env
OPENAI_API_KEY=your_openai_api_key
GEMINI_API_KEY=your_gemini_api_key
```

You only need to add the API key for the provider you plan to use. For security, make sure your `.env` file is included in `.gitignore` so your API keys are never committed to GitHub.
```
