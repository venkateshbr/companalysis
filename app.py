"""
Streamlit UI to wrap the Competitor Analysis Orchestrator.
"""
import streamlit as st
import subprocess
import os
import sys
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Competitor Analysis Agent", layout="wide")

st.title("Competitor Analysis Agent 🕵️‍♂️")
st.markdown("Enter a product or company URL. The agent will discover competitors, extract metrics, and generate an Excel sheet & Slide Deck.")

url_input = st.text_input("Target URL / Product Name", placeholder="e.g., https://stripe.com")

if st.button("Generate Analysis") and url_input:
    # We will invoke the orchestrator as a subprocess, streaming its output
    st.info("Agent is researching. This may take 1-3 minutes. Check the logs below...")
    
    with st.expander("Agent Thought Process", expanded=True):
        log_container = st.empty()
        
        # Run orchestrator
        # We need to make sure we use the venv python if running from global
        python_exec = sys.executable
        if os.path.exists("/tmp/.venv_comp2/bin/python"):
            python_exec = "/tmp/.venv_comp2/bin/python"
            
        process = subprocess.Popen(
            [python_exec, "orchestrator.py", url_input],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        output_log = ""
        for line in iter(process.stdout.readline, ""):
            if not line: break
            output_log += line
            log_container.text(output_log)
        
        process.stdout.close()
        process.wait()
        
    if process.returncode == 0:
        st.success("Analysis Complete!")
        
        col1, col2 = st.columns(2)
        
        if os.path.exists("competitor_analysis.xlsx"):
            with open("competitor_analysis.xlsx", "rb") as file:
                col1.download_button(
                    label="Download Excel Report 📊",
                    data=file,
                    file_name="competitor_analysis.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                
        if os.path.exists("competitor_analysis.pptx"):
            with open("competitor_analysis.pptx", "rb") as file:
                col2.download_button(
                    label="Download Slide Deck 🖼️",
                    data=file,
                    file_name="competitor_analysis.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )
    else:
        st.error(f"Agent failed with error code: {process.returncode}")
