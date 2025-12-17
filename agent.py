import pdfplumber
from typing_extensions import TypedDict, Annotated, List, Dict, Any
import operator
from dotenv import load_dotenv
import json
from collections import defaultdict
import pprint
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from main import render_resume_from_state
import os


from langchain.agents import create_agent
from langchain.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq

load_dotenv()


class State(TypedDict):
    name: str
    education: Annotated[List[str], operator.add]
    experience: str
    place: str
    skills: Dict[str, Any]
    file_path: str
    reference_file_path: str
    content: str
    parse_data: str
    classified_pages: str
    sections: Annotated[List[str], operator.add]


llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0,
    max_tokens=None,
    max_retries=2,
)


def get_content(state: State):
    text_content = []
    try:
        with pdfplumber.open(state["file_path"]) as pdf:
            for page in pdf.pages:
                # extract_text() handles layout and spacing automatically
                page_text = page.extract_text()
                if page_text:
                    text_content.append(page_text)

        state["content"] = "\n".join(text_content)
        return state
    except Exception as e:
        return {
            **state,
            "error": str(e),
            "status": "FAILED"
        }



def get_content_strutured(state: State):
    system_prompt = """You are a resume information extraction engine.

    Your job is to convert unstructured resume text into a STRICTLY STRUCTURED JSON object.

    You DO NOT:
    - invent information
    - infer years, dates, or metrics
    - add skills or projects not present
    - add explanations or commentary

    You ONLY extract and normalize information present in the input.

    You ALWAYS follow the output schema exactly.
    If a field is missing, return an empty array or empty object.

    You output VALID JSON ONLY.
    Do not add 
    **Final JSON Output**
    **json** or anything similar before or after the json object
    """
    human_prompt = """Extract resume information from the content below and return it in EXACTLY the following JSON format.

    STRICT OUTPUT FORMAT (do not change keys, do not add new keys):

    {{
    "resume": {{
        "name": "string",
        "summary": [
        "string"
        ],
        "sections": {{
        "Career Summary": [
            "string"
        ],
        "Skillset": {{
            "Programming Languages": ["string"],
            "Backend Frameworks/Libraries": ["string"],
            "Frontend Frameworks/Libraries": ["string"],
            "Databases": ["string"]
        }},
        "Project Showcase": [
            {{
            "title": "string",
            "technologies": ["string"],
            "points": [
                "string"
            ]
            }}
        ],
        "Education": [
            "string"
        ]
        }}
    }}
    }}

    EXTRACTION RULES (VERY IMPORTANT):

    NAME:
    - Extract the candidate's full name from the top of the resume.
    - If not found, return an empty string.

    SUMMARY:
    - Extract 2–4 concise sentences describing professional profile.
    - Do NOT include achievements, years, dates, or education.
    - Normalize wording, preserve meaning.

    CAREER SUMMARY:
    - Convert work experience descriptions into bullet points.
    - Each bullet must be a single concise sentence.
    - Do NOT include dates, company names, or education.

    SKILLSET:
    - Extract skills explicitly mentioned.
    - Categorize into:
    - Programming Languages
    - Backend Frameworks/Libraries
    - Frontend Frameworks/Libraries
    - Databases
    - If a category is missing, return an empty array.

    PROJECT SHOWCASE:
    - Each project must include:
    - title
    - technologies used
    - bullet points describing work
    - If no projects exist, return an empty array.

    EDUCATION:
    - Extract degree, institution, and location if present.
    - Do NOT include years.

    OUTPUT RULES (MANDATORY):
    - Output ONLY valid JSON
    - No markdown
    - No explanations
    - No trailing commas
    - No comments
    - Do not contain anything rather than the JSON object not even the json text

    RESUME CONTENT:
    <<<
    {RESUME_TEXT}
    >>>
    """.format(
        RESUME_TEXT=state["content"]
    )
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt),
        ]

        response = llm.invoke(messages)
        jsoncontent = response.content

        if "json" or "```" in jsoncontent.lower():
            jsoncontent = jsoncontent.strip("```json").strip("```")

        jsoncontent = jsoncontent.strip()
        print("=================== Raw Response from LLM =======================")
        print(response.content)
        print("Json content Conversion Start")
        jsonResponse = json.loads(jsoncontent)
        print("Json content Conversion End")
        state["parse_data"] = jsonResponse
        return state
    except Exception as e:
        return f"Error extracting content: {str(e)}"
    

def generate_PDF(state: State):

    print("Called ")
    result = render_resume_from_state(state["parse_data"])
    print(result)
    return state


workflow = StateGraph(State)

workflow.add_node("generate_pdf", generate_PDF)
workflow.add_node("get_content", get_content)
workflow.add_node("get_content_structured",get_content_strutured)
# workflow.add_node("get_experience", get_experience)
# workflow.add_node("get_sections", get_sections)

workflow.add_edge(START, "get_content")
workflow.add_edge("get_content", "get_content_structured")
workflow.add_edge("get_content_structured", "generate_pdf")
workflow.add_edge("generate_pdf", END)

# workflow.add_edge("get_content", "generate_pdf")
# workflow.add_edge("generate_pdf", END)


graph = workflow.compile()


# response = graph.invoke(
#     {
#         "file_path": "Resume/Karthik_Resume.pdf",
#     }
# )


INPUT_DIR = "ResumeFolder"

for filename in os.listdir(INPUT_DIR):
    try:
        if filename.endswith(".pdf"):
            file_path = os.path.join(INPUT_DIR, filename)
            response = graph.invoke(
                {
                    "file_path": file_path,
                }
            )
            print(response)
    except Exception as e:
        print(f"Error processing {filename}: {e}")
