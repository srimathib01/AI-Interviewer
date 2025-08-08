import os
import json
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from interviewer import get_job_details
from parser import extract_text_from_pdf
from evaluator import evaluate_resume

app = FastAPI()

RESUME_FOLDER = "resumes"
EXCEL_OUTPUT = "results.xlsx"

@app.get("/evaluate")
#async def evaluate_resumes(files: list[UploadFile] = File(...)):

async def evaluate_all_resumes():    
    if not os.path.exists(RESUME_FOLDER):
        return JSONResponse(status_code=404, content={"error": "Resumes folder not found."})

    job_data = get_job_details()
    resume_files = [f for f in os.listdir(RESUME_FOLDER) if f.lower().endswith(".pdf")]
    if not resume_files:
        return JSONResponse(status_code=404, content={"error": "No PDF resumes found in the folder."})

    all_results = []

    for filename in resume_files:
        file_path = os.path.join(RESUME_FOLDER, filename)
        print(f"Processing: {file_path}")

        resume_text = extract_text_from_pdf(file_path)
        raw_scores = evaluate_resume(resume_text, job_data)
        candidate_name = raw_scores.pop("Candidate Name", filename.replace(".pdf", ""))

        evaluation_json = {}
        total = 0
        for criterion, val in raw_scores.items():
            num_str = val.split("/")[0].strip()
            score = int(num_str) if num_str.isdigit() else 0
            evaluation_json[criterion] = score
            total += score
        evaluation_json["Total Score"] = total

        resume_lower = resume_text.lower()
        satisfaction = {
            "Experience Match": "yes" if str(job_data["Years of Experience"]) in resume_lower else "no",
            "Employment Type Match": "yes" if job_data["Employment Type"].lower() in resume_lower else "no",
            "Role Category Match": "yes" if job_data["Role Category"].lower() in resume_lower else "no",
            "Industry Type Match": "yes" if job_data["Industry Type"].lower() in resume_lower else "no",
            "Education Match": "yes" if job_data["Education"].lower() in resume_lower else "no",
            "Skills Match": "yes" if any(skill.lower() in resume_lower for skill in job_data["Key Skills"]) else "no",
        }

        row = {"Name": candidate_name}
        row.update(evaluation_json)
        row.update(satisfaction)
        all_results.append(row)

   
    df = pd.DataFrame(all_results)
    if os.path.exists(EXCEL_OUTPUT):
        existing_df = pd.read_excel(EXCEL_OUTPUT)
        df = pd.concat([existing_df, df], ignore_index=True)

    df.to_excel(EXCEL_OUTPUT, index=False)

    return JSONResponse(content={"message": "Evaluation completed for all resumes", "results": all_results})
