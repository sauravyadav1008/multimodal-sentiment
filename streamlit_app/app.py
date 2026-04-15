import streamlit as st
import requests
import base64
from PIL import Image
import io

API_URL = "https://mdyutqtii5.execute-api.ap-southeast-2.amazonaws.com/default/multimodal-sentiment"

st.set_page_config(
    page_title="Multimodal Sentiment Analyzer",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ============================================================================
# CUSTOM CSS - PROFESSIONAL BLUE THEME (FORCED HIGH CONTRAST)
# ============================================================================
st.markdown("""
<style>
    /* Global Styles */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    html, body, [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%) !important;
        background-attachment: fixed !important;
        color: #0f172a !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    
    /* Main Container */
    [data-testid="stAppViewContainer"] {
        padding: 4rem 1rem !important;
    }
    
    /* Content Wrapper */
    [data-testid="stVerticalBlockBorderWrapper"] {
        max-width: 650px !important;
        width: 100% !important;
        margin: 0 auto !important;
    }
    
    /* Card Container */
    [data-testid="stVerticalBlock"] {
        background: rgba(255, 255, 255, 0.98) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.5) !important;
        border-radius: 24px !important;
        padding: 2.5rem !important;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05) !important;
        max-width: 650px !important;
        margin: 0 auto !important;
    }
    
    /* Ensure nested blocks stay clean */
    [data-testid="stVerticalBlock"] [data-testid="stVerticalBlock"] {
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
        box-shadow: none !important;
    }
    
    /* Header Styling - FORCE DARK COLOR */
    h1 {
        color: #0c4a6e !important;
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        text-align: center !important;
        letter-spacing: -1px !important;
        line-height: 1.2 !important;
        margin-bottom: 0.5rem !important;
    }
    
    .subtitle {
        text-align: center !important;
        color: #334155 !important;
        font-size: 1.1rem !important;
        margin-bottom: 2rem !important;
        font-weight: 500 !important;
    }
    
    /* Text Labels - FORCE DARK COLOR */
    label, [data-testid="stWidgetLabel"] p {
        color: #0c4a6e !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        margin-bottom: 0.5rem !important;
        display: block !important;
    }
    
    /* Textarea Styling - FORCE DARK TEXT */
    [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        border: 2px solid #cbd5e1 !important;
        border-radius: 12px !important;
        color: #0f172a !important;
        padding: 1rem !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
    }
    
    [data-testid="stTextArea"] textarea:focus {
        border-color: #0ea5e9 !important;
        box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.1) !important;
    }
    
    /* File Uploader - FORCE DARK TEXT */
    [data-testid="stFileUploader"] {
        background-color: #f8fafc !important;
        border: 2px dashed #94a3b8 !important;
        border-radius: 12px !important;
        padding: 1rem !important;
    }

    [data-testid="stFileUploader"] section {
        background-color: transparent !important;
    }

    /* Targeted fix for "Drag and drop file here" and "Limit..." text */
    [data-testid="stFileUploaderDropzoneInstructions"] div,
    [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stFileUploaderDropzoneInstructions"] p,
    [data-testid="stFileUploaderDropzoneInstructions"] small {
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stFileUploaderIcon"] {
        color: #0284c7 !important;
    }

    [data-testid="stFileUploader"] button {
        background-color: #ffffff !important;
        color: #0284c7 !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }
    
    /* File list after upload */
    [data-testid="stFileUploader"] [data-testid="uploadedFileName"] {
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    
    [data-testid="stFileUploader"] [data-testid="uploadedFileMetadata"] {
        color: #475569 !important;
    }

    /* Button Styling */
    div.stButton > button {
        background: linear-gradient(90deg, #0284c7 0%, #0369a1 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.8rem 2rem !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        width: 100% !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 6px -1px rgba(2, 132, 199, 0.2) !important;
        margin-top: 1rem !important;
        height: 3.5rem !important;
    }
    
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 10px 15px -3px rgba(2, 132, 199, 0.3) !important;
        background: linear-gradient(90deg, #0ea5e9 0%, #0284c7 100%) !important;
    }
    
    /* Metric Cards - FORCE DARK TEXT */
    [data-testid="stMetricContainer"] {
        background: white !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 16px !important;
        padding: 1.25rem !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05) !important;
    }

    [data-testid="stMetricLabel"] {
        color: #475569 !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
    }

    [data-testid="stMetricValue"] {
        color: #0f172a !important;
        font-weight: 800 !important;
        font-size: 1.8rem !important;
    }
    
    /* Status Messages - FORCE DARK TEXT */
    [data-testid="stSuccess"], [data-testid="stError"], [data-testid="stInfo"], [data-testid="stWarning"] {
        border-radius: 12px !important;
        border: none !important;
    }
    
    [data-testid="stSuccess"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stError"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stInfo"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stWarning"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSuccess"] h3, [data-testid="stError"] h3, [data-testid="stInfo"] h3, [data-testid="stWarning"] h3 {
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    
    /* Divider */
    hr {
        border: none !important;
        height: 2px !important;
        background: #e2e8f0 !important;
        margin: 2rem 0 !important;
    }
    
    /* Hide Streamlit Header/Footer */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}

</style>
""", unsafe_allow_html=True)

# ============================================================================
# MAIN UI LAYOUT
# ============================================================================

# Header Section
st.markdown("<h1>Multimodal Sentiment Analyzer</h1>", unsafe_allow_html=True)
st.markdown(
    "<p class='subtitle'>Harnessing AI to decode human emotions from text and facial expressions</p>",
    unsafe_allow_html=True
)

st.markdown("<hr>", unsafe_allow_html=True)

# Input Section
st.markdown("<label>Text Input</label>", unsafe_allow_html=True)
text = st.text_area(
    "Enter text",
    placeholder="Describe how you feel or share a message...",
    height=120,
    label_visibility="collapsed"
)

st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)

