import textwrap
from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st

from src.resume_parser import extract_text_from_pdf
from src.skill_extractor import extract_skills
from src.analyser import calculate_text_similarity
from src.requirement_analyzer import extract_requirements, evaluate_requirements
from src.scoring import generate_score_summary
from src.recommendations import generate_recommendations
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether


st.set_page_config(
    page_title="CareerLens — Resume & Job Match",
    page_icon="🎯",
    layout="wide"
)

if "analysis_complete" not in st.session_state:
    st.session_state.analysis_complete = False

if "analysis_data" not in st.session_state:
    st.session_state.analysis_data = {}


def build_pdf_report(
    match_score,
    similarity_percentage,
    matched_skills,
    missing_skills,
    resume_skills,
    job_skills,
    readiness,
    strength,
    concern,
    readiness_detail,
    readiness_action,
    strength_detail,
    strength_action,
    concern_detail,
    concern_action,
    results,
    recommendations,
):
    """Build a polished A4 CareerLens PDF report."""

    buffer = BytesIO()
    width, height = A4

    navy = colors.HexColor("#111827")
    indigo = colors.HexColor("#4F46E5")
    light_indigo = colors.HexColor("#EEF2FF")
    slate = colors.HexColor("#64748B")
    border = colors.HexColor("#E2E8F0")
    light = colors.HexColor("#F8FAFC")
    green_bg = colors.HexColor("#F0FDF4")
    orange_bg = colors.HexColor("#FFF7ED")

    styles = getSampleStyleSheet()

    title = ParagraphStyle(
        "Title2", parent=styles["Title"],
        fontName="Helvetica-Bold", fontSize=25, leading=30,
        textColor=navy, alignment=TA_LEFT, spaceAfter=6
    )
    subtitle = ParagraphStyle(
        "Subtitle2", parent=styles["Normal"],
        fontName="Helvetica", fontSize=10.5, leading=16,
        textColor=slate
    )
    section = ParagraphStyle(
        "Section2", parent=styles["Heading2"],
        fontName="Helvetica-Bold", fontSize=15, leading=19,
        textColor=navy, spaceBefore=13, spaceAfter=8
    )
    body = ParagraphStyle(
        "Body2", parent=styles["BodyText"],
        fontName="Helvetica", fontSize=9.5, leading=14,
        textColor=colors.HexColor("#475569")
    )
    small = ParagraphStyle(
        "Small2", parent=styles["BodyText"],
        fontName="Helvetica", fontSize=8.5, leading=12,
        textColor=slate
    )
    label = ParagraphStyle(
        "Label2", parent=styles["BodyText"],
        fontName="Helvetica-Bold", fontSize=8.2, leading=11,
        textColor=slate
    )
    value = ParagraphStyle(
        "Value2", parent=styles["BodyText"],
        fontName="Helvetica-Bold", fontSize=15, leading=19,
        textColor=navy
    )

    def header_footer(canvas, doc):
        canvas.saveState()

        canvas.setStrokeColor(border)
        canvas.setLineWidth(0.7)
        canvas.line(18 * mm, height - 17 * mm, width - 18 * mm, height - 17 * mm)

        canvas.setFont("Helvetica-Bold", 9.5)
        canvas.setFillColor(indigo)
        canvas.drawString(18 * mm, height - 13 * mm, "CAREERLENS")

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(slate)
        canvas.drawRightString(
            width - 18 * mm,
            height - 13 * mm,
            "Resume Intelligence Report"
        )

        canvas.line(18 * mm, 14 * mm, width - 18 * mm, 14 * mm)

        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(
            18 * mm, 9 * mm,
            "CareerLens • Resume Intelligence made simple."
        )
        canvas.drawRightString(
            width - 18 * mm, 9 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=25 * mm,
        bottomMargin=21 * mm,
        title="CareerLens Resume Analysis Report",
        author="CareerLens"
    )

    story = [
        Spacer(1, 5 * mm),
        Paragraph("Your CareerLens Report", title),
        Paragraph(
            "A clear snapshot of how your resume aligns with the target role "
            "and where you can improve next.",
            subtitle
        ),
        Spacer(1, 7 * mm)
    ]

    score_table = Table(
        [
            [
                Paragraph("WEIGHTED MATCH", label),
                Paragraph("REQUIREMENTS MET", label),
                Paragraph("NLP SIMILARITY", label)
            ],
            [
                Paragraph("N/A" if match_score is None else f"{match_score:.0f}%", value),
                Paragraph(f"{sum(r['satisfied'] for r in results if r['priority'] != 'optional')} / {sum(r['priority'] != 'optional' for r in results)}", value),
                Paragraph(f"{similarity_percentage:.0f}%", value)
            ],
            [
                Paragraph("Overall fit", small),
                Paragraph("Non-optional groups", small),
                Paragraph("Text-level similarity", small)
            ]
        ],
        colWidths=[55 * mm] * 3
    )
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light),
        ("BOX", (0, 0), (-1, -1), .8, border),
        ("INNERGRID", (0, 0), (-1, -1), .5, border),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [score_table, Spacer(1, 4 * mm)]

    story.append(Paragraph("Recruiter snapshot", section))

    snapshot = Table(
        [
            [
                Paragraph("ESTIMATED ALIGNMENT", label),
                Paragraph("RESUME STRENGTH", label),
                Paragraph("MAIN CONCERN", label)
            ],
            [
                Paragraph(readiness, value),
                Paragraph(strength, value),
                Paragraph(concern, value)
            ]
        ],
        colWidths=[55 * mm] * 3
    )
    snapshot.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("BOX", (0, 0), (-1, -1), .8, border),
        ("INNERGRID", (0, 0), (-1, -1), .5, border),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story += [snapshot, Spacer(1, 2 * mm)]

    meaning = Table(
        [
            [
                Paragraph("<b>Estimated alignment</b>", body),
                Paragraph(readiness_detail, body)
            ],
            [
                Paragraph("<b>Resume strength</b>", body),
                Paragraph(strength_detail, body)
            ],
            [
                Paragraph("<b>Main concern</b>", body),
                Paragraph(concern_detail, body)
            ]
        ],
        colWidths=[42 * mm, 123 * mm]
    )
    meaning.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), light_indigo),
        ("BOX", (0, 0), (-1, -1), .7, border),
        ("INNERGRID", (0, 0), (-1, -1), .5, border),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story += [meaning]

    story.append(Paragraph("Skill match", section))

    matched = ", ".join(sorted(matched_skills)) if matched_skills else "None identified."
    missing = ", ".join(sorted(missing_skills)) if missing_skills else "None identified."

    skills = Table(
        [
            [Paragraph("MATCHED SKILLS", label), Paragraph("SKILLS TO STRENGTHEN", label)],
            [Paragraph(matched, body), Paragraph(missing, body)]
        ],
        colWidths=[82.5 * mm, 82.5 * mm]
    )
    skills.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), green_bg),
        ("BACKGROUND", (1, 0), (1, -1), orange_bg),
        ("BOX", (0, 0), (-1, -1), .7, border),
        ("INNERGRID", (0, 0), (-1, -1), .5, border),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story += [skills]

    story.append(Paragraph("Recommended next steps", section))

    for number, action in enumerate(
        [readiness_action, strength_action, concern_action], 1
    ):
        story.append(Paragraph(f"<b>{number}.</b> {action}", body))
        story.append(Spacer(1, 2 * mm))

    

    coverage = Table(
        [
            [
                Paragraph("RESUME SKILLS DETECTED", label),
                Paragraph("JOB SKILLS DETECTED", label)
            ],
            [
                Paragraph(str(len(resume_skills)), value),
                Paragraph(str(len(job_skills)), value)
            ]
        ],
        colWidths=[82.5 * mm, 82.5 * mm]
    )
    coverage.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light),
        ("BOX", (0, 0), (-1, -1), .7, border),
        ("INNERGRID", (0, 0), (-1, -1), .5, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story += [KeepTogether([Paragraph("Analysis coverage", section), coverage]), Spacer(1, 6 * mm)]
    story.append(Paragraph("Requirement breakdown", section))
    for r in results:
        name = " or ".join(r["skills"])
        status = "Matched" if r["satisfied"] else ("Optional - unmatched" if r["priority"] == "optional" else "Not detected")
        story.append(Paragraph(escape(f"{r['priority'].title()}: {name} - {status}"), body))
    story.append(Paragraph("Priority-based recommendations", section))
    for category, messages in recommendations.items():
        for message in messages:
            story.append(Paragraph(escape(f"{category.replace('_', ' ').title()}: {message}"), body))

    takeaway = Table(
        [[Paragraph(
            "<b>CareerLens takeaway</b><br/>"
            "Use this report as a roadmap, not a verdict. Focus on building "
            "genuine skills and relevant projects, then keep your resume "
            "targeted to the roles you want.",
            body
        )]],
        colWidths=[165 * mm]
    )
    takeaway.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light_indigo),
        ("BOX", (0, 0), (-1, -1), .8, colors.HexColor("#C7D2FE")),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(takeaway)
    story.append(Paragraph("Scores are rule-based estimates, not ATS scores or hiring predictions. Optional requirements do not reduce weighted coverage.", small))

    doc.build(
        story,
        onFirstPage=header_footer,
        onLaterPages=header_footer
    )

    return buffer.getvalue()


