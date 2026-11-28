import os
import base64
from playwright.sync_api import sync_playwright
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE_DIR = r"d:\DARSH\FaReFLIGHT"
LOGO_PATH = os.path.join(BASE_DIR, "gu_logo.png")
EDA_IMG = os.path.join(BASE_DIR, "eda.png")
COMP_IMG = os.path.join(BASE_DIR, "model_comparison.png")
FEAT_IMG = os.path.join(BASE_DIR, "feature_importance.png")
STATE_IMG = os.path.join(BASE_DIR, "error_by_state.png")
ACT_IMG = os.path.join(BASE_DIR, "outputs", "actual_vs_pred.png")

def get_base64_image(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return f"data:image/png;base64,{base64.b64encode(f.read()).decode('utf-8')}"
    return ""

def build_pdf_report(pdf_output):
    logo_b64 = get_base64_image(LOGO_PATH)
    eda_b64 = get_base64_image(EDA_IMG)
    comp_b64 = get_base64_image(COMP_IMG)
    feat_b64 = get_base64_image(FEAT_IMG)
    state_b64 = get_base64_image(STATE_IMG)
    act_b64 = get_base64_image(ACT_IMG)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FaReFLIGHT Project Report</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Merriweather:ital,wght@0,300;0,400;0,700;1,300&display=swap');
    
    @page {{
        size: A4;
        margin: 22mm 18mm 22mm 18mm;
    }}
    
    body {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 11pt;
        line-height: 1.65;
        color: #1e293b;
        background-color: #ffffff;
    }}
    
    .page-break {{
        page-break-before: always;
    }}
    
    /* Cover Page */
    .cover-page {{
        text-align: center;
        padding-top: 10px;
        min-height: 920px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }}
    
    .cover-title {{
        font-size: 24pt;
        font-weight: 800;
        color: #0f2043;
        letter-spacing: -0.5px;
        line-height: 1.25;
        margin-bottom: 8px;
        text-transform: uppercase;
    }}
    
    .cover-sub-title {{
        font-size: 13pt;
        font-weight: 600;
        color: #eb5e28;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 25px;
    }}
    
    .cover-report-on {{
        font-size: 14pt;
        font-weight: 700;
        color: #1e40af;
        border-top: 2px solid #e2e8f0;
        border-bottom: 2px solid #e2e8f0;
        padding: 10px 0;
        margin: 15px auto;
        width: 85%;
        letter-spacing: 1.5px;
    }}
    
    .cover-submitted-by {{
        margin-top: 20px;
        margin-bottom: 20px;
    }}
    
    .submitted-header {{
        font-size: 11pt;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        margin-bottom: 8px;
    }}
    
    .student-info {{
        font-size: 13pt;
        font-weight: 700;
        color: #0f172a;
    }}
    
    .student-enroll {{
        font-size: 11pt;
        color: #475569;
        font-weight: 500;
    }}
    
    .degree-info {{
        font-size: 10.5pt;
        color: #334155;
        margin-top: 20px;
        line-height: 1.5;
    }}
    
    .degree-title {{
        font-size: 13pt;
        font-weight: 700;
        color: #0f2043;
        margin: 4px 0;
    }}
    
    .univ-logo-wrap {{
        margin: 25px 0 10px 0;
    }}
    
    .univ-logo {{
        max-width: 480px;
        height: auto;
    }}
    
    .univ-name {{
        font-size: 14pt;
        font-weight: 800;
        color: #0f2043;
        margin-top: 5px;
    }}
    
    .univ-address {{
        font-size: 10.5pt;
        color: #475569;
    }}
    
    .univ-year {{
        font-size: 11pt;
        font-weight: 700;
        color: #0f2043;
        margin-top: 8px;
    }}
    
    /* General Typography */
    h1 {{
        font-size: 19pt;
        font-weight: 800;
        color: #0f2043;
        border-bottom: 2.5px solid #0f2043;
        padding-bottom: 6px;
        margin-top: 0;
        margin-bottom: 18px;
        text-transform: uppercase;
        letter-spacing: -0.3px;
    }}
    
    h2 {{
        font-size: 14pt;
        font-weight: 700;
        color: #1e40af;
        margin-top: 22px;
        margin-bottom: 10px;
    }}
    
    h3 {{
        font-size: 12pt;
        font-weight: 600;
        color: #0f172a;
        margin-top: 16px;
        margin-bottom: 8px;
    }}
    
    p {{
        margin-bottom: 12px;
        text-align: justify;
    }}
    
    ul, ol {{
        margin-top: 6px;
        margin-bottom: 14px;
        padding-left: 24px;
    }}
    
    li {{
        margin-bottom: 6px;
        text-align: justify;
    }}
    
    /* Tables */
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 18px 0;
        font-size: 10pt;
    }}
    
    th, td {{
        padding: 9px 12px;
        text-align: left;
        border: 1px solid #cbd5e1;
    }}
    
    th {{
        background-color: #0f2043;
        color: #ffffff;
        font-weight: 700;
        text-transform: uppercase;
        font-size: 9pt;
        letter-spacing: 0.5px;
    }}
    
    tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    
    /* TOC table */
    .toc-table td {{
        border: none;
        padding: 6px 4px;
        border-bottom: 1px dotted #cbd5e1;
    }}
    
    .toc-table tr:nth-child(even) {{
        background-color: transparent;
    }}
    
    .toc-chapter {{
        font-weight: 700;
        color: #0f2043;
    }}
    
    .toc-sub {{
        padding-left: 25px;
        color: #334155;
    }}
    
    .toc-page {{
        text-align: right;
        font-weight: 600;
        color: #0f2043;
    }}
    
    /* Callout & Highlights */
    .callout {{
        background-color: #f0fdf4;
        border-left: 4px solid #16a34a;
        padding: 12px 16px;
        margin: 16px 0;
        border-radius: 0 6px 6px 0;
        font-size: 10.5pt;
    }}
    
    .callout-blue {{
        background-color: #eff6ff;
        border-left: 4px solid #2563eb;
        padding: 12px 16px;
        margin: 16px 0;
        border-radius: 0 6px 6px 0;
        font-size: 10.5pt;
    }}
    
    .figure-container {{
        text-align: center;
        margin: 20px 0;
    }}
    
    .figure-img {{
        max-width: 92%;
        height: auto;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.06);
    }}
    
    .figure-caption {{
        font-size: 9.5pt;
        font-style: italic;
        color: #64748b;
        margin-top: 6px;
    }}
    
    .code-box {{
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 6px;
        padding: 12px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 9pt;
        color: #0f172a;
        overflow-x: auto;
        margin: 14px 0;
    }}
    
    .badge {{
        display: inline-block;
        background-color: #e0f2fe;
        color: #0369a1;
        font-size: 9pt;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 4px;
    }}
