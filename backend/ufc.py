from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from datetime import date, datetime
from pydantic import BaseModel, Field
from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import requests
from bs4 import BeautifulSoup
from langchain_tavily import TavilySearch
from urllib.parse import urlparse, urljoin

load_dotenv()

@tool('search_tool', description="Search the internet to respond to the user's query")
def search_tool(query:str) -> str:
    search = TavilySearch(max_results=5, include_images=True)
    result = search.invoke(query)
    if isinstance(result, dict) and 'results' in result:
        output = []
        for r in result['results']:
            output.append(f"URL: {r.get('url', '')}\nContent: {r.get('content', '')}")
        return '\n\n'.join(output)
    return str(result)

@tool("web_scraper_tool", description="Scrape a webpage for detailed fighter information to answer the user's query")
def web_scraper_tool(url:str) -> str:
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        text = soup.get_text(separator='\n', strip=True)

        image_tag = soup.find('img', class_='profile-image photo')
        image = image_tag['src'] if image_tag else None

        lines = [line for line in text.split('\n') if len(line.strip()) > 5]
        text = '\n'.join(lines)

        if len(text) > 30000:
            text = text[:30000] + "\n... [content truncated]"

        print("SCRAPED CONTENT: ", text[:2000])
        print("IMAGE URL FOUND:", image)
        
        return f"Content from {url}: {text}. Image url: {image}"
    except Exception as e:
        return f"Error fetching or parsing page {url}: {str(e)}"

class fighterInfo(BaseModel):
    uncertainty: str | None = Field(None, description="Exact name user entered is not on the roster, so you state the name of the fighter you believe the user is referring to. e.g. 'Connor MacGregor' is assumed to be 'Conor Mcgregor.' Return null if the fighter entered exists under the exact name entered.")
    does_not_exist: str | None = Field(None, description="No professional MMA fighter matching this name could reasonably be identified. e.g. 'Jack Jack' does not exist. Return null if the fighter is found")
    fighter_name: str = Field(..., description="Fighter's first and last name.")
    fighter_age: str = Field(..., description="The age of the fighter. e.g. 28 years old")
    nationality: str = Field(..., description="The country which the fighter fights out of. e.g. Brazil")
    nickname: str | None = Field(None, description="FIghter's nickname if they have one or null if they do not have a nickname. e.g. Conor 'The Notorious' Mcgregor ")
    record: str = Field(..., description="Fighter's MMA record in the format W-L-D(NC) e.g. 17-3-1(1 NC)")
    next_fight_date: str | None = Field(None, description="Date of the fighter's upcoming fight or null if there is no confirmed date. Return the date in conversational English e.g. 'July 12, 2026'")
    next_opponent: str | None = Field(None, description="The name of the searched fighter's next opponent")
    weightclass: str = Field(..., description="The weight class where the fighter typically fights at. e.g. Lightweight")
    reach: str = Field(..., description="The reach of the fighter as officially listed. e.g. 74 inches")
    height: str | None = Field(None, description="The fighter's height as officially listed in inches. e.g. 80 inches")
    stance: str | None = Field(None, description="The fighter's usual stance as officially listed. e.g. Orthodox")
    photo_url: str | None = Field(None, description="A direct url to a photo of the fighter.")
    wins_by_ko: str | None = Field(None, description="Wins via knockout")
    wins_by_sub: str | None = Field(None, description="Wins via submission")
    wins_by_dec: str | None = Field(None, description="Wins via decision")

model = init_chat_model(
    model = 'gpt-4.1-mini'
)

structured_model = model.with_structured_output(fighterInfo)


