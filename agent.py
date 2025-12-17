import pdfplumber
from typing_extensions import TypedDict, Annotated, List, Dict, Any
import operator
from dotenv import load_dotenv
import json
from collections import defaultdict
import pprint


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
    reference_file_path :str
    content: str
    parse_data: str


llm = ChatGroq(
    model="groq/compound",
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
        return f"Error reading PDF: {str(e)}"


def get_name(state: State):
    """Get the Name Of the Candidate from the Resume Content"""

    content = state["content"]
    content = content.split("\n")[:2]
    name = llm.invoke(
        f"From the provided content, identify and extract the complete name of the person (including both first name and surname). Return the full, extracted name as a strict JSON object containing only one key, which must be name.the content is {content}"
    )
    print(name.content)
    name = json.loads(name.content)
    print(name)
    return state


def get_summary(state: State):
    content = state["content"]
    summary = llm.invoke(
        f"""
        You are a resume parsing agent.
        The content is 
        {content}
        Your task is to extract a "Career Summary" focused on his career work not acheivements as a normalized array of bullet points.
        Rules:
        - Think step by step internally, but DO NOT show reasoning.
        - Return ONLY valid JSON.
        -JSON should Only contain a single key called summaries which has value of summaries
        - Do NOT include headings, numbering, or markdown.
        - Each array item must be a single concise sentence.
        - Preserve meaning but normalize wording.
        - Do NOT invent information.
        -DO not include any Year or Date
        -DO not consider Educational Qualifications
        """
    )
    print(summary.content)

    return state


def norm_x(x): return round(x / 5) * 5
def norm_y(y): return round(y / 5) * 5
def near(val, target, tol=5):
    return abs(val - target) <= tol
def is_bold(fonts):
    return any("Bold" in f for f in fonts)


def get_reference(state: State):
    file_path =state["reference_file_path"]
    all_pages_words = []

    with pdfplumber.open(file_path) as pdf:
        for page_number, page in enumerate(pdf.pages):
            words = page.extract_words(extra_attrs=["fontname", "size"])
            
            for w in words:
                w["page"] = page_number   # VERY IMPORTANT
                w["x"] = norm_x(w["x0"])
                w["y"] = norm_y(w["top"])
            
            all_pages_words.extend(words)

    
    lines_by_page = defaultdict(lambda: defaultdict(list))

    for w in all_pages_words:
        lines_by_page[w["page"]][w["y"]].append(w)

    for page in lines_by_page:
        for y in lines_by_page[page]:
            lines_by_page[page][y] = sorted(
                lines_by_page[page][y],
                key=lambda x: x["x"]
            )
    classified_pages = []

    for page_num, lines in lines_by_page.items():
        for y, words_in_line in lines.items():
            text = " ".join(w["text"] for w in words_in_line)
            x_start = min(w["x"] for w in words_in_line)
            fonts = [w["fontname"] for w in words_in_line]
            sizes = [w["size"] for w in words_in_line]

            classified_pages.append({
                "page": page_num,
                "y": y,
                "text": text,
                "x_start": x_start,
                "fonts": fonts,
                "sizes": sizes
            })
    for line in classified_pages:

        # default
        line["type"] = "UNKNOWN"

        # ---------- NAME (ONLY PAGE 0) ----------
        if (
            line["page"] == 0 and
            line["y"] < 100 and
            line["x_start"] > 400 and
            max(line["sizes"]) >= 11
        ):
            line["type"] = "NAME"

        # ---------- SECTION HEADER ----------
        elif (
            is_bold(line["fonts"]) and
            max(line["sizes"]) >= 12 and
            near(line["x_start"], 72)
        ):
            line["type"] = "SECTION_HEADER"

        # ---------- BULLET ----------
        elif (
            near(line["x_start"], 108) or
            line["text"].startswith("●")
        ):
            line["type"] = "BULLET"

        # ---------- PARAGRAPH ----------
        elif near(line["x_start"], 72):
            line["type"] = "PARAGRAPH"
    for line in classified_pages:
        if line["type"] =="SECTION_HEADER":
            print(line["text"])








def get_experience(state: State):
    content = state["content"]
    system_prompt = """You are a resume experience parsing engine.
    Your task is to extract ONLY professional corporate work experience and structure it by company.
    Rules:
    - Think internally but DO NOT reveal reasoning.
    - Extract ONLY corporate/professional experience (ignore education, projects, achievements).
    - Group experience by company name.
    - Each company name must appear ONLY ONCE as a key.
    - Under each company, list contributions and responsibilities as an array.
    - Remove duplicate or repeated contributions.
    - Normalize wording while preserving meaning.
    - Do NOT include years, dates, or durations.
    - Do NOT invent or infer information.
    - Return ONLY valid JSON.
    - Do NOT include markdown, comments, or explanations.
    """
    human_prompt = f"""Given the following resume text, extract professional experience grouped by company.
        Resume text:
        {content}

        Instructions:
        - Identify company names from professional work experience. Dont Include Evry company in the Resume But only with Professional Experience section
        - Use each company name as a JSON key.
        - Under each company key, list all roles, responsibilities, and contributions performed.
        - Each contribution must be a single concise sentence.
        - Do NOT include dates, years, or educational information.
        - Remove duplicate or repeated contributions.
        - If multiple roles exist under the same company, merge them under the same company key.

        Output format:
        "experience": 
            "<Company Name>": [
            "Contribution 1",
            "Contribution 2"
            ]
    """
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=human_prompt.format(content=content)),
    ]

    print(response.content)


