import streamlit as st
import os
from groq import Groq
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄")

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and get AI-powered feedback.")

# Get API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.error("Groq API key not found. Check your .env file.")
    st.stop()

# Upload resume
resume = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

# Job description
job_description = st.text_area("Enter Job Description")

if st.button("Analyze Resume"):

    if resume is None:
        st.warning("Please upload a resume.")
        st.stop()

    if not job_description.strip():
        st.warning("Please enter a job description.")
        st.stop()

    try:
        # Extract PDF text
        reader = PdfReader(resume)
        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

        if not resume_text.strip():
            st.error("Could not extract text from PDF.")
            st.stop()

        # Groq API
        client = Groq(api_key=api_key)

        with st.spinner("Analyzing your resume..."):

            response = client.chat.completions.create(
                model=os.getenv(
                    "GROQ_MODEL",
                    "openai/gpt-oss-120b"
                ),
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume analyzer."
                    },
                    {
                        "role": "user",
                        "content": f"""
                        Analyze this resume based on the job description.

                        Resume:
                        {resume_text[:12000]}

                        Job Description:
                        {job_description}

                        Give:
                        1. Resume Summary
                        2. Matching Skills
                        3. Missing Skills
                        4. Strengths
                        5. Areas to Improve
                        6. Suggestions
                        """
                    }
                ],
                temperature=0.3
            )

        result = response.choices[0].message.content

        st.success("Analysis Completed!")
        st.subheader("Resume Analysis")
        st.markdown(result)

    except Exception as e:
        st.error(f"Analysis failed: {e}")