</style>
</head>
<body>

<!-- ========================================================================= -->
<!-- COVER PAGE                                                                -->
<!-- ========================================================================= -->
<div class="cover-page">
    <div>
        <div class="cover-title">FaReFLIGHT</div>
        <div class="cover-sub-title">AI-Powered Domestic Flight Fare Predictor & Live Deal Analyzer</div>
        
        <div class="cover-report-on">
            A PROJECT REPORT ON DIGITAL TRANSFORMATION
        </div>
        
        <div class="cover-submitted-by">
            <div class="submitted-header">Submitted by</div>
            <div class="student-info">SOLANKI DARSH BHARATKUMAR</div>
            <div class="student-enroll">Enrollment No: 240101005122</div>
        </div>
        
        <div class="degree-info">
            In partial fulfillment for the award of the degree of<br>
            <div class="degree-title">BACHELOR OF ENGINEERING</div>
            In<br>
            <strong>Department of Computer Engineering / Artificial Intelligence & Machine Learning</strong><br>
            Gandhinagar Institute of Technology
        </div>
    </div>
    
    <div>
        <div class="univ-logo-wrap">
            <img class="univ-logo" src="{logo_b64}" alt="Gandhinagar University Logo">
        </div>
        <div class="univ-address">
            (Established and Incorporated Under Gujarat Private Universities Act 2009, Amendment: Guj. Act No. 7 of 2022)<br>
            <strong>Gandhinagar University, Kalol, Gandhinagar</strong>
        </div>
        <div class="univ-year">[Academic Year: 2026-2027]</div>
    </div>
</div>

<!-- ========================================================================= -->
<!-- PRELIMINARY: ACKNOWLEDGEMENT                                             -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Acknowledgement</h1>

<p>
I would like to express my deepest gratitude to <strong>Gandhinagar University</strong> and the <strong>Department of Computer Engineering / Artificial Intelligence & Machine Learning</strong> for providing the state-of-the-art computational infrastructure, academic resources, and supportive ecosystem that made the successful execution of this project possible.
</p>

<p>
I extend my sincere appreciation to our respected <strong>Head of Department</strong> and our esteemed <strong>Faculty Mentors</strong> whose constructive guidance, technical insights, and continuous encouragement steered the development of this project through its architectural design, algorithmic benchmarking, and cloud deployment phases.
</p>

<p>
I am equally indebted to my family and peers for their constant motivation, patience, and valuable feedback during the development, testing, and documentation of the <strong>FaReFLIGHT</strong> platform.
</p>

<br><br>
<div style="float: right; text-align: right;">
    <strong>SOLANKI DARSH BHARATKUMAR</strong><br>
    Enrollment No: 240101005122<br>
    Gandhinagar University
</div>
<div style="clear: both;"></div>

<!-- ========================================================================= -->
<!-- PRELIMINARY: ABSTRACT                                                    -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Abstract</h1>

<p>
The aviation and travel industry has undergone massive structural evolution under the umbrella of <strong>Digital Transformation</strong>. However, modern airline yield management has created an opaque marketplace where consumers suffer from severe information asymmetry due to non-linear dynamic surge pricing, variable convenience fees, and artificial ticket scarcity across Online Travel Agencies (OTAs).
</p>

<p>
This project introduces <strong>FaReFLIGHT</strong>, an end-to-end Machine Learning regression platform and interactive cloud web application calibrated to predict the fair, lowest entry ticket price for domestic flights across <strong>30 major Indian cities</strong> spanning <strong>24 States and Union Territories</strong>. 
</p>

<p>
FaReFLIGHT digitizes real-world airline revenue dynamics by engineering key domain features:
spherical great-circle route distance computed using the <strong>Haversine formula</strong>, non-linear booking window urgency curves ($<7$ day exponential price hardening), nationwide Indian holiday/festival calendars, Day/Night departure slots, and airline carrier tiers. 
</p>

<p>
Six regression algorithms were evaluated under standardized 5-fold cross-validation: Linear Regression, Ridge, Random Forest, LightGBM, XGBoost, and <strong>HistGradientBoostingRegressor</strong>. The selected HistGradientBoosting model achieved an outstanding coefficient of determination ($R^2 = 0.985$), a Root Mean Squared Error (RMSE) of ₹267.26, and a Mean Absolute Error (MAE) of **₹193.60** (MAPE: 3.48%). 
</p>

<p>
The model is served through a lightweight, reactive <strong>Streamlit</strong> application deployed publicly in production at <a href="https://fareflight.streamlit.app" target="_blank"><strong>fareflight.streamlit.app</strong></a>, featuring a 60-day interactive fare trajectory curve and direct one-click verification links with MakeMyTrip, Ixigo, EaseMyTrip, and Google Flights. This work demonstrates how applied AI and digital transformation empower consumers with unprecedented price transparency and decision intelligence.
</p>

<div class="callout-blue">
    <strong>Keywords:</strong> Digital Transformation, Supervised Regression, HistGradientBoosting, Flight Fare Prediction, Airline Revenue Management, Haversine Geospatial Modeling, Streamlit Cloud.
</div>

<!-- ========================================================================= -->
<!-- PRELIMINARY: TABLE OF CONTENTS                                           -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Table of Contents</h1>

