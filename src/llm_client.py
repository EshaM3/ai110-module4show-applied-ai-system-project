"""
Gemini client wrapper used by the extended Music Recommender.

Handles:
- Configuring the Gemini client from the GEMINI_API_KEY environment variable
- RAG style answers that use only retrieved snippets

Experiment with:
- Prompt wording
- Refusal conditions
- How strictly the model is instructed to use only the provided context
"""

import os
import google.generativeai as genai

# Central place to update the model name if needed.
# You can swap this for a different Gemini model in the future.
GEMINI_MODEL_NAME = "gemma-3-1b-it"


class GeminiClient:
    """
    Simple wrapper around the Gemini model.

    Usage:
        client = GeminiClient()
        answer = client.answer_from_snippets(query, snippets)
    """

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Missing GEMINI_API_KEY environment variable. "
                "Set it in your shell or .env file to enable LLM features."
            )

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(GEMINI_MODEL_NAME)


    def answer_from_snippets(self, description, snippets):
        """
        # TODO: There is one query, 5 snippets. I want to go through each snippet and generate a
        # prompt connecting the query to each snippet. Then, return a list of strings that are joined.
        # by a ';'. This will be used by lyric_recommender's answer_rag method.

        Generate an answer using only the retrieved snippets.

        snippets: list of strings selected by LyricRecommender.retrieve

        The prompt:
        - Shows each snippet
        - Instructs the model to rely only on these snippets
        - Requires an explicit "I don't have any song lyrics to match your description with." refusal when needed
        """

        if not snippets:
            return "I don't have any song lyrics to match your description with."

        explanations = []
        # for text in snippets:
        #     explanations.append(text)

        # context = ";".join(explanations)

        for lyrics in snippets:

            prompt = f"""
You are a cautious song analyzer helping users understand what a song's lyrics are about.
You also help users understand why they were recommended a certain song based on a description they gave.

You will receive:
- A song's lyrics that were recommended to the user based on the description they gave
- A user description of what they want their song's lyrics to be about

Your job:
- Using only the lyrics, first only summarize what the lyrics are about alone. 
- Then, using both the lyrics and description, explain how the lyrics might fit the description.
- If there are no lyrics, refuse to guess.

Lyrics:
{lyrics}

User description:
{description}

Rules:
- Use only the information in the lyrics. Do not invent new meanings, things, events, or people that are neither mentioned in the lyrics. 
- Do not mix the description's meaning and the lyrics's meaning. They are separate things. Only relate the two after explaining what the lyrics are about first.
- Keep responses up to 7 sentences long at maximum.
- If the lyrics are not enough to answer at all, reply exactly:
  "This is not a strong enough match for me to be able to describe this song recommendation's significance."
"""

            response = self.model.generate_content(prompt)
            explanations.append((response.text or "").strip())

        return explanations