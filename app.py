import streamlit as st
import requests
from google import genai
from google.genai import types
from streamlit_carousel import carousel
google_gemini_api_key = st.secrets["google_gemini_api_key"]
unsplash_access_key = st.secrets["unsplash_access_key"]



# API anahtarınızı apikey.py dosyasından alın
client = genai.Client(api_key=google_gemini_api_key)

generation_config = {
    "max_output_tokens": 2048,   # istediğiniz kadar artırabilirsiniz
    "thinking_level": "low",     # blog yazısı için "low" yeterli, hız kazandırır
}

def generate_blog(blog_title, keywords, num_words):
    prompt = f"""Generate a comprehensive, engaging blog post relevant to the given title "{blog_title}" and keywords "{keywords}". Make sure to incorporate these keywords in the blog post. The blog should be approximately {num_words} words in length, suitable for an online audience. Ensure the content is original, informative, and maintains a consistent tone throughout."""

    interaction = client.interactions.create(
        model="gemini-2.5-flash",
        input=prompt,
        generation_config=generation_config,
    )
    return interaction.output_text

# create image
def fetch_images(query, num_images):
    url = "https://api.unsplash.com/search/photos"
    params = {
        "query": query,
        "per_page": int(num_images),
        "client_id": unsplash_access_key,
    }
    response = requests.get(url, params=params)
    data = response.json()

    image_urls = []
    for result in data.get("results", []):
        image_urls.append(result["urls"]["regular"])
    return image_urls


def build_carousel_items(image_urls):
    items = []
    for i, url in enumerate(image_urls):
        items.append(
            dict(
                title="",
                text="",
                interval=None,
                img=url,
            )
        )
    return items


#set up yo wide mode
st.set_page_config(layout="wide")

#title of our app
st.title("InkLing: Spark an idea, let AI do the rest.")

#create a subheader
st.subheader("Your AI-powered writing companion for effortless blog creation")

#sidebar for user input
with st.sidebar:
    st.title("Input Your Blog Details")
    st.subheader("Enter details of the blog you want to generate")

    #Blog title
    blog_title = st.text_input("Blog title")

    #keywords_input
    keywords = st.text_area("Keywords (comma-separated)")

    #number of words
    num_words = st.slider("Number of words", min_value=250, max_value=1000, step=250)

    #number of images
    num_images = st.number_input("Number of Images", min_value=1, max_value=5, step=1)

    #submit button
    submit_button = st.button("Generate Blog")


# --- sidebar dışı, ana sayfa ---
if submit_button:
    
    with st.spinner("Images..."):
        search_query = f"{blog_title} {keywords.split(',')[0] if keywords else ''}"
        images = fetch_images(search_query, num_images)

    if images:
        st.subheader("Images")
        carousel_items = build_carousel_items(images)
        carousel(items=carousel_items)
    else:
        st.warning("Didn't find any pictures.")


    with st.spinner("..."):
        blog_content = generate_blog(blog_title, keywords, num_words)

    
    st.title("YOUR BLOG POST:")
    st.write(blog_content)