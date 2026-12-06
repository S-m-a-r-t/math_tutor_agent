# Math Tutor

A Streamlit tutor for math questions, hints, and feedback on student work.
Gemini 3.1 Flash-Lite checks scope before Gemini 3.8 Flash answers.

The tutor remembers recent turns and a short summary of the current problem
for the current chat. **New chat** clears both. A browser reload may start
a fresh session.

## Deploy on Streamlit Community Cloud

Choose this GitHub repository and set the main file path to `app.py`.
Streamlit installs the dependencies from `requirements.txt`. Enter your Gemini
key as a top-level `GEMINI_API_KEY` in the app's Secrets settings.

After deployment, open the URL and ask: “How do I find the area? One side is
8.” Then reply “A rectangle” and “5” when asked for the other side. The tutor
should carry the side length of 8 forward and explain the area of 40 square
units. Try “Tell me a joke” to check the scope redirect.
