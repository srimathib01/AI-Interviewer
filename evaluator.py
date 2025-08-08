from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
import os

os.environ["GOOGLE_API_KEY"] = "AIzaSyBLf5u9w28mbfJm2xjzMbKrREPx27m99g8"

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
output_parser = StrOutputParser()


name_prompt = PromptTemplate.from_template("""
You are an AI assistant that extracts names from resumes.

From the resume text below, extract ONLY the full name of the candidate. 
The name is usually at the top and should NOT include any titles, roles, numbers, or contact info.

Resume Text:
{resume}

Rules:
- Return only the full name (no labels or extra text).
- Do NOT include email, phone number, or any roles like "Software Engineer".
- Example: "Rahul Sharma"

Output:
""")
name_chain = name_prompt | llm | output_parser


evaluation_prompt = PromptTemplate.from_template("""
You are an AI Resume Evaluator.

Evaluate the candidate's resume against the job details.

Job Description: {job_desc}
Years of Experience: {exp}
Employment Type: {emp_type}
Role Category: {role_cat}
Industry Type: {industry}
Education: {education}
Key Skills: {skills}

Resume:
{resume}

Give scores out of:
- Technical Fit: __/40
- Culture Fit: __/20
- Motivation & Communication: __/20
- Project/Portfolio Relevance: __/10
- Professionalism & Presentation: __/10



should not provide any further information.Return the score                                       
""")
evaluation_chain = evaluation_prompt | llm | output_parser

# ---------- Final Function ----------
def evaluate_resume(resume_text, job_data):
    # Step 1: Extract candidate name
    candidate_name = name_chain.invoke({"resume": resume_text}).strip()

    # Step 2: Evaluate resume
    result = evaluation_chain.invoke({
        "job_desc": job_data["Job Description"],
        "exp": job_data["Years of Experience"],
        "emp_type": job_data["Employment Type"],
        "role_cat": job_data["Role Category"],
        "industry": job_data["Industry Type"],
        "education": job_data["Education"],
        "skills": ", ".join(job_data["Key Skills"]),
        "resume": resume_text,
    })

    # Step 3: Parse scores from result
    scores = {"Candidate Name": candidate_name}
    lines = result.strip().split("\n")
    for line in lines:
        if ":" in line:
            key, val = line.split(":", 1)
            scores[key.strip()] = val.strip()

    return scores