st.markdown("<label>Facial Expression Image</label>", unsafe_allow_html=True)
uploaded_file = st.file_uploader(
    "Upload a face image",
    type=["jpg", "jpeg", "png"],
    label_visibility="collapsed"
)

if uploaded_file:
    img = Image.open(uploaded_file)
    st.image(img, caption="Captured Visual Context", use_column_width=True)

# Analysis Button
analyze_btn = st.button("Analyze Sentiment", use_container_width=True)

# Results Section
if analyze_btn:
    if not text:
        st.warning("Please provide some text for analysis")
    elif not uploaded_file:
        st.warning("Please upload an image to complete the multimodal analysis")
    else:
        with st.spinner("Decoding emotional cues..."):
            # Convert image to base64
            img_bytes = uploaded_file.getvalue()
            img_b64 = base64.b64encode(img_bytes).decode("utf-8")
            
            try:
                # Call Lambda API
                response = requests.post(
                    API_URL,
                    json={"text": text, "image": img_b64},
                    timeout=30
                )
                
                result = response.json()
                
                if response.status_code == 200:
                    sentiment = result["sentiment"]
                    confidence = result["confidence"]
                    nlp_score = result["nlp_score"]
                    cv_score = result["cv_score"]
                    emotion = result["detected_emotion"]
                    
                    st.markdown("<hr>", unsafe_allow_html=True)
                    
                    # Sentiment Display with Icon
                    icon = "😊" if "Positive" in sentiment else "😔" if "Negative" in sentiment else "😐"
                    
                    if "Positive" in sentiment:
                        st.success(f"### {icon} {sentiment}\nOverall positive sentiment detected with high confidence.")
                    elif "Negative" in sentiment:
                        st.error(f"### {icon} {sentiment}\nOverall negative sentiment detected from the provided inputs.")
                    else:
                        st.info(f"### {icon} {sentiment}\nBalanced or neutral emotional indicators detected.")
                    
                    # Metrics Grid
                    st.markdown("<div style='margin-top: 1.5rem;'></div>", unsafe_allow_html=True)
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Total Confidence", f"{confidence}%")
                    with col2:
                        st.metric("Text Sentiment", f"{nlp_score}%")
                    with col3:
                        st.metric("Visual Emotion", f"{cv_score}%")
                    
                    # Detailed Insight
                    st.markdown(f"""
                    <div style='background: #f1f5f9; padding: 1.25rem; border-radius: 12px; border: 1px solid #cbd5e1; margin-top: 1rem;'>
                        <p style='margin: 0; color: #1e293b; font-size: 0.95rem; font-weight: 500;'>
                            <strong style='color: #0c4a6e;'>Primary Emotion:</strong> {emotion} <br>
                            <strong style='color: #0c4a6e;'>Insight:</strong> The combination of textual cues and facial geometry suggests a {sentiment.lower()} state.
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                else:
                    st.error(f"Analysis failed: {result.get('error', 'Unknown error occurred')}")
            except requests.exceptions.Timeout:
                st.error("The analysis is taking longer than expected. Please try again.")
            except Exception as e:
                st.error(f"A system error occurred: {str(e)}")

st.markdown("<hr>", unsafe_allow_html=True)

# Footer
st.markdown(
    "<p style='text-align: center; color: #475569; font-size: 0.85rem; font-weight: 600;'>Multi-Engine Emotion Intelligence System • v1.0</p>",
    unsafe_allow_html=True
)