<table class="toc-table">
    <thead>
        <tr>
            <th style="background-color: transparent; color: #0f2043; border-bottom: 2px solid #0f2043;">Title / Section</th>
            <th style="background-color: transparent; color: #0f2043; text-align: right; border-bottom: 2px solid #0f2043;">Page No.</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td class="toc-chapter">Acknowledgement</td>
            <td class="toc-page">i</td>
        </tr>
        <tr>
            <td class="toc-chapter">Abstract</td>
            <td class="toc-page">ii</td>
        </tr>
        <tr>
            <td class="toc-chapter">Table of Contents</td>
            <td class="toc-page">iii</td>
        </tr>
        <tr>
            <td class="toc-chapter">Chapter 1: Introduction</td>
            <td class="toc-page">1</td>
        </tr>
        <tr>
            <td class="toc-sub">1.1 What is Digital Transformation</td>
            <td class="toc-page">1</td>
        </tr>
        <tr>
            <td class="toc-sub">1.2 Role of Digital Transformation in Industries</td>
            <td class="toc-page">2</td>
        </tr>
        <tr>
            <td class="toc-sub">1.3 Purpose of the Project (FaReFLIGHT)</td>
            <td class="toc-page">3</td>
        </tr>
        <tr>
            <td class="toc-chapter">Chapter 2: Objectives</td>
            <td class="toc-page">4</td>
        </tr>
        <tr>
            <td class="toc-sub">2.1 To Understand Digital Transformation Concepts</td>
            <td class="toc-page">4</td>
        </tr>
        <tr>
            <td class="toc-sub">2.2 To Implement a Digital Solution</td>
            <td class="toc-page">5</td>
        </tr>
        <tr>
            <td class="toc-sub">2.3 To Improve Efficiency Using Technology</td>
            <td class="toc-page">5</td>
        </tr>
        <tr>
            <td class="toc-chapter">Chapter 3: Technologies Used</td>
            <td class="toc-page">6</td>
        </tr>
        <tr>
            <td class="toc-sub">3.1 Programming Language (Python 3.12 Stack)</td>
            <td class="toc-page">6</td>
        </tr>
        <tr>
            <td class="toc-sub">3.2 Development & Deployment Tools</td>
            <td class="toc-page">7</td>
        </tr>
        <tr>
            <td class="toc-sub">3.3 Technologies (Machine Learning, Cloud & Web)</td>
            <td class="toc-page">8</td>
        </tr>
        <tr>
            <td class="toc-chapter">Chapter 4: Methodology</td>
            <td class="toc-page">9</td>
        </tr>
        <tr>
            <td class="toc-sub">4.1 Data Collection & Geospatial Synthesis</td>
            <td class="toc-page">9</td>
        </tr>
        <tr>
            <td class="toc-sub">4.2 Tools & Technologies Used in Pipeline</td>
            <td class="toc-page">10</td>
        </tr>
        <tr>
            <td class="toc-sub">4.3 Problem Identification & System Architecture</td>
            <td class="toc-page">11</td>
        </tr>
        <tr>
            <td class="toc-sub">4.4 System Design & Feature Engineering</td>
            <td class="toc-page">12</td>
        </tr>
        <tr>
            <td class="toc-sub">4.5 Implementation & Experimental Results</td>
            <td class="toc-page">14</td>
        </tr>
        <tr>
            <td class="toc-chapter">Chapter 5: Conclusion</td>
            <td class="toc-page">17</td>
        </tr>
        <tr>
            <td class="toc-chapter">References</td>
            <td class="toc-page">18</td>
        </tr>
    </tbody>
</table>

<!-- ========================================================================= -->
<!-- CHAPTER 1: INTRODUCTION                                                  -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Chapter 1: Introduction</h1>

<h2>1.1 What is Digital Transformation?</h2>
<p>
<strong>Digital Transformation (DX)</strong> represents the profound integration of modern digital technologies—such as Artificial Intelligence (AI), Machine Learning (ML), Cloud Computing, and Big Data Analytics—into all areas of business, commerce, and societal operations. Rather than simply digitizing existing manual paper-based processes, digital transformation fundamentally restructures operational workflows, value proposition mechanisms, and end-user engagement models.
</p>
<p>
At its foundation, Digital Transformation is driven by data. As physical systems and enterprise workflows become digitized, they generate immense volumes of transactional and behavioral data. Modern organizations leverage predictive modeling, automated decision engines, and distributed cloud computing to transform raw historical logs into actionable intelligence in real time.
</p>

<h2>1.2 Role of Digital Transformation in Industries</h2>
<p>
Across global commerce, digital transformation has reshaped industry dynamics:
</p>
<ul>
    <li><strong>Financial Services (FinTech):</strong> Algorithmic risk underwriting, automated fraud detection, and instant Unified Payments Interface (UPI) systems replaced physical cash and manual ledgers.</li>
    <li><strong>Retail & E-Commerce:</strong> Dynamic customer demand forecasting, automated warehouse supply chains, and hyper-personalized recommendation algorithms have replaced brick-and-mortar storefronts.</li>
    <li><strong>Aviation, Travel & Hospitality:</strong> Historically, flight ticket purchasing required physical travel agent visits or landline bookings through centralized airline desks. Over the past three decades, the industry underwent multiple waves of transformation:
        <ol>
            <li><strong>First Wave (Centralized CRS & GDS):</strong> Computer Reservation Systems (Amadeus, Sabre) interconnected global airline schedules electronically.</li>
            <li><strong>Second Wave (Online Travel Portals - OTAs):</strong> Platforms like MakeMyTrip, Ixigo, EaseMyTrip, and Expedia empowered consumers to browse schedules over web interfaces.</li>
            <li><strong>Third Wave (Algorithmic Yield Management):</strong> Airlines implemented sophisticated real-time dynamic pricing engines. These engines continuously alter ticket prices based on booking window countdowns, seat capacity buckets, consumer clickstream tracking, and competitive market elasticity.</li>
        </ol>
    </li>
</ul>

<h2>1.3 Purpose of the Project (FaReFLIGHT)</h2>
<p>
While airlines have mastered digital transformation to maximize their <em>revenue per available seat kilometer (RASK)</em>, the average consumer has been left at a severe disadvantage. Travelers face erratic price volatility, high hidden convenience charges on OTAs, and misleading "Only 2 seats left at this price!" urgency alerts.
</p>
<p>
The purpose of <strong>FaReFLIGHT</strong> is to reverse this informational asymmetry by placing enterprise-grade machine learning price intelligence directly into the hands of passengers. FaReFLIGHT predicts the <strong>cheapest fair baseline entry fare (INR)</strong> across 30 Indian cities, models how prices will escalate over the next 60 days, and connects users directly with live verified booking links.
</p>

