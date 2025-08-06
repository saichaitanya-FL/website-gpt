import streamlit as st
import requests

st.title("WebsiteGPT - PDF File Uploader")

user_id = st.number_input("User ID", value=123, min_value=1)
api_url = st.text_input("API URL", value="http://localhost:8000")

uploaded_files = st.file_uploader(
    "Upload PDF files", 
    accept_multiple_files=True
)

if st.button("Upload and Index Files") and uploaded_files:
    with st.spinner("Processing files..."):
        files = [("files", (file.name, file.getvalue(), "application/pdf")) for file in uploaded_files]
        
        try:
            response = requests.post(
                f"{api_url}/api/file-index/{user_id}",
                files=files
            )
            
            if response.status_code == 200:
                result = response.json()
                st.success(f"✅ {result['message']}")
                st.json(result)
            else:
                st.error(f"❌ Error: {response.text}")
                
        except Exception as e:
            st.error(f"❌ Connection error: {str(e)}")
