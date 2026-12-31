# Put this project on GitHub and share it

## A. Website only (easiest)
1. Sign up or sign in at https://github.com
2. Click **+** (top right) > **New repository**.
3. Name it `Retail-Company-Data-Science-project`, choose **Public** or **Private**, click **Create repository**.
4. Click the **uploading an existing file** link.
5. Unzip the project, open the folder, select everything **inside** it and drag it onto the page.
6. Type a message such as `Add retail project` and click **Commit changes**.

`.gitignore` is a hidden file and may be skipped; that is fine.

## B. Command line
Create an empty repository first (steps 1 to 3), then inside the project folder:

    git init
    git add .
    git commit -m "Add retail data science project"
    git branch -M main
    git remote add origin https://github.com/YOUR-USERNAME/Retail-Company-Data-Science-project.git
    git push -u origin main

## Send it to others
- **Public:** copy the address `https://github.com/YOUR-USERNAME/Retail-Company-Data-Science-project` and send it by email or WhatsApp.
- **Private:** repository **Settings > Collaborators > Add people**, enter their username or email. They must accept the invite.
- Do not make real company or customer data public. Use a private repository for it.