<!-- ========================================================================= -->
<!-- CHAPTER 2: OBJECTIVES                                                    -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Chapter 2: Objectives</h1>

<h2>2.1 To Understand Digital Transformation Concepts</h2>
<p>
The theoretical and conceptual objectives of this project involve investigating the operational foundations of algorithmic enterprise pricing and consumer decision systems:
</p>
<ul>
    <li><strong>Deconstructing Dynamic Revenue Management:</strong> Analyzing the mathematical mechanisms that drive ticket pricing, specifically non-linear urgency escalation as flight departure nears.</li>
    <li><strong>Geospatial Distance Modeling:</strong> Understanding how physical geography and hub-and-spoke transit networks impact flight unit economics.</li>
    <li><strong>Informational Parity in Digital Markets:</strong> Studying how transparent open-access machine learning models protect consumers against predatory surge pricing.</li>
</ul>

<h2>2.2 To Implement a Digital Solution</h2>
<p>
The engineering objectives focus on building an end-to-end, production-ready machine learning regression software pipeline:
</p>
<ul>
    <li><strong>High-Accuracy Regression Pipeline:</strong> Designing a target-transformed regression pipeline capable of predicting Indian domestic flight prices with an $R^2$ score exceeding 0.95 and Mean Absolute Error below ₹250.</li>
    <li><strong>Cross-Algorithm Evaluation:</strong> Rigorously benchmarking six distinct machine learning algorithms (Linear Regression, Ridge, Random Forest, LightGBM, XGBoost, and HistGradientBoosting) using 5-fold cross-validation.</li>
    <li><strong>Interactive Cloud Web Dashboard:</strong> Developing and deploying a user-friendly, responsive Streamlit dashboard accessible globally without requiring local software installation.</li>
</ul>

<h2>2.3 To Improve Efficiency Using Technology</h2>
<p>
The operational and practical objectives center on optimizing consumer travel decision efficiency:
</p>
<ul>
    <li><strong>Optimal Booking Window Identification:</strong> Providing users with an interactive 60-day price trajectory graph that identifies the exact "sweet spot" before prices steepen exponentially.</li>
    <li><strong>Sub-10ms Inference Latency:</strong> Employing efficient serialized machine learning models (`joblib`) and in-memory cloud caching (`@st.cache_resource`) to generate instantaneous predictions upon route selection.</li>
    <li><strong>One-Click Live Aggregator Validation:</strong> Eliminating repetitive manual form entry across multiple travel portals by deep-linking pre-filled search parameters to MakeMyTrip, Ixigo, EaseMyTrip, and Google Flights.</li>
</ul>

<!-- ========================================================================= -->
<!-- CHAPTER 3: TECHNOLOGIES USED                                             -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Chapter 3: Technologies Used</h1>

<h2>3.1 Programming Language & Scientific Libraries</h2>
<p>
The core computational pipeline and web application are implemented using <strong>Python 3.12</strong>, chosen for its mature machine learning ecosystem and robust numerical computation packages:
</p>
<ul>
    <li><strong>NumPy (v1.26+):</strong> Powers vectorized high-performance matrix computations, mathematical trigonometry for the spherical Haversine distance formula, and random state seeding.</li>
    <li><strong>Pandas (v2.0+):</strong> Used for tabular data ingestion, datetime feature extraction, categorical binning, and dynamic data frame construction for Streamlit UI metrics.</li>
    <li><strong>Scikit-Learn (v1.6.1):</strong> The primary machine learning framework providing `ColumnTransformer`, `StandardScaler`, `OneHotEncoder`, `TransformedTargetRegressor`, 5-fold `cross_val_score`, permutation importance analysis, and `HistGradientBoostingRegressor`.</li>
    <li><strong>XGBoost (v2.0+) & LightGBM (v4.0+):</strong> High-performance distributed gradient boosting frameworks used during competitive model evaluation.</li>
    <li><strong>Matplotlib & Seaborn:</strong> Utilized in automated headless mode (`matplotlib.use('Agg')`) to generate publication-grade diagnostic plots (EDA, residual distributions, and feature importance).</li>
    <li><strong>Joblib:</strong> High-efficiency disk serialization and deserialization utility for saving trained pipeline models with minimal overhead.</li>
</ul>

<h2>3.2 Development, Version Control & Cloud Tools</h2>
<ul>
    <li><strong>Antigravity IDE & Visual Studio Code:</strong> Local development environments equipped with modern language servers, debugging terminals, and automated virtual environment management.</li>
    <li><strong>Git & GitHub:</strong> Complete version control and continuous integration hosting at <a href="https://github.com/darsh0610/FaReFLIGHT.git">github.com/darsh0610/FaReFLIGHT</a>.</li>
    <li><strong>Streamlit Community Cloud:</strong> Containerized production hosting platform delivering continuous deployment connected directly to the GitHub repository.</li>
</ul>

<h2>3.3 Applied Architectural Technologies</h2>
<ul>
    <li><strong>Supervised Machine Learning Regression:</strong> Target-transformed continuous price estimation handling right-skewed currency distributions.</li>
    <li><strong>Geospatial Great-Circle Mathematics:</strong> Haversine spherical trigonometric calculation transforming geographic coordinates into actual flight path kilometers.</li>
    <li><strong>Reactive Web Architecture:</strong> Streamlit reactive state model delivering interactive controls without heavy frontend JavaScript frameworks.</li>
</ul>

<!-- ========================================================================= -->
<!-- CHAPTER 4: METHODOLOGY                                                   -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Chapter 4: Methodology</h1>

<h2>4.1 Data Collection & Geospatial Synthesis</h2>
<p>
To simulate realistic Indian aviation dynamics across the entire subcontinent, a geospatial master database comprising <strong>30 major Indian domestic airports</strong> spanning <strong>24 States and Union Territories</strong> was formulated.
</p>