# Dashboard UI
from html import escape as html_escape
import hashlib

st.markdown('''<style>
.stApp {background:#f5f7fb;color:#17243b;}
.block-container {max-width:1200px;padding-top:2.2rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#ffffff;border-right:1px solid #e1e7f0;}
[data-testid="stHeader"] {background:#f5f7fb;}
.brand {font-size:25px;font-weight:800;letter-spacing:-1px;color:#17243b;}
.brand b {color:#4f46e5;}
.eyebrow {font-size:11px;letter-spacing:1.6px;font-weight:750;color:#4f46e5;text-transform:uppercase;}
.headline {font-size:clamp(26px,4vw,38px);font-weight:800;letter-spacing:-1.4px;color:#17243b;line-height:1.2;margin:8px 0;}
.muted {color:#59677d;font-size:14px;line-height:1.55;}
.panel {background:#fff;border:1px solid #e1e7f0;border-radius:16px;padding:20px;margin-bottom:10px;}
.metric {background:#fff;border:1px solid #e1e7f0;border-radius:14px;padding:16px;min-height:110px;}
.metric-label {font-size:12px;color:#59677d;font-weight:650;}
.metric-number {font-size:29px;font-weight:800;letter-spacing:-.8px;color:#17243b;margin:5px 0;}
.score-wrap {display:flex;align-items:center;gap:20px;flex-wrap:wrap;}
.ring {width:116px;height:116px;border-radius:50%;display:grid;place-items:center;flex-shrink:0;}
.ring-inner {width:94px;height:94px;background:white;border-radius:50%;display:grid;place-items:center;font-size:30px;font-weight:800;color:#17243b;}
.chips {display:flex;flex-wrap:wrap;gap:7px;margin-top:12px;}
.chip {font-size:12px;font-weight:600;padding:6px 10px;border-radius:7px;line-height:1.4;}
.good {background:#e8f5ee;color:#17633c;}.gap {background:#fff1e5;color:#93400c;}.neutral {background:#eef1f8;color:#46536b;}
.action {border:1px solid #e1e7f0;border-left:3px solid #4f46e5;background:#fff;border-radius:9px;padding:12px 15px;margin:8px 0;color:#25334b;font-size:14px;}
[data-testid="stMetric"] {background:white;border:1px solid #e1e7f0;padding:14px;border-radius:12px;}
.stTabs [data-baseweb="tab-list"] {gap:12px;}.stTabs [data-baseweb="tab"] {font-weight:650;}
</style>''',unsafe_allow_html=True)

