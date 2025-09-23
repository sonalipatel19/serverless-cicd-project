from urllib.request import HTTPBasicAuthHandler
import requests
import azure.functions as func
import logging
import os
from dotenv import load_dotenv

load_dotenv()

app = func.FunctionApp()

@app.route(route="welcome", auth_level=func.AuthLevel.ANONYMOUS)
def welcome(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Serving index.html page')

    # Path to index.html (same directory as this file)
    html_path = os.path.join(os.path.dirname(__file__), "index.html")

    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return func.HttpResponse(
            html_content,
            mimetype="text/html",
            status_code=200
        )

# ----------------------------
# Trigger DevOps pipeline
# ----------------------------
@app.route(route="trigger-pipeline", auth_level=func.AuthLevel.FUNCTION)
def trigger_pipeline(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Trigger pipeline function called.")

    azure_devops_pat = os.environ.get("AZURE_DEVOPS_PAT")
    organization = os.environ.get("AZURE_DEVOPS_ORG")
    project = os.environ.get("AZURE_DEVOPS_PROJECT")
    pipeline_id = os.environ.get("AZURE_DEVOPS_PIPELINE_ID")

    if not all([azure_devops_pat, organization, project, pipeline_id]):
        return func.HttpResponse(
            "Missing one of required environment variables.",
            status_code=500
        )

    url = f"https://dev.azure.com/{organization}/{project}/_apis/pipelines/{pipeline_id}/runs?api-version=7.1-preview.1"
    payload = { "resources": { "repositories": { "self": { "refName": "refs/heads/master" } } } }

    try:
        response = requests.post(url, json=payload, auth=("", azure_devops_pat))
        if response.status_code in [200, 201]:
            return func.HttpResponse(f"Pipeline triggered successfully: {response.json()}")
        else:
            return func.HttpResponse(f"Failed to trigger pipeline: {response.status_code} - {response.text}", status_code=500)
    except Exception as e:
        logging.error(str(e))
        return func.HttpResponse(f"Error: {str(e)}", status_code=500)