<table>
    <thead>
        <tr>
            <th>City / Airport</th>
            <th>State / Union Territory</th>
            <th>IATA Code</th>
            <th>Airport Classification</th>
        </tr>
    </thead>
    <tbody>
        <tr><td>Delhi</td><td>National Capital Territory</td><td>DEL</td><td>Tier-1 Mega Hub</td></tr>
        <tr><td>Mumbai</td><td>Maharashtra</td><td>BOM</td><td>Tier-1 Mega Hub</td></tr>
        <tr><td>Bengaluru</td><td>Karnataka</td><td>BLR</td><td>Tier-1 Mega Hub</td></tr>
        <tr><td>Hyderabad</td><td>Telangana</td><td>HYD</td><td>Tier-1 Major Hub</td></tr>
        <tr><td>Chennai</td><td>Tamil Nadu</td><td>MAA</td><td>Tier-1 Major Hub</td></tr>
        <tr><td>Kolkata</td><td>West Bengal</td><td>CCU</td><td>Tier-1 Major Hub</td></tr>
        <tr><td>Ahmedabad</td><td>Gujarat</td><td>AMD</td><td>Tier-1 Major Hub</td></tr>
        <tr><td>Goa (Dabolim/Mopa)</td><td>Goa</td><td>GOI</td><td>High-Demand Tourist Hub</td></tr>
        <tr><td>Srinagar</td><td>Jammu & Kashmir</td><td>SXR</td><td>High-Demand Tourist Hub</td></tr>
        <tr><td>Kochi</td><td>Kerala</td><td>COK</td><td>High-Demand Tourist Hub</td></tr>
        <tr><td>Port Blair</td><td>Andaman & Nicobar Islands</td><td>IXZ</td><td>Island Tourist Destination</td></tr>
    </tbody>
</table>

<p>
<strong>Spherical Great-Circle Distance (Haversine Formula):</strong><br>
Real flight route distance is computed between origin $(lat_1, lon_1)$ and destination $(lat_2, lon_2)$ using the Haversine trigonometric formulation:
</p>
<div class="code-box">
a = sin²(Δφ / 2) + cos(φ₁) · cos(φ₂) · sin²(Δλ / 2)<br>
d = 2 · R · arcsin(√a)
</div>
<p>where R = 6,371 km (mean radius of the Earth), &Delta;&phi; is the latitude difference in radians, and &Delta;&lambda; is the longitude difference in radians.</p>

<h2>4.2 Problem Identification</h2>
<p>
The core problem addressed by FaReFLIGHT is the non-linear, multi-variable opacity of flight ticket pricing:
</p>
<ol>
    <li><strong>Exponential Urgency Curves:</strong> Flight fares remain relatively flat 60 to 20 days prior to departure, then experience aggressive exponential price hardening inside the final 7 days.</li>
    <li><strong>Target Price Skewness:</strong> Airfare prices are non-normally distributed with long right-hand tails (emergency last-minute fares). Training models directly on raw prices causes severe heteroscedasticity and high residuals.</li>
    <li><strong>Carrier Disparity:</strong> Budget carriers (IndiGo, Akasa, SpiceJet) determine the lowest baseline entry ticket, while full-service airlines (Vistara, Air India) maintain price premiums.</li>
</ol>

<div class="figure-container">
    <img class="figure-img" src="{eda_b64}" alt="Exploratory Data Analysis Plots">
    <div class="figure-caption">Figure 4.1: Exploratory Data Analysis highlighting distance correlation, booking window urgency curves, and right-skewed price distribution.</div>
</div>

<h2>4.3 System Design & Feature Engineering</h2>
<p>
To resolve target skewness and capture all dynamic pricing signals, an end-to-end Scikit-Learn `Pipeline` was constructed:
</p>
<ul>
    <li><strong>Target Transformation:</strong> Wrapped the regressor with `TransformedTargetRegressor` using $y' = \log(1 + y)$ during model fitting and $y = \exp(y') - 1$ during inference, ensuring Gaussian residual distribution.</li>
    <li><strong>Numeric Preprocessing:</strong> Applied `StandardScaler` to continuous numerical features: `days_left`, `distance_km`, `duration_h`, `travel_month`, and `day_of_week`.</li>
    <li><strong>Categorical Encoding:</strong> Applied `OneHotEncoder(handle_unknown='ignore')` to categorical variables: `airline`, `departure_time` (Day / Night), `source_city`, `destination_city`, `source_state`, and `destination_state`.</li>
    <li><strong>Engineered Flags:</strong> Included binary indicators: `is_weekend` (Friday/Saturday/Sunday flights), `peak_season` (festive calendar windows: Holi, Summer vacations, Diwali/Dussehra, Christmas/New Year), `same_state` (intra-state regional routes), and `hub_to_hub` connectivity.</li>
</ul>

<h2>4.4 Implementation & Model Benchmarking</h2>
<p>
Six machine learning algorithms were trained and cross-validated across domestic route configurations. The models were evaluated using Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), Mean Absolute Percentage Error (MAPE), and Coefficient of Determination ($R^2$).
</p>

<table>
    <thead>
        <tr>
            <th>Model Algorithm</th>
            <th>MAE (₹)</th>
            <th>RMSE (₹)</th>
            <th>MAPE (%)</th>
            <th>R² Score</th>
            <th>5-Fold CV R²</th>
        </tr>
    </thead>
    <tbody>
        <tr style="background-color: #fef3c7; font-weight: bold;">
            <td>HistGradientBoostingRegressor ★</td>
            <td>₹ 193.60</td>
            <td>₹ 267.26</td>
            <td>3.48%</td>
            <td>0.985</td>
            <td>0.985</td>
        </tr>
        <tr>
            <td>LightGBM Regressor</td>
            <td>₹ 194.22</td>
            <td>₹ 267.87</td>
            <td>3.50%</td>
            <td>0.985</td>
            <td>0.985</td>
        </tr>
        <tr>
            <td>XGBoost Regressor</td>
            <td>₹ 195.21</td>
            <td>₹ 270.41</td>
            <td>3.52%</td>
            <td>0.985</td>
            <td>0.984</td>
        </tr>
        <tr>
            <td>Random Forest Regressor</td>
            <td>₹ 246.60</td>
            <td>₹ 352.27</td>
            <td>4.32%</td>
            <td>0.974</td>
            <td>0.971</td>
        </tr>
        <tr>
            <td>Ridge Regression</td>
            <td>₹ 716.40</td>
            <td>₹ 975.57</td>
            <td>12.51%</td>
            <td>0.804</td>
            <td>0.804</td>
        </tr>
        <tr>
            <td>Linear Regression</td>
            <td>₹ 716.40</td>
            <td>₹ 975.57</td>
            <td>12.51%</td>
            <td>0.804</td>
            <td>0.804</td>
        </tr>
    </tbody>
