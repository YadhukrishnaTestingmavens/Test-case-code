import os
import base64
from github import Github, Auth, InputGitTreeElement
from utils import get_local_files, read_file_as_base64

def authenticate_github_app(app_id, private_key, installation_id):
    """
    Authenticates as a GitHub App and returns a Github client instance 
    using the Installation's access token.
    """
    app_auth = Auth.AppAuth(app_id, private_key)
    inst_auth = Auth.AppInstallationAuth(app_auth, int(installation_id))
    return Github(auth=inst_auth)


def sync_test_cases(github_client, repo_name, branch_name, target_dir_in_repo, local_dir):
    """
    Reads the local directory and uploads all files into the specified 
    target directory in the GitHub repository via Git Data APIs.
    """
    print(f"Connecting to repository: {repo_name}...")
    repo = github_client.get_repo(repo_name)
    
    try:
        branch = repo.get_branch(branch_name)
        ref = repo.get_git_ref(f"heads/{branch_name}")
    except Exception as e:
        print(f"Error accessing branch '{branch_name}': {e}")
        return

    # Get the latest commit and the base tree
    base_commit = repo.get_git_commit(branch.commit.sha)
    base_tree = repo.get_git_tree(base_commit.tree.sha)

    tree_elements = []

    print(f"Scanning local directory '{local_dir}'...")
    local_files = list(get_local_files(local_dir))
    
    if not local_files:
        print("No files found to sync.")
        return

    for rel_path, abs_path in local_files:
        # Full path inside the repository
        # For example, if target_dir_in_repo is 'tests' and rel_path is 'auth/login.py',
        # the final path is 'tests/auth/login.py'
        repo_path = f"{target_dir_in_repo}/{rel_path}" if target_dir_in_repo else rel_path
        
        print(f"  Uploading blob for: {repo_path}")
        
        # Read file as base64 string
        b64_content = read_file_as_base64(abs_path)
        
        # Create a git blob manually to handle both binary and text formats safely
        blob = repo.create_git_blob(b64_content, "base64")
        
        # Prepare the tree element
        element = InputGitTreeElement(
            path=repo_path,
            mode='100644',  # File (blob)
            type='blob',
            sha=blob.sha
        )
        tree_elements.append(element)
    
    print("Building new git tree...")
    # Create the new tree, based on the previous tree (to retain existing un-touched repo files)
    new_tree = repo.create_git_tree(tree_elements, base_tree)
    
    print("Creating new commit...")
    commit_message = f"Automated test case synchronization from Pipeline"
    new_commit = repo.create_git_commit(commit_message, new_tree, [base_commit])
    
    print(f"Updating branch '{branch_name}' reference to new commit '{new_commit.sha}'...")
    ref.edit(new_commit.sha)
    print("Sync completed successfully!")