def chips(title, items, kind, empty):
    tags = ''.join(f'<span class="chip {kind}">{html_escape(str(x))}</span>' for x in items)
    st.markdown(f'<div class="panel"><strong>{title}</strong><div class="chips">{tags or html_escape(empty)}</div></div>',unsafe_allow_html=True)

def metric(label, value, note):
    st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-number">{value}</div><div class="muted">{note}</div></div>',unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand">Career<b>Lens</b></div>',unsafe_allow_html=True)
    st.caption('Resume intelligence workspace')
    st.divider()
    st.markdown('**Workspace**')
    st.caption('01  ·  Resume & job description')
    st.caption('02  ·  Match analysis')
    st.caption('03  ·  Improvement plan')
    st.caption('04  ·  Export report')
    st.divider()
    st.markdown('**Scoring methodology**')
    st.caption('Required ×3 · Preferred ×2 · Responsibilities ×1 · Optional ×0')
    st.caption('Rule-based estimates, not an ATS or hiring prediction.')
    st.caption('CareerLens / v2.0 development')

st.markdown('<div class="eyebrow">Career workspace / Resume analysis</div><div class="headline">Make your next application count.</div><div class="muted">Compare your resume with a target role and discover what to improve next.</div>',unsafe_allow_html=True)
st.write('')
with st.container(border=True):
    st.subheader('Your application')
    left,right=st.columns([1,1.4])
    with left:
        uploaded_resume=st.file_uploader('01 · Resume (PDF)',type=['pdf'])
        st.caption('Use a text-based PDF for reliable extraction.')
    with right:
        job_description=st.text_area('02 · Job description',height=150,placeholder='Paste the complete job description…')
    analyze_button=st.button('Analyze application',type='primary',use_container_width=True)

