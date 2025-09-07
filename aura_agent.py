import pandas as pd
from googleapiclient.discovery import build
from youtube_transcript_api import YouTubeTranscriptApi
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import config # Import variables from your config file

#  Data Collection 

def search_youtube(api_key, query, max_results=25):
    """Searches YouTube for a given query and returns video details."""
    youtube = build('youtube', 'v3', developerKey=api_key)
    
    search_request = youtube.search().list(
        q=query,
        part='snippet',
        type='video',
        maxResults=max_results
    )
    search_response = search_request.execute()

    video_ids = [item['id']['videoId'] for item in search_response['items']]
    
    video_request = youtube.videos().list(
        part='snippet,statistics',
        id=','.join(video_ids)
    )
    video_response = video_request.execute()
    return video_response['items']

def get_transcript(video_id):
    """Fetches the transcript for a given video ID."""
    try:
        transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join([d['text'] for d in transcript_list]).lower()
    except Exception as e:
        return "" # Return empty string if transcript is disabled or fails

# NLP & Analysis

def analyze_content(video_details, transcript, all_brands):
    """Analyzes video text for brand mentions and sentiment."""
    analyzer = SentimentIntensityAnalyzer()
    
    title = video_details['snippet']['title'].lower()
    description = video_details['snippet']['description'].lower()
    
    analysis = {"brands_mentioned": [], "sentiments": {}}

    for brand in all_brands:
        # Check for brand mentions and determine prominence
        prominence_factor = 0
        if brand in title:
            prominence_factor = 1.5
        elif transcript and brand in transcript[:int(len(transcript)*0.2)]: # Mention in first 20%
             prominence_factor = 1.2
        elif transcript and brand in transcript:
            prominence_factor = 1.0
        elif brand in description:
            prominence_factor = 1.0
            
        if prominence_factor > 0:
            analysis["brands_mentioned"].append(brand)
            
            # Simple sentiment analysis based on title
            sentiment_score = analyzer.polarity_scores(title)['compound']
            
            sentiment_multiplier = 1.0 # Neutral
            if sentiment_score >= 0.05:
                sentiment_multiplier = 1.25 # Positive
            elif sentiment_score <= -0.05:
                sentiment_multiplier = 0.6 # Negative
                
            analysis["sentiments"][brand] = {
                "prominence": prominence_factor,
                "sentiment_multiplier": sentiment_multiplier,
                "sentiment_is_positive": sentiment_score >= 0.05
            }
            
    return analysis

# SoV Calculation 

def calculate_sov(video_data):
    """Calculates VVS, BIS, and the final WESoV from the analyzed data."""
    df = pd.DataFrame(video_data)
    
    # Define weights for VVS
    w_v, w_l, w_c = 1, 5, 10
    
    # Calculate Video Visibility Score (VVS)
    df['views'] = pd.to_numeric(df['views'])
    df['likes'] = pd.to_numeric(df['likes'])
    df['comments'] = pd.to_numeric(df['comments'])
    df['vvs'] = (df['views'] * w_v) + (df['likes'] * w_l) + (df['comments'] * w_c)
    
    # Calculate Brand Impact Score (BIS) and Positive BIS
    df['brand_scores'] = df.apply(lambda row: {}, axis=1)
    df['positive_brand_scores'] = df.apply(lambda row: {}, axis=1)

    for index, row in df.iterrows():
        num_brands = len(row['analysis']['brands_mentioned'])
        if num_brands > 0:
            base_score = row['vvs'] / num_brands
            for brand, sentiment_data in row['analysis']['sentiments'].items():
                bis = base_score * sentiment_data['prominence'] * sentiment_data['sentiment_multiplier']
                row['brand_scores'][brand] = bis
                if sentiment_data['sentiment_is_positive']:
                    row['positive_brand_scores'][brand] = bis
    
    return df

#  Main Orchestration Function 

def run_analysis(query):
    """The main function to orchestrate the entire analysis pipeline."""
    all_brands = [config.PRIMARY_BRAND] + config.COMPETITOR_LIST
    
    #  Collect Data
    print(f"Searching YouTube for '{query}'...")
    videos = search_youtube(config.YOUTUBE_API_KEY, query)
    
    analyzed_data = []
    print("Analyzing videos...")
    for video in videos:
        video_id = video['id']
        transcript = get_transcript(video_id)
        analysis_result = analyze_content(video, transcript, all_brands)
        
        if analysis_result["brands_mentioned"]: # Only include videos that mention at least one brand
            analyzed_data.append({
                'video_id': video_id,
                'title': video['snippet']['title'],
                'views': video['statistics'].get('viewCount', 0),
                'likes': video['statistics'].get('likeCount', 0),
                'comments': video['statistics'].get('commentCount', 0),
                'analysis': analysis_result
            })

    if not analyzed_data:
        print("No relevant brand mentions found in the top results.")
        return pd.DataFrame(), {}
        
    # Calculate SoV
    print("Calculating Share of Voice...")
    results_df = calculate_sov(analyzed_data)

    # Aggregate results for the final dashboard
    total_brand_impact = {}
    total_positive_brand_impact = {}

    for brand in all_brands:
        total_brand_impact[brand] = results_df['brand_scores'].apply(lambda x: x.get(brand, 0)).sum()
        total_positive_brand_impact[brand] = results_df['positive_brand_scores'].apply(lambda x: x.get(brand, 0)).sum()

    # Filter out brands with zero impact
    final_sov = {k: v for k, v in total_brand_impact.items() if v > 0}
    final_sopv = {k: v for k, v in total_positive_brand_impact.items() if v > 0}

    print("Analysis complete.")
    return results_df, final_sov, final_sopv