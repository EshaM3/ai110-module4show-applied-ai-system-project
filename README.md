# Sound & Story Music Recommender

## Original/Previous Project: 🎵 Music Recommender Simulation

In the original, previous project, I built a small music recommender system in which the user provides data in the main file regarding their song preferences. These included a desired song's genre, mood, energy, valence, danceability, and acousticness. The program would then load a csv of songs and their data, score them based on the given user preferences and a weightage formula, and then provide the user with a set of top 5 song recommendations with explanations for their rankings.

---

## Current Project Summary

In this new, extended project, the program asks the users if they want to be recommended songs based on a description for what the lyrics of a song should match or the original user preferences profile. 

If the user chooses to be recommended with the user preferences profile, they will be prompted with questions this time instead of loading them before running the program. The mood metric is replaced with instrumentalness and explicit metrics. If a user wants only instrumental songs or no explicit songs, these filters will be applied before recommending songs. A new large dataset of songs and these metrics are now used for this purpose.

If the user chooses to be recommended with a lyric description, the program will use its input as a RAG query and will score each of 25 unique song lyrics (27 total) to find the top 3 choices. These choices will be included with the score and artist as before, plus an LLM-generated description of what the song lyrics are about and how they fit the user's description.

Overall, the previous project received an upgrade in data range and quality for its original use. And now it also uses RAG to provide a new music recommendation avenue that is based on the meanings of each song's lyrics.

---

## Architecture Overview

The system design diagram shows what I described in the summary more clearly. 

At the start, the songs and their data values are loaded from a CSV file `songs_new.csv`.

The user is given two choices: 

1. Provide a User Preferences profile of information for a top-5 music recommendation list
2. Provide a description for what you want your recommended songs' lyrics to fit

If the first option is chosen, as before, the preferences and song data will be used to score each song based on a weightage formula. And then, five top songs will be chosen. In the ouput, the user will see each song title, artist, score, and score breakdown for each of the five songs.

If the second option is chosen, the user will be prompted to write in their desired lyrical description. The lyrics in the `lyrics.md` file is then broken down by sections divided by "\n\n" or line skips. Each section is a set of lyrics for a song with an index corresponding to their song's index in the CSV file. Each section is scored using the user query based on number of token appearances (excluding stop words). The top five songs are each sent as retrieved snippets to the LLM to generate song lyric summaries and how they connect to the query. In the output, the user will see each song title, artist, score, and LLM-generated explanation for each of the five songs.

---

## Setup Instructions

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the lyric recommender tests with:

```bash
python -m pytest tests/ -v 2>&1
```

---

## Sample Interactions (LLM/RAG)

### Example 1

Input: We are going to go really far if we just work really hard.

Output:
==================================================
  Top 5 Recommendations
==================================================

  #1  Comedy - Gen Hoshino
       Match Score: 3
  --------------------------------------------------
    * Okay, let's analyze this song.

The lyrics depict a relationship built on deception and a desire for self-discovery, ultimately culminating in a celebration of shared absurdity and a longing for something more. The speaker is grappling with feelings of inadequacy and a need to create their own identity, suggesting a journey of self-acceptance and a rejection of imposed norms. The repeated emphasis on “comedy” and “ridiculous everyday life” points to a playful and lighthearted dynamic, masking deeper emotional complexities. The imagery of “dancing on a creaking bed” and “rolling around in laughter” reinforces this sense of joy and freedom from constraints. The repeated phrase "Here's what happened today" suggests a cyclical nature to the relationship and a focus on present moments. The overall tone is one of hopeful acceptance and a desire to embrace the unexpected.

