#step1
import asyncio
import os
from youtube_transcript_api import YouTubeTranscriptApi 
from agents import Agent, Runner, WebSearchTool, function_tool, ItemHelpers, set_default_openai_api, set_default_openai_client, trace
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import List

#step 2 gemini api key and configure--------------------------------------------------------------------------------------------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai"


#STEP3
gemini_async_client = AsyncOpenAI(
    api_key=GEMINI_API_KEY,
    base_url= GEMINI_BASE_URL,
)
set_default_openai_client(gemini_async_client)
set_default_openai_api("chat_completions")

#synchronous client for tools
gemini_client = OpenAI(
    api_key=GEMINI_API_KEY,
    base_url=GEMINI_BASE_URL,
)

#defining tools for the agent
#Tool: Generate social media content from transcript
@function_tool
def generate_content(video_transcript: str, social_media_platform: str):
        print(f"Generating social media content for {social_media_platform}...")
        
        response = gemini_client.chat.completions.create(
            model="gemini-3.6-flash",
            messages=[{
                "role": "user", "content": f"Here is a new video transcript: "
                                            f"Generate a social media post on:"
            }],
            max_tokens=2500
        )
        
        return response.choices[0].message.content
    
        #step 5 - defining the agent
        
@dataclass
class Post :
            platform: str
            content : str
            
            
content_writer_agent = Agent(
    name="Content Writer Agent",
    instructions="""
    You are a talented content writer who writes engaging,
    humorous, informative, and highly readable social media posts.

    You will be given a video transcript and social media posts.

    You will generate a social media post based on the video
    transcript and the requested social media platform.

    You may search the web for up-to-date information on the topic
    and fill in useful details if needed.
    """,
            model="gemini-3.6-flash",
            tools=[generate_content] ,
            output_type=List[Post],          
            )

        #step6: define helper functions
        #fetch transcript from a yt video using the video id
def get_transcript(video_id: str, languages: list = None) -> str:
        """
            Retrieves the transcript for the YT video. 
            Args: 
                video_id(str): The YT video ID.
                languages(list, optional): List of language codes to try, in order 
                                Defaults to ["en"] if None.                             
            Returns:
                str: The concatenated transcript text.
            
            Raises:
                Exception: If transcript retrieval fails, with details about issue           
        """
            
        if languages is None:
            languages = ["en"]
                
        try:
                # Use the YT transcript API
            ytt_api = YouTubeTranscriptApi()
            fetched_transcript = ytt_api.fetch(video_id, languages=languages)
                
                #More efficiaent way to concatenate all text snippets 
            transcript_text = " ".join(snippet.text for snippet in fetched_transcript)
                
            return transcript_text
        
        except Exception as e:
                #Handle specific YT transcript API exceptions
            from youtube_transcript_api._errors import(
                CouldNotRetrieveTranscript,
                VideoUnavailable,
                InvalidVideoId,
                NoTranscriptFound,
                TranscriptsDisabled
            )
                
            if isinstance(e, NoTranscriptFound):
                error_msg = f"No transcript found for video {video_id} in language"
            elif isinstance(e, VideoUnavailable):
                error_msg = f"Video {video_id} is unavailable"
            elif isinstance(e, InvalidVideoId):
                error_msg = f"Invalid Video ID: {video_id}"
            elif isinstance(e, TranscriptsDisabled):
                error_msg = f"Transcripts disabled for video {video_id}"
            elif isinstance(e, CouldNotRetrieveTranscript):
                error_msg = f"e, Could not retrieve transcript for {video_id}"
            else: 
                error_msg = f"An unexpected error occurred: {str(e)}"
                    
            print(f"Error: {error_msg}")
            raise Exception(error_msg) from e
            
            
async def main():
    video_id = "OZ5OZZZ2cvk"
    transcript = get_transcript(video_id)
    
    msg = f"Generate a LinkedIn Post and an instagram caption based on this video transcript: {transcript}"
    
    #Package input for the agent 
    input_items = [{"content": msg, "role": "user"}]
    
    # Run content writer agent
    with trace("Writing content"):
        result = await Runner.run(content_writer_agent, input_items)
        output = ItemHelpers.text_message_outputs(result.new_items)
        print("Generated Post:\n", output)

if __name__ == "__main__":
    asyncio.run(main())