fingerprint=hashlib.sha256((uploaded_resume.getvalue() if uploaded_resume else b'')+b'\x00'+job_description.encode()).hexdigest()
if analyze_button:

    st.session_state.analysis_complete = False

    if uploaded_resume is None:
        st.warning("Please upload your resume to continue.")
        st.stop()

    if not job_description.strip():
        st.warning("Please paste a job description to continue.")
        st.stop()

    with st.spinner("Reading your resume and comparing it with the role..."):

        try:
            uploaded_resume.seek(0)
            resume_text = extract_text_from_pdf(uploaded_resume)
        except Exception:
            st.error("Could not read this PDF. Please upload a valid, readable PDF.")
            st.stop()
        if not resume_text.strip():
            st.warning("No readable text found. Please upload a text-based PDF.")
            st.stop()
        resume_skills = extract_skills(resume_text)
        requirements = extract_requirements(job_description)
        raw_results = evaluate_requirements(resume_skills, requirements)
        weights = {"required": 3, "preferred": 2, "responsibilities": 1, "general": 1, "optional": 0}
        unique = {}
        for r in raw_results:
            key = (tuple(sorted(r["skills"])), r["type"])
            if key not in unique or weights[r["priority"]] > weights[unique[key]["priority"]]:
                unique[key] = r
        results = list(unique.values())
        summary = generate_score_summary(results)
        recommendations = generate_recommendations(results)
        job_skills = sorted({skill for r in results for skill in r["skills"]})
        matched_skills = sorted(set(resume_skills) & set(job_skills))
        missing_skills = sorted({" or ".join(r["skills"]) for r in summary["missing_requirements"]})
        match_score = summary["weighted_score"]

        similarity_percentage = (
            calculate_text_similarity(
                resume_text,
                job_description
            ) * 100
        )

    st.session_state.analysis_data = {
        "fingerprint": fingerprint,
        "resume_text": resume_text,
        "results": results,
        "summary": summary,
        "recommendations": recommendations,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_score": match_score,
        "similarity_percentage": similarity_percentage
    }

    st.session_state.analysis_complete = True



if not st.session_state.analysis_complete:
    st.info('Add your resume and target role to unlock your analysis dashboard.')
    st.stop()
data=st.session_state.analysis_data
if data.get('fingerprint') != fingerprint:
    st.info('Your inputs have changed. Analyze again to refresh the dashboard.')
    st.stop()
results=data['results']; summary=data['summary']; recommendations=data['recommendations']
resume_skills=data['resume_skills']; job_skills=data['job_skills']; matched_skills=data['matched_skills']; missing_skills=data['missing_skills']
match_score=data['match_score']; similarity_percentage=data['similarity_percentage']
scored=[r for r in results if r['priority']!='optional']; met=sum(r['satisfied'] for r in scored)
required=summary['category_scores']['required']; required_pct=required['percentage']
score_display='N/A' if match_score is None else f'{match_score:.0f}%'
readiness='Not assessed' if match_score is None else 'Strong' if match_score>=80 else 'Good' if match_score>=60 else 'Moderate' if match_score>=40 else 'Limited'
strength=f'{len(resume_skills)} detected skills'; concern=f'{len(scored)-met} unmet groups' if scored else 'Not assessed'
readiness_detail=f'{met} of {len(scored)} non-optional requirement groups are satisfied.' if scored else 'No scorable requirements detected.'
strength_detail='These are recognized skill terms, not verified proficiency.'
concern_detail=f'{required["total"]-required["matched"]} required groups are not detected.' if required['total'] else 'No explicitly required groups detected.'
priority_actions=[x for k in ('high_priority','medium_priority','additional_skills') for x in recommendations[k]]
readiness_action='Review the original job description and confirm eligibility separately.'
strength_action='Highlight genuine experience with relevant project examples.'
concern_action=priority_actions[0] if priority_actions else 'Review the role and optional opportunities.'

st.markdown('### Analysis dashboard')
a,b=st.columns([1.1,1.5])
with a:
    angle=(match_score or 0)*3.6
    st.markdown(f'<div class="panel"><div class="eyebrow">Weighted match</div><div class="score-wrap"><div class="ring" style="background:conic-gradient(#4f46e5 {angle}deg,#e6eaf3 0deg)"><div class="ring-inner">{score_display}</div></div><div><h3 style="margin:0">{readiness} alignment</h3><div class="muted">{summary["earned_weight"]} / {summary["total_weight"]} weighted points</div></div></div></div>',unsafe_allow_html=True)