The song is strongly linked to the user's description of “We are going to go really far if we just work really hard.” The lyrics suggest a shared effort and a desire to overcome challenges through a playful and unconventional approach. The focus on creating a life of their own, embracing absurdity, and finding joy in the present moment all point to this theme.

  #2  I Won't Give Up - Jason Mraz
       Match Score: 2
  --------------------------------------------------
    * The lyrics describe a theme of perseverance and mutual support, with the speaker offering unwavering love and encouragement to a partner, suggesting a journey towards a shared goal. The speaker is actively working towards a future together, emphasizing the importance of their relationship and the value of their connection. The imagery of looking up to the stars and the “burning” of the stars suggests a shared hope and a belief in a brighter future, despite challenges. The repeated refrain “We got a lot to learn” reinforces the idea of growth and shared understanding.

  #3  Solo - Dan Berk
       Match Score: 2
  --------------------------------------------------
    * The lyrics express a feeling of deep sadness and longing, primarily centered around the pain of a breakup and the subsequent isolation. The speaker feels like they are trapped and unable to move on, constantly reliving the past and feeling lost. They express a desire for connection but are ultimately alone, struggling with heartbreak and a sense of hopelessness. The repeated refrain "I'm broken hearted" and "I wanna ooh" highlights the intense emotional turmoil. The lines about “dancing on my own” and “nobody” suggest a desperate attempt to escape the pain and loneliness. The overall tone is one of profound sadness and a yearning for something to alleviate the current suffering.

  #4  Photograph - Boyce Avenue;Bea Miller
       Match Score: 2
  --------------------------------------------------
    * Okay, let's analyze this song.

The lyrics depict a theme of enduring love and resilience, particularly in the face of hardship. “Loving can hurt, but it’s the only thing that I know” suggests a deep, unwavering connection that’s not easily shaken. The repeated emphasis on “we keep this love in a photograph” and “we made these memories for ourselves” highlights a cherished, stable relationship built on shared experiences. The imagery of “eyes never closing” and “hearts never broken” reinforces the idea of a profound and enduring emotional bond.  The song speaks of a desire to be held close and protected, suggesting a need for constant reassurance and support.  The final lines, “Wait for me to come home,” express a longing for reunion and a steadfast commitment to the relationship.  The imagery of the necklace and heartbeat further reinforces the idea of a deeply personal and significant connection.

Essentially, the song is about a love that’s strong, enduring, and deeply cherished, offering comfort and security in times of difficulty.

  #5  93 Million Miles - Jason Mraz
       Match Score: 2
  --------------------------------------------------
    * The lyrics are about the feeling of longing for home and the importance of staying true to one’s roots, particularly when facing challenges. The speaker expresses a desire to “go really far” and “work really hard,” suggesting a journey with a strong sense of purpose and a need for stability. The imagery of “a beautiful light” and “a glorious night” reinforces this feeling of hope and optimism, while the repeated phrase “You’re never alone” emphasizes the comfort and security of belonging. The final lines directly address the desire to return home, signifying a fundamental need for connection and a sense of rootedness.

==================================================



### Example 2

Input: A girl is dancing her heart out in hopes of winning a competition

**Note**: This description does not seem to match the list of songs as well, so the bot seems to provide only a top 3 list of loose connection.

==================================================
  Top 3 Recommendations
==================================================

  #1  At My Worst - Andrew Foy;Renee Foy
       Match Score: 3
  --------------------------------------------------
    * The lyrics describe a girl dancing with a hopeful, perhaps desperate, desire for love and validation. She’s seeking someone who will accept her flaws and support her, particularly in a challenging situation – a competition – and ultimately, she’s willing to do anything to be with that person. The repeated emphasis on “I’ll be right here” suggests a strong, unwavering commitment.

  #2  Comedy - Gen Hoshino
       Match Score: 2
  --------------------------------------------------
    * The lyrics depict a girl dancing with someone, suggesting a competition or a moment of joyful celebration. She’s expressing a desire for a “comedy with you” and a feeling of being “dancing on a creaking bed,” indicating a lighthearted and perhaps slightly chaotic, but ultimately joyful, experience. The repeated phrase “Any and every day is a comedy with you” reinforces this idea of a shared, playful existence.  The lyrics also hint at a feeling of being “inferior” and a desire to “realize my brilliance,” suggesting a journey of self-discovery and a rejection of societal expectations.  The overall tone is one of carefree joy and a celebration of the present moment.

  #3  Bella Luna - Jason Mraz
       Match Score: 2
  --------------------------------------------------
    * The song is about a girl dancing with a hopeful and passionate spirit, seeking a competition and hoping to win. The lyrics describe her dancing, expressing a desire for a significant connection and a feeling of being captivated by someone. The imagery of a “moon” and “stars” suggests a dreamlike, perhaps romantic, setting. The repeated “Bella” and “Luna” reinforces the theme of beauty and a longing for a special connection. The song’s core focus is on a romantic pursuit and the feeling of being swept away by a captivating figure.

==================================================

---

## Design Decisions

