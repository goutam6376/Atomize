Atomize AI Agent 🤖
Atomize is an AI-powered agent designed to analyze brand visibility and sentiment on YouTube. It moves beyond simple mention counting by calculating a Weighted Engagement Share of Voice (WESoV), providing marketing and content teams with actionable, data-driven insights.

This agent autonomously searches YouTube for a given keyword, analyzes the top 25 video results (including titles, descriptions, and transcripts), and quantifies how much of the conversation your brand owns compared to competitors.

✨ Features
Automated Data Collection: Fetches the top 25 YouTube videos, including statistics (views, likes, comments) and full transcripts.

Intelligent Content Analysis: Uses NLP to detect brand mentions within video titles, descriptions, and transcripts.

Sentiment Analysis: Determines the sentiment (positive, negative, neutral) surrounding each brand mention to calculate a Share of Positive Voice (SoPV).

Weighted SoV Calculation: Implements a unique WESoV formula that weights brand mentions by video engagement (views, likes, comments) and prominence (e.g., a mention in the title is worth more).

Interactive Dashboard: A user-friendly web interface built with Streamlit to input queries and visualize the results through interactive charts and tables.

Competitor Benchmarking: Directly compare your brand's SoV against a configurable list of competitors.

⚙️ How It Works
The agent follows a three-step pipeline to transform raw YouTube data into strategic insights:

Data Collection: The agent uses the YouTube Data API v3 to search for a query. It fetches metadata and statistics for the top 25 videos and then uses the youtube-transcript-api to pull the full transcript for each one.

NLP & Analysis: For each video, the agent scans the text (title, description, transcript) to identify mentions of the primary brand and its competitors. It calculates a Prominence Factor based on where the brand was mentioned and uses a sentiment analyzer to assign a Sentiment Multiplier.

SoV Calculation:

It first calculates a Video Visibility Score (VVS) for each video based on its engagement metrics.

This VVS is then used to calculate a Brand Impact Score (BIS) for each brand mentioned in the video, adjusted for prominence and sentiment.

Finally, all BIS scores are aggregated across the 25 videos to produce the final WESoV and SoPV percentages, which are displayed on the dashboard.

🛠️ Tech Stack
Core Logic: Python

Dashboard: Streamlit

Data Handling: Pandas

YouTube Interaction: Google API Python Client, YouTube Transcript API

NLP: VADER-Sentiment

Visualization: Plotly

🚀 Getting Started
Follow these steps to set up and run BrandVantage on your local machine.

Prerequisites
Python 3.8+

Visual Studio Code (or any other code editor)

1. Clone the Repository
Clone this project to your local machine.

git clone [https://github.com/goutam6376/Atomize.git](https://github.com/goutam6376/Atomize.git)
cd Atomize

2. Set Up a Virtual Environment
It's highly recommended to use a virtual environment.

# Create the virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

3. Install Dependencies
Install all the required Python packages.

pip install -r requirements.txt

(Note: You can create a requirements.txt file by running pip freeze > requirements.txt after installing the packages mentioned in the initial setup guide.)

4. Get Your YouTube API Key
This project requires a YouTube Data API v3 key.

Go to the Google Cloud Console.

Create a new project.

Enable the "YouTube Data API v3".

Go to "Credentials", create a new "API key", and copy it.

5. Configure the Agent
Open the config.py file.

Paste your API key into the YOUTUBE_API_KEY variable.

Customize the PRIMARY_BRAND and COMPETITOR_LIST with the brands you want to track.

# config.py
YOUTUBE_API_KEY = "YOUR_API_KEY_HERE"
PRIMARY_BRAND = "atomberg"
COMPETITOR_LIST = ["crompton", "havells", "orient electric", "usha"]

▶️ How to Run
With your virtual environment active, launch the Streamlit dashboard with the following command in your terminal:

streamlit run dashboard.py

Your web browser will automatically open the interactive dashboard. Enter a search query and click "Analyze Now"!

📂 Project Structure
BrandVantage/
├── venv/
├── aura_agent.py      # Core logic for data collection, analysis, and SoV calculation
├── dashboard.py       # The Streamlit web interface
├── config.py          # Configuration file for API keys and brand lists
├── README.md          # This file
└── requirements.txt   # List of Python dependencies