with b:
    x,y,z=st.columns(3)
    with x: metric('Required coverage','N/A' if required_pct is None else f'{required_pct:.0f}% ',f'{required["matched"]}/{required["total"]} groups')
    with y: metric('Requirements met',f'{met}/{len(scored)}','Non-optional groups')
    with z: metric('Text similarity',f'{similarity_percentage:.0f}%','TF-IDF cosine')
    st.caption('Optional skills do not reduce the weighted score. Text similarity is reported separately.')

tabs=st.tabs(['Overview','Requirements','Action plan','Report'])
with tabs[0]:
    l,r=st.columns(2)
    with l: chips('Matched skills',matched_skills,'good','No matching terms detected.')
    with r: chips('Unmet requirement groups',missing_skills,'gap','No unmet non-optional groups detected.')
    st.markdown('#### Coverage by priority')
    for key,label in [('required','Required'),('preferred','Preferred'),('responsibilities','Responsibilities'),('general','General'),('optional','Optional · not scored')]:
        cat=summary['category_scores'][key]
        if cat['total']:
            st.progress(cat['matched']/cat['total'],text=f'{label} — {cat["matched"]}/{cat["total"]}')
    st.markdown('#### Recruiter snapshot')
    x,y,z=st.columns(3)
    with x: metric('Estimated alignment',readiness,'Rule-based assessment')
    with y: metric('Resume skill terms',str(len(resume_skills)),'Detected, not verified')
    with z: metric('Required gaps',str(required['total']-required['matched']) if required['total'] else 'N/A','Review these first')
    st.caption(concern_detail)
with tabs[1]:
    st.markdown('#### Requirement breakdown')
    p,q=st.columns(2)
    with p: priority_filter=st.selectbox('Priority',['All','Required','Preferred','Responsibilities','General','Optional'])
    with q: status_filter=st.selectbox('Status',['All','Matched','Not detected'])
    rows=[]
    for item in results:
        if priority_filter!='All' and item['priority']!=priority_filter.lower(): continue
        if status_filter=='Matched' and not item['satisfied']: continue
        if status_filter=='Not detected' and item['satisfied']: continue
        rows.append({'Requirement':(' or ' if item['type']=='alternative' else ', ').join(item['skills']),'Priority':item['priority'].title(),'Status':'Matched' if item['satisfied'] else 'Optional gap' if item['priority']=='optional' else 'Not detected','Evidence':', '.join(item['matched_skills']) or '—'})
    st.dataframe(pd.DataFrame(rows,columns=['Requirement','Priority','Status','Evidence']),hide_index=True,use_container_width=True)
    st.caption('Alternative groups need only one matching skill. Review the original JD for complex requirements.')
with tabs[2]:
    st.markdown('#### Your improvement plan')
    if not priority_actions: st.success('No unmet non-optional groups detected. Review the original role before applying.')
    for key,label in [('high_priority','01 · Required skills'),('medium_priority','02 · Preferred skills'),('additional_skills','03 · Role responsibilities'),('optional_skills','04 · Optional opportunities'),('strengths','05 · Strengths to highlight')]:
        items=recommendations[key]
        if items:
            with st.expander(label+f' ({len(items)})',expanded=key in ('high_priority','medium_priority','additional_skills')):
                for item in items: st.markdown(f'<div class="action">{html_escape(item)}</div>',unsafe_allow_html=True)
    st.caption('Only add skills to your resume if you can demonstrate them.')
with tabs[3]:
    st.markdown('#### Export your analysis')
    st.write('Save your scores, requirement breakdown and personalized recommendations as a PDF.')
    try:
        pdf_report=build_pdf_report(match_score,similarity_percentage,matched_skills,missing_skills,resume_skills,job_skills,readiness,strength,concern,readiness_detail,readiness_action,strength_detail,strength_action,concern_detail,concern_action,results,recommendations)
        st.download_button('Download PDF report',data=pdf_report,file_name='CareerLens_Analysis_Report.pdf',mime='application/pdf',type='primary')
    except Exception as exc:
        st.error('The report could not be generated. Your analysis is still available.')
        st.caption(str(exc))
st.divider()
st.caption('CareerLens · Resume intelligence made simple · Estimates are not hiring decisions.')