I made it a branching set of programs so that the user can enjoy the traditional way of song recommendations based on musical data (similar to Spotify) as well being able to find a song that will fit a certain situation or life circumstance that they are going through lyrically. They can get the best of both worlds. 

Initially, I did want RAG to search the internet for extra songs to add to the data instead of having a preloaded file, but not only did this seem a bit too complex for me, but I wasn't sure of the accuracy of the information and data that it would find. So, I found a CSV of songs and chose certain columns from Kaggle, and I found the first 27 songs' lyrics and used them in a `lyrics.md` file for the RAG program to parse through instead.

Since I have two separate data files, the tradeoff is a lack of a deduplication feature, currently. It is hard to remove duplicate songs before the lyrics are retrieved and scored because the song-to-lyric connection is not determined early in the process. The retrieved snippet's index in the lyric file is used to match with the song index in the CSV. I could have made a lyrics column for the songs in the CSV, but this seemed a bit messy as it was bleeding the RAG data and functionality into the User Preferences data and functionality. This was a tradeoff that can possibly be reworked in the future, though.

---

## Testing Summary

Everything works without any major errors, but there seem to be two quality-related issues:

1. Lack of deduplication of duplicate song data as I mentioned in the previous section
2. Sometimes, if my query is very unrelated to the songs that are available to be recommended to me, the song descriptions will lead with "This song is about..." and describe my query first rather than what the song is actually about. This bleeds into the rest of the explanation inaccurately.

To expand more on note two, this was the query that first exposed the error to me:
Input: Going to space with my best friends. But we're all really scared

First two songs' output:

  #1  Lucky - Jason Mraz;Colbie Caillat
       Match Score: 3
  --------------------------------------------------
    * Okay, let's break down this song.

The lyrics describe a scenario of a space journey with friends, emphasizing fear and longing for connection. The repeated phrase "Lucky I'm in love with my best friend" suggests a deep, perhaps idealized, relationship built on shared vulnerability and support. The imagery of “sailing through the sea” and “an island where we’ll meet” evokes a feeling of escape and a desire for a safe, loving haven. The overall tone is one of hopeful longing and a quiet, persistent desire for companionship amidst uncertainty.

Essentially, the song is about a romantic relationship built on trust and shared experience, particularly in the face of fear and the vastness of space. It’s a heartfelt expression of finding solace and love in a difficult situation.

  #2  I Won't Give Up - Jason Mraz
       Match Score: 3
  --------------------------------------------------
    * The lyrics depict a journey to space with friends, emphasizing a shared fear and a desire to overcome it. The speaker is offering unwavering support and love, suggesting a theme of resilience and a commitment to enduring hardship together. The repeated phrase "We got a lot to learn" implies a journey of growth and understanding, potentially reflecting the challenges of space travel and the importance of friendship in navigating those difficulties. The overall tone is hopeful and reassuring, suggesting a focus on connection and mutual strength.


This would likely require more of a prompt engineering fix. I recently tried to employ fixes (for both this and reducing prompt length to only 7 sentences), but the issue described in point 2 could not be entirely removed. Here is the updated output:

=================================================
  Top 5 Recommendations
==================================================

  #1  Lucky - Jason Mraz;Colbie Caillat
       Match Score: 3
  --------------------------------------------------
    * Okay, let’s analyze this song.

The lyrics are primarily about a feeling of intense, hopeful love and longing for a significant other, particularly a best friend. The speaker expresses a deep sense of luck and privilege in being in this loving relationship, and a desire for a future filled with shared experiences and a comforting connection.  The imagery of sailing through the sea, meeting an island, and being “coming home again” reinforces the idea of a journey and a return to a place of comfort and belonging.  The repeated phrases “lucky” and “I’ll wait for you” highlight the speaker’s unwavering devotion and anticipation for this relationship.

Based on your description of going to space with your best friends, and the overall tone of the lyrics, it seems the song is about the profound and potentially overwhelming feeling of being separated from someone you deeply care about, and the hope of reunion. The lyrics depict a yearning for a connection that transcends physical distance, suggesting a longing for a shared experience and a future built on unwavering love.

  #2  I Won't Give Up - Jason Mraz
       Match Score: 3
  --------------------------------------------------
    * Okay, let's analyze this song.