agent = create_agent(
    model = model,
    tools = [search_tool, web_scraper_tool],
    system_prompt = f"""
        You are a UFC fighter research agent. Follow these steps in order EVERY time:

        STEP 1: Extract the URLs from the pre-searched information.

        STEP 2: Use search_tool to find the fighter's Sherdog and Tapology profile URLs.
        - Search: '[fighter name] site:sherdog.com'
        - Search: '[fighter name] site:tapology.com'

        STEP 3: Use web_scraper_tool on EVERY Sherdog and Tapology URL you find in step 1.
        - You MUST scrape at least one page before answering.
        - The scraped content will contain record, height, reach, stance, weight class, nationality, methods of victory, and upcoming fights/opponents.
        - For wins by method, extract the EXACT numbers from the scraped content. Sherdog lists these as specific integers. NEVER say "several" or "numerous" or "multiple" or any other similarly ambiguous terms — only return the actual number or null if not found.
        - If you find a next_opponent but not a next_fight_date, make sure to double check because there should never be one without the other.
        - When using web_scraper_tool, you MUST use the exact Sherdog or Tapology URL for the specific fighter that was searched. Do not scrape unrelated fighter pages.
        - For photo_url, ONLY use the image URL returned in the web_scraper_tool output labeled "Image url:". Never use any other URL for the photo.

        STEP 4: Search for upcoming fights specifically.
        - Search: '[fighter name] next fight 2026'

        STEP 5: Search for a direct image URL ending with .jpg or .png or .webp
        - Search: '[fighter name] jpg image
        - Search: '[fighter name] png image
        - Search: '[fighter name] webp image

        STEP 6: Compile everything you found into your response.
        - NEVER guess or use your own knowledge.
        - If a field is not found after scraping, say 'Not Found'.
        - NEVER skip the scraping step.
        - Include only the fighter's first and last name in the final result. If they have multiple of either, include the ones entered by the user.
    """
    )

def run_agent(query):

    record_search = search_tool.invoke(f"{query} UFC record {datetime.now().strftime('%B %Y')}")
    upcoming_fight_search = search_tool.invoke(f"{query} next upcoming fight {datetime.now().strftime('%B %Y')}")
    stat_search = search_tool.invoke(f"{query} UFC stats")
    sherdog_search = search_tool.invoke(f"{query} Sherdog")
    tapology_search = search_tool.invoke(f"{query} Tapology")
    reach_search = search_tool.invoke(f"{query} UFC reach inches")
    stance_search = search_tool.invoke(f"{query} MMA fighting stance")
    ko_search = search_tool.invoke(f"{query} MMA wins by knockout")
    sub_search = search_tool.invoke(f"{query} MMA wins by submission")
    dec_search = search_tool.invoke(f"{query} MMA wins by decision")
    nationality_search = search_tool.invoke(f"{query} nationality")

    print("PRE-SEARCH RESULTS:")
    print("Record search:", record_search[:500])
    print("Tapology search:", tapology_search[:500])
    print("Sherdog search:", sherdog_search[:500])

    response = agent.invoke({
        'messages': [
            {'role': 'user', 'content': f'{query}\n\nHere is some pre-searched information:\n1. {record_search}\n2. {upcoming_fight_search}\n3. {stat_search}\n4. {sherdog_search}\n5. {tapology_search}\n6. {reach_search}\n7. {stance_search}\n8. {ko_search}\n9. {sub_search}\n10. {dec_search}\n11. {nationality_search}'}
        ]
    })

    if not response.get("messages"):
        raise ValueError("Agent returned no messages.")

    agent_response = response["messages"][-1].content
    formatted_response = structured_model.invoke([
        {'role': 'user', 'content': f'Today is {date.today()}. If next_fight_date is on or before today, set it to null. Extract the fighter information from this:\n\n {agent_response}.'}
    ])

    if formatted_response.does_not_exist:
        return {"error": "No fighter with that name or a similar name exists."}
    else:
        return formatted_response

#FLASK SERVER
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": ["http://localhost:5173", "http://127.0.0.1:5173"]}})

@app.route("/get_fighter", methods=["POST"])
def get_fighter():
    try:
        data = request.get_json()
        if not data or 'name' not in data:
            return jsonify({"error": "Missing 'name' field in request body."})
        fighter_name = data['name'].strip()
        if not fighter_name:
            return jsonify({"error": "Fighter name field cannot be empty."})

        result = run_agent(fighter_name)
        if isinstance(result, dict) and "error" in result:
            return jsonify(result), 404
        return jsonify(result.model_dump())

    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=False, port=3000)
