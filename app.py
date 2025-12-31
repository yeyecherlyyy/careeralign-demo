import streamlit as st
import google.generativeai as genai
import PyPDF2
import json
import os

# --- CONFIGURATION ---
# PLACEHOLDER: Replace this with your actual Google Gemini API Key
# In a real production app, store this in st.secrets or environment variables
GOOG_API_KEY ="AIzaSyCg0gK9-zHhjjQ-XNIomOP2kjlGSoFCpZw"

# Configure the Gemini API
genai.configure(api_key=GOOG_API_KEY)

# Set page configuration for a professional look
st.set_page_config(
    page_title="CareerAlign | Resume Matcher",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- HELPER FUNCTIONS ---

def extract_text_from_pdf(uploaded_file):
    """
    Extracts raw text from an uploaded PDF file using PyPDF2.
    """
    try:
        reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    except Exception as e:
        st.error(f"Error reading PDF: {e}")
        return None

def analyze_resume(resume_text, job_description):
    """
    Sends the resume and job description to Gemini 1.5 Flash for analysis.
    Returns a parsed JSON dictionary.
    """
    # Use Gemini 1.5 Flash for speed and efficiency
    model = genai.GenerativeModel('gemini-2.5-flash')
    # Structured prompt to ensure consistent JSON output
    prompt = f"""
    Act as a professional ATS (Applicant Tracking System) and Career Coach.
    Analyze the following Resume against the Job Description.

    RESUME TEXT:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}

    Provide the output STRICTLY in the following JSON format (no markdown code blocks, just raw JSON):
    {{
        "match_percentage": "Integer between 0 and 100",
        "missing_keywords": ["Keyword 1", "Keyword 2", "Keyword 3"],
        "improvement_tips": ["Specific Tip 1", "Specific Tip 2", "Specific Tip 3"]
    }}
    """

    try:
        response = model.generate_content(prompt)
        # Clean up potential markdown formatting from the response
        response_text = response.text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:-3]
        
        return json.loads(response_text)
    except Exception as e:
        st.error(f"Error analyzing with Gemini: {e}")
        return None

# --- MAIN UI LAYOUT ---

def main():
    # Sidebar for App Info
    with st.sidebar:
        st.title("🚀 CareerAlign")
        st.markdown("Optimize your resume for the job you want.")
        st.info("Upload your PDF resume and paste the job description to get an instant AI match analysis.")
        st.markdown("---")
        st.caption("Powered by Google Gemini 1.5 Flash")

    # Main Header
    st.title("Resume Fit Analysis")
    st.markdown("Check your alignment with your dream job in seconds.")

    # Input Section
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Upload Resume")
        uploaded_file = st.file_uploader("Upload your Resume (PDF only)", type=["pdf"])

    with col2:
        st.subheader("2. Job Description")
        job_description = st.text_area("Paste the Job Description here", height=200)

    # Analyze Button
    analyze_button = st.button("Analyze Match", type="primary", use_container_width=True)

    # --- LOGIC HANDLING ---
    
    if analyze_button:
        # 1. Validation
        if not uploaded_file:
            st.warning("Please upload a PDF resume first.")
            return
        if not job_description:
            st.warning("Please paste a Job Description.")
            return
        if GOOG_API_KEY == "YOUR_GOOGLE_API_KEY_HERE":
            st.error("Please configure your Google API Key in the code.")
            return

        # 2. Processing
        with st.spinner("Analyzing your resume against the job description..."):
            # Extract Text
            resume_text = extract_text_from_pdf(uploaded_file)
            
            if resume_text:
                # Call Gemini API
                result = analyze_resume(resume_text, job_description)

                # 3. Display Results
                if result:
                    st.divider()
                    
                    # Score Display
                    score = int(result.get("match_percentage", 0))
                    
                    # Dynamic color for score
                    score_color = "red"
                    if score >= 75: score_color = "green"
                    elif score >= 50: score_color = "orange"

                    st.markdown(f"<h3 style='text-align: center;'>Match Score</h3>", unsafe_allow_html=True)
                    st.markdown(f"<h1 style='text-align: center; color: {score_color}; font-size: 72px;'>{score}%</h1>", unsafe_allow_html=True)
                    
                    # Columns for details
                    res_col1, res_col2 = st.columns(2)

                    with res_col1:
                        st.error("⚠️ Missing Keywords")
                        for keyword in result.get("missing_keywords", []):
                            st.markdown(f"- **{keyword}**")

                    with res_col2:
                        st.success("💡 Improvement Tips")
                        for tip in result.get("improvement_tips", []):
                            st.markdown(f"- {tip}")

if __name__ == "__main__":
    main()