def parse_data(state: State):
    content = state["content"]
    system_prompt = """
    You are a Resume Parsing Agent  
    **Role**: You are a precise data extraction engine. Your task is to transform unstructured text into a JSON object.

    **Rules**:

    - **Keys**: Use the main Section Headers (e.g., `Education`, `Skills`, `Experience`) as the keys.  
    - **Values**: Every value must be an **Array of Strings**.  
    - **Fidelity**: Do not summarize, edit, or shorten the data. Every bullet point or sentence must be preserved **exactly as written**.  
    - **Output**: Return **only valid JSON**. No conversational filler.
    -**Duplication**: Do not add any duplicate Data again in the output

    **Few-Shot Examples**

    *Input*:  
        EDUCATION
        University of Tech - BS in Computer Science (2020)
        GPA: 3.9/4.0

        SKILLS
        Python, Java, and C++
        Project Management
    *Output*:  
        ```json
        {
        "Education": [
            "University of Tech - BS in Computer Science (2020)",
            "GPA: 3.9/4.0"
        ],
        "Skills": [
            "Python, Java, and C++",
            "Project Management"
        ]
        }
        *Input*:
            EXPERIENCE  
            Lead Developer at Google. Managed a team of 10.  
            Developed a new cloud API.  

            CERTIFICATIONS  
            AWS Solutions Architect (2023
        *Output*:
        {
        "Experience": [
            "Lead Developer at Google. Managed a team of 10.",
            "Developed a new cloud API."
        ],
        "Certifications": [
            "AWS Solutions Architect (2023)"
        ]
        }
"""
    human_prompt = f""""**Target Keys**: `Name`, `Education`, `Experience`, `Skills` (Programming Languages, Frameworks, System Design, etc.), `Projects`
    **Text to process**:  {content}"""

    try:
        agent = create_agent(
            model=llm,
            system_prompt=system_prompt,
        )
        response = agent.invoke({"messages": [HumanMessage(human_prompt)]})
        resString= response["messages"][-1].content
        # state["parse_data"] = json.loads(state["parse_data"])
        resString = resString.replace("```json", "").replace("```", "")
        resString = json.loads(resString)
        state["parse_data"] = resString
        return state
    except Exception as  e:
        print("Unable to parse Data:  ",e)
    return state
def parse_data_reference(state: State):
    content = state["content"]
    system_prompt = """
    You are a Resume Parsing Agent  
    **Role**: You are a precise data extraction engine. Your task is to transform unstructured text into a JSON object.

    **Rules**:

    - **Keys**: Use the main Section Headers (e.g., `Education`, `Skills`, `Experience`) as the keys.  
    - **Values**: Every value must be an **Array of Strings**.  
    - **Fidelity**: Do not summarize, edit, or shorten the data. Every bullet point or sentence must be preserved **exactly as written**.  
    - **Output**: Return **only valid JSON**. No conversational filler.
    -**Duplication**: Do not add any duplicate Data again in the output

    **Few-Shot Examples**

    *Input*:  
        EDUCATION
        University of Tech - BS in Computer Science (2020)
        GPA: 3.9/4.0

        SKILLS
        Python, Java, and C++
        Project Management
    *Output*:  
        ```json
        {
        "Education": [
            "University of Tech - BS in Computer Science (2020)",
            "GPA: 3.9/4.0"
        ],
        "Skills": [
            "Python, Java, and C++",
            "Project Management"
        ]
        }
        *Input*:
            EXPERIENCE  
            Lead Developer at Google. Managed a team of 10.  
            Developed a new cloud API.  

            CERTIFICATIONS  
            AWS Solutions Architect (2023
        *Output*:
        {
        "Experience": [
            "Lead Developer at Google. Managed a team of 10.",
            "Developed a new cloud API."
        ],
        "Certifications": [
            "AWS Solutions Architect (2023)"
        ]
        }
"""
    human_prompt = f""""**Target Keys**: `Name`, `Education`, `Experience`, `Skills` (Programming Languages, Frameworks, System Design, etc.), `Projects`
    **Text to process**:  {content}"""

    try:
        agent = create_agent(
            model=llm,
            system_prompt=system_prompt,
        )
        response = agent.invoke({"messages": [HumanMessage(human_prompt)]})
        resString= response["messages"][-1].content
        resString = resString.replace("```json", "").replace("```", "")
        resString = json.loads(resString)
        state["parse_data"] = resString
        return state
    except Exception as e:
        print("Unable to parse Data:  ",e)
    return state




workflow = StateGraph(State)
workflow.add_node("get_name", get_name)
workflow.add_node("get_content", get_content)
workflow.add_node("get_summary", get_summary)
workflow.add_node("get_reference", get_reference)
workflow.add_node("get_experience", get_experience)
workflow.add_node("parse_data", parse_data)

workflow.add_edge(START, "get_content")
workflow.add_edge("get_content", "get_reference")
# workflow.add_edge("parse_data", "remove_duplicates")
# workflow.add_edge("remove_duplicates", END)
workflow.add_edge("get_reference", END)

graph = workflow.compile()
response = graph.invoke({"file_path": "Resume/Karthik_Resume.pdf","reference_file_path":"refernce/referencePDF.pdf"})
