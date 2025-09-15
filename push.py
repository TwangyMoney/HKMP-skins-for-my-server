import os
import subprocess
import sys

def run_command(command, shell=True, ignore_error=False):
    """Run shell command and handle errors."""
    try:
        result = subprocess.run(command, shell=shell, check=not ignore_error, text=True, capture_output=True)
        print(result.stdout.strip())
        if result.stderr and "warning" in result.stderr.lower():
            print("⚠️  Warning:", result.stderr.strip())
        return result
    except subprocess.CalledProcessError as e:
        if not ignore_error:
            print(f"❌ Error running: {command}")
            print(e.stderr.strip())
            return None
        else:
            return e

def check_git_installed():
    try:
        run_command("git --version", shell=True)
    except:
        print("❌ Git is not installed. Install from https://git-scm.com/")
        sys.exit(1)

def check_git_lfs_installed():
    result = run_command("git lfs --version", shell=True, ignore_error=True)
    if isinstance(result, subprocess.CalledProcessError) or result is None:
        print("❌ Git LFS not found.")
        print("👉 Please install Git LFS: https://git-lfs.com/")
        print("   Then restart your terminal and run this script again.")
        sys.exit(1)

def ensure_git_config():
    # Check if user.name and user.email are set
    name_result = run_command("git config user.name", shell=True, ignore_error=True)
    email_result = run_command("git config user.email", shell=True, ignore_error=True)

    if not name_result or not name_result.stdout.strip():
        print("👤 Git doesn't know your name!")
        name = input("➡️  Enter your name (e.g., Twangy Money): ").strip()
        if not name:
            print("❌ Name is required to make commits.")
            sys.exit(1)
        run_command(f'git config user.name "{name}"', shell=True)

    if not email_result or not email_result.stdout.strip():
        print("📧 Git doesn't know your email!")
        email = input("➡️  Enter your email (e.g., twangy@example.com): ").strip()
        if not email:
            print("❌ Email is required to make commits.")
            sys.exit(1)
        run_command(f'git config user.email "{email}"', shell=True)

    print("✅ Git identity configured for this repo.")

def ensure_git_repo():
    result = run_command("git rev-parse --is-inside-work-tree", shell=True, ignore_error=True)
    if result is None or result.stdout.strip() != "true":
        print("📂 Not inside a Git repo. Initializing one...")
        run_command("git init", shell=True)
        remote_url = input("🔗 Enter your GitHub repo HTTPS URL (e.g., https://github.com/you/repo.git): ").strip()
        if not remote_url:
            print("❌ Remote URL required to push. Exiting.")
            sys.exit(1)
        run_command(f"git remote add origin {remote_url}", shell=True)
        run_command("git branch -M main", shell=True)
        print("✅ Git repo initialized and remote set.")

def init_git_lfs():
    print("🔁 Initializing Git LFS...")
    run_command("git lfs install", shell=True)

def track_large_file_types():
    extensions = [
        "*.png", "*.jpg", "*.jpeg", "*.tga", "*.bmp",
        "*.asset", "*.unity", "*.prefab",
        "*.fbx", "*.obj", "*.dae",
        "*.psd", "*.tif", "*.tiff",
        "*.zip", "*.rar", "*.7z"
    ]

    print("📌 Telling Git LFS to track large files...")
    for ext in extensions:
        result = run_command(f'git lfs track "{ext}"', shell=True, ignore_error=True)
        if result is None:
            print(f"❌ Failed to track {ext} — is this a valid Git repo?")
            sys.exit(1)

    if os.path.exists(".gitattributes"):
        print("📄 .gitattributes already exists.")
    else:
        print("📄 Creating .gitattributes...")

    run_command("git add .gitattributes", shell=True)

def add_commit_push():
    print("📥 Adding all files (LFS will handle big ones)...")
    run_command("git add .", shell=True)

    # Check if there are changes
    result = run_command("git status --porcelain", shell=True)
    if not result or not result.stdout.strip():
        print("✅ No changes to commit.")
        return

    print("📝 Committing...")
    commit_result = run_command('git commit -m "Add Hollow Knight skins and assets (via Git LFS)"', shell=True)
    if commit_result is None:
        print("❌ Commit failed. Check Git identity or file permissions.")
        sys.exit(1)

    print("🚀 Pushing (this may take time for large files)...")
    try:
        run_command("git push -u origin main", shell=True)
    except:
        print("🔁 Trying alternative push...")
        run_command("git push --set-upstream origin main", shell=True)

def main():
    print("=============================================")
    print("🎮 PUSH HOLLOW KNIGHT SKINS TO GITHUB (WITH LFS)")
    print("=============================================\n")

    check_git_installed()
    check_git_lfs_installed()
    ensure_git_repo()
    ensure_git_config()  # ← NEW: Sets your name/email if missing!
    init_git_lfs()
    track_large_file_types()
    add_commit_push()

    print("\n🎉 SUCCESS! Your skins/assets are uploaded via Git LFS.")
    print("🔗 Share repo URL with friends — they must install Git LFS to clone properly:")
    print("   https://git-lfs.com/")

if __name__ == "__main__":
    main()