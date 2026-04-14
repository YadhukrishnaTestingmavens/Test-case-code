from typing import override
import os
import base64
from dotenv import load_dotenv
from github_sync import authenticate_github_app, sync_test_cases

def get_private_key():
    """
    Retrieves the private key either from a direct base64 encoded string in the environment,
    or reads it from the specified file path.
    """
    b64_key = os.getenv("GITHUB_PRIVATE_KEY_B64")
    if b64_key:
        return base64.b64decode(b64_key).decode('utf-8')
    
    key_path = os.getenv("GITHUB_PRIVATE_KEY_PATH")
    if key_path and os.path.exists(key_path):
        with open(key_path, 'r') as f:
            return f.read()
            
    raise ValueError("Missing GitHub Private Key. Please set GITHUB_PRIVATE_KEY_PATH or GITHUB_PRIVATE_KEY_B64 in .env")

def main():
    print("Loading configuration...")
    load_dotenv(override=True)
    
    app_id = os.getenv("GITHUB_APP_ID")
    installation_id = os.getenv("GITHUB_INSTALLATION_ID")
    repo_name = os.getenv("GITHUB_REPO")
    branch_name = os.getenv("GITHUB_BRANCH", "main")
    local_test_dir = os.getenv("TEST_CASES_DIR", "./test_cases")
    
    # Where in the Github Repository should these files be placed?
    # Leave empty to sync into the root of the branch. 
    # E.g. 'tests/latest'
    target_dir_in_repo = "tests"
    
    if not all([app_id, installation_id, repo_name]):
        raise ValueError("Missing essential configuration attributes. Please check your .env file.")

    private_key = get_private_key()

    print("Authenticating with GitHub App...")
    github_client = authenticate_github_app(app_id, private_key, installation_id)

    print("Starting synchronization...")
    sync_test_cases(
        github_client=github_client,
        repo_name=repo_name,
        branch_name=branch_name,
        target_dir_in_repo=target_dir_in_repo,
        local_dir=local_test_dir
    )

if __name__ == "__main__":
    main()