The lyrics primarily revolve around a feeling of unwavering support and enduring love, particularly in the face of uncertainty and fear. The speaker expresses a deep commitment to their friends, suggesting a strong bond and a desire to remain together.  They describe a shared journey, symbolized by “going to space,” and emphasize the importance of their friendship, highlighting that they “got a lot to learn” and “are worth it.”  The repeated phrase “I’m still looking up” reinforces this sense of hope and a continued connection, despite challenges.  The overall tone is one of resilience and a steadfast dedication to the friendship, even when faced with daunting circumstances.

  #3  Lucky - Jason Mraz;Colbie Caillat
       Match Score: 3
  --------------------------------------------------
    * Okay, let’s analyze this song.

The lyrics are primarily about a feeling of intense, hopeful love and longing for a significant other, particularly a best friend. The speaker expresses a deep sense of luck and privilege in being in this loving relationship, and a desire for a future filled with shared experiences and a comforting connection.  The imagery of sailing through the sea, meeting an island, and being “coming home again” reinforces the idea of a journey and a return to a place of comfort and belonging.  The repeated phrases “lucky” and “I’ll wait for you” highlight the speaker’s unwavering devotion and anticipation for this relationship.

  #4  I'm Yours - Jason Mraz
       Match Score: 2
  --------------------------------------------------
    * Okay, let's analyze this song.

The lyrics describe a group of friends embarking on a space journey, but they are all apprehensive about it. The speaker expresses a desire to “win some or learn some,” suggesting a sense of adventure and a willingness to push boundaries.  The repeated phrase “I’m yours” indicates a feeling of being completely devoted and reliant on the group, possibly suggesting a strong bond and a shared experience.  The song’s tone is one of carefree excitement mixed with underlying fear, highlighting the challenges and uncertainties of such a momentous occasion.  The lyrics focus on a feeling of being “free” and “uncomplicated,” implying a desire to escape the ordinary.

Based on this, the song is about a group of friends experiencing a thrilling, yet potentially daunting, space adventure, emphasizing their shared connection and the desire for a carefree, uncomplicated experience.

  #5  I'm Yours - Jason Mraz
       Match Score: 2
  --------------------------------------------------
    * Okay, let's analyze this song.

The lyrics describe a group of friends embarking on a space journey, but they are all apprehensive about it. The speaker expresses a desire to “win some or learn some,” suggesting a sense of adventure and perhaps a bit of fear mixed with excitement. The repeated phrase “It cannot wait, I’m sure” indicates a feeling of urgency and a need to move forward, possibly driven by a desire to overcome their anxieties. The song’s overall tone is one of youthful exuberance tinged with underlying nervousness, reflecting the experience of venturing into the unknown.

Based on this, the song is about a group of friends experiencing a thrilling, yet potentially frightening, journey into space.

==================================================

---

## Reflection

This was a fun project which helped me learn a lot more about system design and its complexities and compounding of errors as I implemented the RAG solution to the original music recommender model. It was nice reproducing a RAG solution as well but in a different way. Previously, I used it to look at multiple documentation files and provide a specific answer to a question. This time, the program is only looking at one big file of snippets that need to be scored in one place (as opposed to different files receiving a score first). Then, each of the top snippets received their own prompt generation pieces which needed to be sent back and matched with the correct song's index and data before being formatted in a neat output. Seeing different use cases of RAG helps me understand its range a lot more.

As mentioned before, the limitations and biases in my system can likely be found in the prompt engineering. Sometimes a very unrelated query can negatively affect the accuracy of the song lyrics's summary. I have tried fixing the prompt quite a bit and re-testing, but this did not properly remove the issue entirely. It now only sometimes does this. 

The actual scoring of the song lyrics based on prompt is also - of course - a very loose matching process. Semantic meanings of songs can already be filled with complexities, metaphors, and ambiguity, so trying to match songs based on simple queries is already a bit of a big endeavor. The process of matching is very simplified: how many times do query tokens (excluding stop words) appear in the song lyrics? And this would be a very simplified score that may not have enough weight. But I think it's a good start and has produced an entertaining product that can have decent output considering the simplicity.

I don't believe this can be misused as long as it is treated as a product for entertainment. Currently, the RAG phase is more on the simple and sometimes error-prone side of things. Don't integrate that into a serious song recommendation software. But it can be used for a silly song recommendation integration.

---

## System Design Mermaid File Screenshots

![System Design part 1](assets/image.png)
![System Design part 2](assets/image2.png)