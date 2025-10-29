import os
from typing import List
import google.generativeai as genai

class ContentGenerator:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
            
        # Configure the Google Generative AI
        genai.configure(api_key=api_key)
        
        # Initialize the model (without testing to avoid quota usage)
        try:
            self.model = genai.GenerativeModel('gemini-2.5-pro')
        except Exception as e:
            print(f"Error initializing Gemini model: {e}")
            raise ValueError(f"Unable to initialize Gemini model. Error: {str(e)}")
        
        # Define the prompt template
        self.template = """You are a professional educational content creator. Create a concise but comprehensive lesson outline for:
{content}

Structure:
# Title
## Objectives
- (2-3 key learning goals)
## Key Concepts
- (main points)
## Content
- (core material with brief examples)
## Activities
- (1-2 engaging exercises)
## Summary
- (key takeaways)

For each section (except Title), suggest 1-2 relevant images that would help students understand the content better. Include image suggestions in the format:
[IMAGE: description of what the image should show]

Be direct and concise. Use bullet points."""
    
    def generate(self, content, slide_count=None):
        try:
            # Preprocess and clean the content
            combined_content = " ".join(content) if isinstance(content, list) else content
            combined_content = combined_content.strip()

            # Limit input size to prevent long processing times
            max_input_length = 4000
            if len(combined_content) > max_input_length:
                combined_content = combined_content[:max_input_length] + "..."

            # Prepare the prompt
            prompt = self.template.format(content=combined_content)

            # If slide_count is specified, modify prompt to generate that many sections
            if slide_count:
                prompt += f"\n\nIMPORTANT: Generate exactly {slide_count} main sections (not including Title and Summary). Adjust the content structure accordingly."

            # Generate the presentation content
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config={
                        'temperature': 0.3,
                        'top_p': 0.95,
                        'max_output_tokens': 2048,
                    }
                )

                if response and response.candidates:
                    # Extract text from the first candidate's content parts
                    candidate = response.candidates[0]
                    if candidate.content and candidate.content.parts:
                        text_content = ''.join(part.text for part in candidate.content.parts if hasattr(part, 'text'))
                        if text_content.strip():
                            return text_content.strip()
                        else:
                            raise Exception("Generated content is empty")
                    else:
                        raise Exception("No content parts in response")
                else:
                    raise Exception("No response candidates")

            except Exception as e:
                print(f"[ERROR] Generation error: {str(e)}")
                raise Exception(f"Content generation failed: {str(e)}")

        except Exception as e:
            print(f"[ERROR] Content generation error: {e}")
            raise Exception(f"Failed to generate content: {str(e)}")
