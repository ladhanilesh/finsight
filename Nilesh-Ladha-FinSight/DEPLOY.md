# Submit to ICAI and make FinSight live

You submit one folder to ICAI's GitHub repository `aiinicai/AICA-Level-2-Projects`, and Streamlit Cloud runs the app from that same folder. Allow about 30 minutes in total.

## Part 1: Put the folder in your fork (website method, no software needed)
1. Log in to GitHub, open https://github.com/aiinicai/AICA-Level-2-Projects and click **Fork → Create fork**.
2. In **your** fork (`github.com/<your-username>/AICA-Level-2-Projects`), click **Add file → Upload files**.
3. In Windows Explorer, open the `ICAI_Claude` folder. Drag the **whole folder `Nilesh-Ladha-FinSight`** (not the files inside it) onto the upload area. Chrome and Edge keep the folder structure.
   - If `.streamlit` or `.gitignore` aren't visible in Explorer, use **View → Show → Hidden items**. They are inside the folder and upload with it.
4. Commit message: `Add Nilesh Ladha - FinSight AI Close & Audit Assistant`. Then click **Commit changes**.

The submission folder already leaves out secrets and local files, so you can upload the whole folder.

## Part 2: Make it live on Streamlit Community Cloud
1. Go to https://share.streamlit.io and choose **Continue with GitHub**, then authorise it.
2. Click **Create app → Deploy a public app from GitHub** and fill in:
   - **Repository:** `<your-username>/AICA-Level-2-Projects`
   - **Branch:** `main`
   - **Main file path:** `Nilesh-Ladha-FinSight/app.py`
   - **App URL:** for example `finsight-nilesh`
3. Open **Advanced settings**:
   - **Python version:** 3.12
   - **Secrets:** `GEMINI_API_KEY = "your-key"`. To save work in Supabase, also add `SUPABASE_URL` and `SUPABASE_KEY` (see `SUPABASE_SETUP.md`).
4. Click **Deploy** and wait 3–5 minutes. Then open the link and check that the sidebar shows **🟢 Gemini connected**.
5. Copy the link into `README.md`: in your fork, open the file, click the ✏️ pencil icon, replace *add your Streamlit link here*, and commit.

## Part 3: Open the pull request to ICAI
1. On your fork's main page, click **Contribute → Open pull request**.
2. Check the direction: **base** = `aiinicai/AICA-Level-2-Projects` (main), **compare** = your fork (main).
3. Title: `Add AICA Level 2 Project - Nilesh Ladha - FinSight AI Close & Audit Assistant`
4. Description: two lines on what it does, plus the **live link**.
5. Click **Create pull request**.

## Keeping it working during evaluation
- The app sleeps after a few days without visitors. Opening the link wakes it in about 30 seconds, and anyone can click the wake-up button. Open it yourself every few days.
- Each visitor gets 40 AI calls per session. If your free Gemini quota runs out, the app automatically switches to offline text and keeps working.
- **To update:** upload the changed file into the same folder in your fork. Streamlit redeploys within a minute, and the open pull request updates automatically.
- **If the build fails:** in Streamlit, open **Manage app** (bottom right) and send the red error lines to Claude.