</table>

<div class="figure-container">
    <img class="figure-img" src="{comp_b64}" alt="Model Comparison Chart">
    <div class="figure-caption">Figure 4.2: Machine Learning Model Comparison across MAE, RMSE, and R² Score.</div>
</div>

<h2>4.5 Feature Importance & Residual Diagnostics</h2>
<p>
Permutation importance analysis was performed on the winning HistGradientBoosting model over test samples to determine feature attribution. As illustrated in Figure 4.3, the booking window countdown (`days_left`) and route distance (`distance_km`) account for over 70% of price variance, corroborating enterprise revenue yield management theory.
</p>

<div class="figure-container">
    <img class="figure-img" src="{feat_b64}" alt="Feature Importance Plot">
    <div class="figure-caption">Figure 4.3: Permutation Importance of engineered features on flight fare prediction.</div>
</div>

<p>
Diagnostic evaluation of model predictions against ground truth (Figure 4.4) indicates exceptional linearity along the identity line (y = y_actual) across the entire fare spectrum, with low and evenly distributed residuals.
</p>

<div class="figure-container">
    <img class="figure-img" src="{act_b64}" alt="Actual vs Predicted Scatter Plot">
    <div class="figure-caption">Figure 4.4: Scatter Plot of Actual vs. Predicted Flight Fares demonstrating high goodness-of-fit.</div>
</div>

<!-- ========================================================================= -->
<!-- CHAPTER 5: CONCLUSION                                                    -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>Chapter 5: Conclusion</h1>

<p>
This project successfully designed, implemented, and deployed <strong>FaReFLIGHT</strong>, demonstrating how applied machine learning and cloud technology drive tangible <strong>Digital Transformation</strong> in consumer aviation commerce.
</p>

<div class="callout">
    <strong>Key Project Accomplishments:</strong>
    <ul>
        <li><strong>Algorithmic Excellence:</strong> Selected HistGradientBoostingRegressor achieved state-of-the-art accuracy with an $R^2$ score of <strong>0.985</strong> and Mean Absolute Error under <strong>₹ 194</strong>.</li>
        <li><strong>Domain-Accurate Modeling:</strong> Successfully formulated non-linear urgency curves and spherical Haversine geospatial calculations across 30 Indian cities and 24 States/UTs.</li>
        <li><strong>Production Cloud Deployment:</strong> Hosted publicly on Streamlit Community Cloud at <a href="https://fareflight.streamlit.app" target="_blank"><strong>fareflight.streamlit.app</strong></a> with a streamlined ~80 LOC architecture, self-healing model fallbacks, and sub-10ms inference.</li>
        <li><strong>Consumer Value & Transparency:</strong> Empowered users with an interactive 60-day price trajectory curve and pre-configured deep-links to verify live deals on MakeMyTrip, Ixigo, EaseMyTrip, and Google Flights.</li>
    </ul>
</div>

<h3>Future Scope & Scalability:</h3>
<ul>
    <li><strong>Automated Scraping Pipelines:</strong> Integrating scheduled headless browser crawlers (Scrapy / Playwright) to continuously collect live OTA quotes and retrain the model on seasonal drift.</li>
    <li><strong>Connecting Flight & Layover Modeling:</strong> Expanding the feature matrix to include 1-stop and 2-stop flights with layover duration and connecting hub transfer costs.</li>
    <li><strong>Fare Drop Alerts:</strong> Adding automated email / SMS webhooks notifying passengers when a route enters its optimal booking price window.</li>
</ul>

<!-- ========================================================================= -->
<!-- REFERENCES                                                               -->
<!-- ========================================================================= -->
<div class="page-break"></div>
<h1>References</h1>

<ol>
    <li>Talluri, K. T., & van Ryzin, G. J. (2004). <em>The Theory and Practice of Revenue Management</em>. Springer Science & Business Media.</li>
    <li>Pedregosa, F., et al. (2011). "Scikit-learn: Machine Learning in Python." <em>Journal of Machine Learning Research</em>, 12, 2825-2830.</li>
    <li>Ke, G., et al. (2017). "LightGBM: A Highly Efficient Gradient Boosting Decision Tree." <em>Advances in Neural Information Processing Systems (NeurIPS)</em>, 30, 3146-3154.</li>
    <li>Chen, T., & Guestrin, C. (2016). "XGBoost: A Scalable Tree Boosting System." <em>ACM SIGKDD International Conference on Knowledge Discovery and Data Mining</em>, 785-794.</li>
    <li>Sinnott, R. W. (1984). "Virtues of the Haversine." <em>Sky and Telescope</em>, 68(2), 159.</li>
    <li>Streamlit Documentation. (2024). "Streamlit Architecture and Execution Model." Available at: <a href="https://docs.streamlit.io">https://docs.streamlit.io</a>.</li>
    <li>Solanki, D. B. (2026). "FaReFLIGHT: Domestic Flight Fare Regression Predictor." GitHub Repository: <a href="https://github.com/darsh0610/FaReFLIGHT">https://github.com/darsh0610/FaReFLIGHT</a>.</li>
</ol>

