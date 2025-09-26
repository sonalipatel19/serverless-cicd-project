import os
import logging
import requests
import azure.functions as func
from azure.identity import ClientSecretCredential, AzureCliCredential
from azure.keyvault.secrets import SecretClient

if os.getenv("DEVOPS_PIPELINE"):  # environment variable set in pipeline
    credential = ClientSecretCredential(
        tenant_id=os.environ["AZURE_TENANT_ID"],
        client_id=os.environ["AZURE_CLIENT_ID"],
        client_secret=os.environ["AZURE_CLIENT_SECRET"]
    )
else:
    # Local dev uses Azure CLI login
    credential = AzureCliCredential()

# Key Vault config
KEY_VAULT_NAME = os.environ.get("KEY_VAULT_NAME")
KV_URL = f"https://{KEY_VAULT_NAME}.vault.azure.net/"
client = SecretClient(vault_url=KV_URL, credential=credential)

# Azure DevOps config
ORG = "pasonali1995"                 # e.g., myorg
PROJECT = "serverless-cicd-project"  # e.g., serverless-cicd-demo
PIPELINE_ID = "21"                   # numeric pipeline ID

app = func.FunctionApp()

def get_pat_from_keyvault():
    """Retrieve Azure DevOps PAT from Key Vault"""
    secret = client.get_secret("DEVOPS-PAT")
    return secret.value

def trigger_pipeline(pat):
    """Trigger Azure DevOps pipeline via REST API"""
    url = f"https://dev.azure.com/{ORG}/{PROJECT}/_apis/pipelines/{PIPELINE_ID}/runs?api-version=7.1-preview.1"
    headers = {"Content-Type": "application/json"}
    body = {
        "resources": {
            "repositories": {
                "self": {
                    "refName": "refs/heads/master"  # adjust branch if needed
                }
            }
        }
    }
    response = requests.post(url, headers=headers, auth=("", pat), json=body)
    return response.status_code, response.text

# HTTP-triggered Azure Function
@app.function_name(name="TriggerDevOpsPipeline")
@app.route(route="triggerpipeline", methods=["GET", "POST"])
def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Azure Function received a request.")

    try:
        pat = get_pat_from_keyvault()
        status_code, text = trigger_pipeline(pat)

        if status_code in [200, 201]:
            return func.HttpResponse(f"Pipeline triggered successfully! {text}", status_code=200)
        else:
            return func.HttpResponse(f"Failed to trigger pipeline: {text}", status_code=500)

    except Exception as e:
        logging.error(f"Error triggering pipeline: {e}")
        return func.HttpResponse(f"Error: {e}", status_code=500)