</body>
</html>
"""
    with open("temp_report.html", "w", encoding="utf-8") as f:
        f.write(html_content)

    print("Generating PDF via Playwright...")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html_content, wait_until="networkidle")
        page.pdf(
            path=pdf_output,
            format="A4",
            print_background=True,
            margin={"top": "20mm", "bottom": "20mm", "left": "18mm", "right": "18mm"},
            display_header_footer=True,
            header_template='<div style="font-size: 8pt; color: #94a3b8; width: 100%; text-align: right; padding-right: 18mm; font-family: sans-serif;">FaReFLIGHT | Gandhinagar University</div>',
            footer_template='<div style="font-size: 8pt; color: #94a3b8; width: 100%; text-align: center; font-family: sans-serif;">Page <span class="pageNumber"></span> of <span class="totalPages"></span></div>'
        )
        browser.close()
    
    if os.path.exists("temp_report.html"):
        os.remove("temp_report.html")
    print(f"Successfully generated PDF: {pdf_output}")

def build_docx_report(docx_output):
    doc = docx.Document()
    
    # Page setup
    for sec in doc.sections:
        sec.top_margin = Inches(0.9)
        sec.bottom_margin = Inches(0.9)
        sec.left_margin = Inches(0.8)
        sec.right_margin = Inches(0.8)
    
    # Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_title.add_run("FaReFLIGHT\n")
    r.font.size = Pt(26)
    r.font.bold = True
    r.font.color.rgb = RGBColor(15, 32, 67)
    
    r_sub = p_title.add_run("AI-Driven Domestic Flight Fare Regression Predictor & Live Deal Analyzer\n\n")
    r_sub.font.size = Pt(13)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(235, 94, 40)
    
    r_rep = p_title.add_run("A PROJECT REPORT ON DIGITAL TRANSFORMATION\n\n")
    r_rep.font.size = Pt(14)
    r_rep.font.bold = True
    r_rep.font.color.rgb = RGBColor(30, 64, 175)
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.add_run("Submitted by\n").font.size = Pt(11)
    r_name = p_sub.add_run("SOLANKI DARSH BHARATKUMAR\n")
    r_name.font.size = Pt(14)
    r_name.font.bold = True
    p_sub.add_run("Enrollment No: 240101005122\n\n").font.size = Pt(11)
    
    p_deg = doc.add_paragraph()
    p_deg.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_deg.add_run("In partial fulfillment for the award of the degree of\n").font.size = Pt(10.5)
    r_be = p_deg.add_run("BACHELOR OF ENGINEERING\n")
    r_be.font.size = Pt(13)
    r_be.font.bold = True
    p_deg.add_run("In\nDepartment of Computer Engineering / Artificial Intelligence & Machine Learning\nGandhinagar Institute of Technology\n\n").font.size = Pt(11)
    
    if os.path.exists(LOGO_PATH):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.add_run().add_picture(LOGO_PATH, width=Inches(5.0))
        
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_u = p_univ.add_run("GANDHINAGAR UNIVERSITY\n")
    r_u.font.size = Pt(14)
    r_u.font.bold = True
    p_univ.add_run("(Established and Incorporated Under Gujarat Private Universities Act 2009, Amendment: Guj. Act No. 7 of 2022)\n").font.size = Pt(9.5)
    p_univ.add_run("Gandhinagar University, Kalol, Gandhinagar\n").font.size = Pt(11)
    p_univ.add_run("[Academic Year: 2026-2027]").font.bold = True
    
    doc.add_page_break()
    
    # Acknowledgement
    h = doc.add_heading("Acknowledgement", level=1)
    doc.add_paragraph(
        "I would like to express my deepest gratitude to Gandhinagar University and the Department of Computer Engineering / Artificial Intelligence & Machine Learning for providing the infrastructure, guidance, and academic environment necessary to complete this project."
    )
    doc.add_paragraph(
        "I extend my sincere thanks to my faculty guides and mentors for their constructive feedback and encouragement throughout the design, training, and cloud deployment of the FaReFLIGHT application."
    )
    p_sign = doc.add_paragraph("\n\nSOLANKI DARSH BHARATKUMAR\nEnrollment No: 240101005122\nGandhinagar University")
    p_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    
    doc.add_page_break()
    
    # Abstract
    doc.add_heading("Abstract", level=1)
    doc.add_paragraph(
        "The airline ticketing domain has experienced immense structural change through Digital Transformation. However, sophisticated yield management and non-linear dynamic surge pricing have created severe information asymmetry for consumers. This project develops FaReFLIGHT, an AI-powered regression platform predicting fair entry flight prices across 30 Indian cities and 24 States/UTs. Integrating great-circle Haversine geospatial calculations, non-linear urgency curves (<7 days surge), holiday schedules, and carrier tiers, the selected HistGradientBoosting model achieved an outstanding R² of 0.985 and MAE of ₹ 193.60. Deployed publicly on Streamlit Cloud at fareflight.streamlit.app, FaReFLIGHT provides dynamic 60-day price trajectory analytics and direct live portal comparisons (MakeMyTrip, Ixigo, EaseMyTrip, Google Flights)."
    )
    
    doc.add_page_break()
    
    # TOC
    doc.add_heading("Table of Contents", level=1)
    toc_items = [
        ("Acknowledgement", "i"),
        ("Abstract", "ii"),
        ("Table of Contents", "iii"),
        ("Chapter 1: Introduction", "1"),
        ("    1.1 What is Digital Transformation", "1"),
        ("    1.2 Role in Industries", "2"),
        ("    1.3 Purpose of the Project", "3"),
        ("Chapter 2: Objectives", "4"),
        ("    2.1 To Understand Digital Transformation Concepts", "4"),
        ("    2.2 To Implement a Digital Solution", "5"),
        ("    2.3 To Improve Efficiency Using Technology", "5"),
        ("Chapter 3: Technologies Used", "6"),
        ("    3.1 Programming Language (Python 3.12 Stack)", "6"),
        ("    3.2 Development & Deployment Tools", "7"),
        ("    3.3 Technologies (Machine Learning, Cloud & Web)", "8"),
        ("Chapter 4: Methodology", "9"),
        ("    4.1 Data Collection & Geospatial Synthesis", "9"),
        ("    4.2 Tools & Technologies Used in Pipeline", "10"),
        ("    4.3 Problem Identification", "11"),
        ("    4.4 System Design & Feature Engineering", "12"),
        ("    4.5 Implementation & Experimental Results", "14"),
        ("Chapter 5: Conclusion", "17"),
        ("References", "18")
    ]
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.rows[0].cells[0].text = "Section Title"
    t.rows[0].cells[1].text = "Page"
    for item, page in toc_items:
        row = t.add_row()
        row.cells[0].text = item
        row.cells[1].text = page
        
    doc.add_page_break()
    
    # Chapter 1
    doc.add_heading("Chapter 1: Introduction", level=1)
    doc.add_heading("1.1 What is Digital Transformation", level=2)
    doc.add_paragraph(
        "Digital Transformation (DX) is the profound integration of digital technologies into all areas of business and operations. It transforms how organizations operate, deliver value, and interact with customers using data-driven intelligence and predictive machine learning models."
    )
    doc.add_heading("1.2 Role in Industries", level=2)
    doc.add_paragraph(
        "In aviation and tourism, digital transformation transitioned operations from manual booking counters to centralized reservation systems, online travel agencies (OTAs), and modern algorithmic dynamic pricing engines. Airlines utilize automated yield management algorithms to maximize revenue per available seat kilometer."
    )
    doc.add_heading("1.3 Purpose of the Project", level=2)
    doc.add_paragraph(
        "The purpose of FaReFLIGHT is to democratize price intelligence for passengers. By analyzing 30 Indian cities with machine learning regression, FaReFLIGHT predicts fair baseline fares, forecasts 60-day price trajectories, and bridges users directly to live booking portals with pre-filled route parameters."
    )
    
    # Chapter 2
    doc.add_heading("Chapter 2: Objectives", level=1)
    doc.add_heading("2.1 To Understand Digital Transformation Concepts", level=2)
    doc.add_paragraph(
        "To study airline yield management algorithms, dynamic surge curves, and the role of data transparency in consumer decision making."
    )
    doc.add_heading("2.2 To Implement a Digital Solution", level=2)
    doc.add_paragraph(
        "To design and deploy an end-to-end Machine Learning regression pipeline capable of predicting Indian domestic flight prices with R² > 0.95 and sub-₹200 error."
    )
    doc.add_heading("2.3 To Improve Efficiency Using Technology", level=2)
    doc.add_paragraph(
        "To provide instantaneous sub-10ms fare calculations, identify optimal booking days on interactive trajectory charts, and save user booking time via direct OTA deep-links."
    )
    
    # Chapter 3
    doc.add_heading("Chapter 3: Technologies Used", level=1)
    doc.add_heading("3.1 Programming Language", level=2)
    doc.add_paragraph(
        "Python 3.12 with NumPy, Pandas, Scikit-Learn 1.6.1, Joblib, Matplotlib, and LightGBM / XGBoost."
    )
    doc.add_heading("3.2 Tools", level=2)
    doc.add_paragraph(
        "Antigravity IDE / VS Code, Git & GitHub (darsh0610/FaReFLIGHT), and Streamlit Community Cloud."
    )
    doc.add_heading("3.3 Technologies", level=2)
    doc.add_paragraph(
        "Supervised Machine Learning regression, Haversine spherical geospatial trigonometry, and reactive Streamlit web architecture."
    )
    
    # Chapter 4
    doc.add_heading("Chapter 4: Methodology", level=1)
    doc.add_heading("4.1 Data Collection & Geospatial Synthesis", level=2)
    doc.add_paragraph(
        "Formulated a database of 30 domestic airports across 24 States and UTs. Route distances are calculated using the great-circle Haversine formula."
    )
    doc.add_heading("4.2 Problem Identification", level=2)
    doc.add_paragraph(
        "Dynamic surge pricing accelerates exponentially within 7 days of departure, while airfares exhibit heavy right-skewness. These factors demand logarithmic target transformation and non-linear regression algorithms."
    )
    doc.add_heading("4.3 Design & Implementation", level=2)
    doc.add_paragraph(
        "Evaluated 6 algorithms with 5-fold cross-validation. HistGradientBoostingRegressor emerged as the best performer:"
    )
    
    # Table of models
    t_models = doc.add_table(rows=1, cols=5)
    t_models.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdrs = ["Model", "MAE (₹)", "RMSE (₹)", "MAPE (%)", "R² Score"]
    for idx, h_text in enumerate(hdrs):
        t_models.rows[0].cells[idx].text = h_text
    
    m_data = [
        ["HistGradientBoosting ★", "₹ 193.60", "₹ 267.26", "3.48%", "0.985"],
        ["LightGBM", "₹ 194.22", "₹ 267.87", "3.50%", "0.985"],
        ["XGBoost", "₹ 195.21", "₹ 270.41", "3.52%", "0.985"],
        ["Random Forest", "₹ 246.60", "₹ 352.27", "4.32%", "0.974"],
        ["Ridge Regression", "₹ 716.40", "₹ 975.57", "12.51%", "0.804"],
        ["Linear Regression", "₹ 716.40", "₹ 975.57", "12.51%", "0.804"]
    ]
    for row_values in m_data:
        r_cells = t_models.add_row().cells
        for col_idx, val in enumerate(row_values):
            r_cells[col_idx].text = val
            
    doc.add_paragraph(
        "\nThe app was successfully deployed to Streamlit Community Cloud at https://fareflight.streamlit.app."
    )
    
    # Chapter 5
    doc.add_heading("Chapter 5: Conclusion", level=1)
    doc.add_paragraph(
        "FaReFLIGHT demonstrates how digital transformation and supervised machine learning can restore price transparency in aviation. Achieving 98.5% R² accuracy, the model empowers consumers with actionable booking analytics and direct aggregator verification."
    )
    
    # References
    doc.add_heading("References", level=1)
    refs = [
        "1. Talluri, K. T., & van Ryzin, G. J. (2004). The Theory and Practice of Revenue Management. Springer.",
        "2. Pedregosa, F., et al. (2011). Scikit-learn: Machine Learning in Python. JMLR, 12, 2825-2830.",
        "3. Chen, T., & Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. ACM SIGKDD.",
        "4. Sinnott, R. W. (1984). Virtues of the Haversine. Sky and Telescope, 68(2), 159.",
        "5. FaReFLIGHT Live Application: https://fareflight.streamlit.app",
        "6. FaReFLIGHT GitHub Repository: https://github.com/darsh0610/FaReFLIGHT"
    ]
    for rf in refs:
        doc.add_paragraph(rf)
        
    doc.save(docx_output)
    print(f"Successfully generated DOCX: {docx_output}")

if __name__ == "__main__":
    pdf_path = os.path.join(BASE_DIR, "FaReFLIGHT_Digital_Transformation_Report.pdf")
    docx_path = os.path.join(BASE_DIR, "FaReFLIGHT_Digital_Transformation_Report.docx")
    build_pdf_report(pdf_path)
    build_docx_report(docx_path)
