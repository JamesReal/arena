import streamlit as st
import pandas as pd
import numpy as np
import json, io, uuid
from datetime import datetime

st.set_page_config(page_title="ARENA | Data Integration Lab", page_icon="◈", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'Manrope',sans-serif;}
.stApp {background:#0b1016;color:#e8edf2;}
[data-testid="stSidebar"] {background:#111923;border-right:1px solid #273442;}
h1,h2,h3 {letter-spacing:-.04em;}
.hero {padding:28px 32px;border:1px solid #2b3a49;border-radius:16px;background:linear-gradient(120deg,#142432,#101820 65%,#172a31);margin-bottom:22px;}
.eyebrow {font:11px 'DM Mono';letter-spacing:.16em;color:#56d6b0;text-transform:uppercase;}
.hero h1 {font-size:42px;line-height:1.05;margin:12px 0;color:#f3f7fa;}
.hero p {color:#aab8c4;max-width:850px;font-size:15px;}
.kpi {background:#121c26;border:1px solid #293744;border-radius:12px;padding:16px 18px;}
.kpi .label {font:10px 'DM Mono';letter-spacing:.12em;color:#8da0af;text-transform:uppercase;}
.kpi .value {font-size:29px;font-weight:800;color:#f2f6f9;margin-top:5px;}
.kpi .sub {font-size:11px;color:#58d7b1;margin-top:3px;}
.section {font:11px 'DM Mono';letter-spacing:.16em;color:#56d6b0;text-transform:uppercase;margin:22px 0 8px;}
.panel {background:#111a23;border:1px solid #293744;border-radius:12px;padding:18px;}
.muted {color:#95a5b2;font-size:13px;}
.code {font:12px 'DM Mono';color:#9de4ce;background:#0a1219;padding:14px;border-radius:9px;white-space:pre-wrap;}
div[data-testid="stMetric"] {background:#121c26;border:1px solid #293744;padding:12px;border-radius:10px;}
.stButton>button {border-radius:8px;border:1px solid #3a8c7b;background:#174c45;color:#effffb;font-weight:700;}
/* LIGHT MODE OVERRIDES */
:root { color-scheme: light; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background:#f5f7fa !important; color:#17212b !important; }
[data-testid="stSidebar"] { background:#ffffff !important; border-right:1px solid #dce3e9 !important; }
[data-testid="stSidebar"] * { color:#263746; }
.block-container { color:#17212b; }
h1,h2,h3,h4,p,li,label { color:#17212b; }
.hero { background:linear-gradient(120deg,#e7f1f3,#f7fafb 65%,#e8f4ef) !important; border:1px solid #d5e1e5 !important; }
.hero h1 { color:#14232d !important; }
.hero p { color:#526574 !important; }
.eyebrow,.section { color:#087e68 !important; }
.kpi,.panel,div[data-testid="stMetric"] { background:#ffffff !important; border:1px solid #dce4ea !important; }
.kpi .label { color:#637786 !important; }
.kpi .value { color:#172b38 !important; }
.kpi .sub { color:#087e68 !important; }
.muted { color:#627482 !important; }
.code { color:#145b4d !important; background:#edf4f2 !important; }
.stButton>button { background:#087e68 !important; color:#ffffff !important; border:1px solid #087e68 !important; }
.stButton>button:hover { background:#066653 !important; color:#ffffff !important; }
[data-testid="stDataFrame"], [data-testid="stTable"] { background:#ffffff; }
[data-testid="stMarkdownContainer"] code { background:#edf2f5; color:#175b4e; }
</style>
""", unsafe_allow_html=True)

def seed_data():
    parts=pd.DataFrame([
      ["ASM-1000","Control Module Assembly","Assembly","Rev C","Released","ELEC-100","2","EA"],
      ["PCB-2100","Main Controller PCB","Electronic","Rev B","Released","IC-440","1","EA"],
      ["IC-440","Microcontroller 32-bit","Component","Rev A","Released","SUP-018","1","EA"],
      ["HSG-310","Aluminum Enclosure","Mechanical","Rev A","In Review","SUP-022","1","EA"],
      ["CBL-090","Power Harness","Component","Rev D","Released","SUP-031","1","EA"],
      ["SCR-008","M3x8 Fastener","Hardware","Rev A","Released","SUP-014","4","EA"],
      ["SEN-710","Temperature Sensor","Component","Rev B","Obsolete","SUP-044","1","EA"],
      ["ASM-1010","Display Assembly","Assembly","Rev A","Released","ELEC-120","1","EA"],
      ["PCB-2110","Display Driver PCB","Electronic","Rev A","Released","IC-440","1","EA"],
      ["HSG-311","Display Bezel","Mechanical","Rev A","Released","SUP-022","1","EA"],
    ],columns=["part_number","description","part_type","revision","lifecycle_state","supplier_id","quantity","uom"])
    # Deliberate source-system defects for realistic migration work
    parts.loc[3,"part_number"]=" hsg-310 "
    parts.loc[6,"revision"]="A"
    parts.loc[8,"supplier_id"]="SUP-999"
    parts.loc[9,"description"]=""
    bom=pd.DataFrame([
      ["ASM-1000","PCB-2100",1,"EA"],["ASM-1000","HSG-310",1,"EA"],["ASM-1000","CBL-090",1,"EA"],
      ["ASM-1000","SCR-008",4,"EA"],["PCB-2100","IC-440",1,"EA"],["ASM-1010","PCB-2110",1,"EA"],
      ["ASM-1010","HSG-311",1,"EA"],["PCB-2110","IC-440",1,"EA"],["ASM-1010","SEN-710",1,"EA"]
    ],columns=["parent_part","child_part","quantity","uom"])
    suppliers=pd.DataFrame([
      ["SUP-014","Precision Fasteners","US","Approved"],["SUP-018","Silicon Source","US","Approved"],
      ["SUP-022","MetalForm Industries","MX","Approved"],["SUP-031","CableWorks","US","Conditional"],
      ["SUP-044","ThermalSense","DE","Blocked"]
    ],columns=["supplier_id","supplier_name","country","quality_status"])
    return parts,bom,suppliers

if "parts" not in st.session_state:
    st.session_state.parts,st.session_state.bom,st.session_state.suppliers=seed_data()
if "migration_log" not in st.session_state: st.session_state.migration_log=[]

parts=st.session_state.parts.copy()
bom=st.session_state.bom.copy()
suppliers=st.session_state.suppliers.copy()

with st.sidebar:
    st.markdown("## ◈ ARENA LAB")
    st.caption("IMPLEMENTATION WORKSPACE  /  DEMO 01")
    page=st.radio("WORKSTREAM",["Command Center","Data Mapping","Data Quality","BOM Integrity","API Workbench","Migration Run","Implementation Notes"])
    st.divider()
    st.markdown("**CUSTOMER ENVIRONMENT**")
    st.caption("NORTHSTAR ELECTRONICS")
    st.caption("Source: Legacy ERP / PLM")
    st.caption("Target: Arena PLM (simulated)")
    st.divider()
    st.caption("SYNTHETIC DATA · NO LIVE SYSTEM CONNECTION")

st.markdown('<div class="hero"><div class="eyebrow">PTC ARENA · TECHNICAL SOLUTIONS DEMO</div><h1>Manufacturing data.<br>Migration-ready.</h1><p>A hands-on implementation lab demonstrating source-to-target mapping, data cleansing, relationship validation, API contract design, and controlled migration for a fictional electronics manufacturer.</p></div>',unsafe_allow_html=True)

def kpi(label,value,sub):
    st.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div><div class="sub">{sub}</div></div>',unsafe_allow_html=True)

if page=="Command Center":
    st.markdown('<div class="section">01 / Implementation overview</div>',unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    with c1:kpi("PART RECORDS",len(parts),"Source extract loaded")
    with c2:kpi("BOM RELATIONSHIPS",len(bom),"Multi-level structure")
    with c3:kpi("SUPPLIERS",len(suppliers),"Reference entities")
    with c4:kpi("MIGRATION RUNS",len(st.session_state.migration_log),"Session history")
    st.subheader("Implementation status")
    stages=[("Extract","Complete","Source files received"),("Profile","Complete","Schema and anomaly review"),("Transform","In progress","Normalize identifiers and lifecycle values"),("Validate","Pending","Resolve referential integrity exceptions"),("Load","Pending","Controlled target import")]
    for name,status,desc in stages:
        a,b,c=st.columns([1,1,4])
        a.markdown(f"**{name}**")
        b.markdown("🟢 "+status if status=="Complete" else "🟡 "+status if status=="In progress" else "⚪ "+status)
        c.markdown(f'<span class="muted">{desc}</span>',unsafe_allow_html=True)
    st.markdown('<div class="section">Data landscape</div>',unsafe_allow_html=True)
    left,right=st.columns(2)
    with left:
        st.markdown("**Source entities**")
        st.dataframe(pd.DataFrame({"Entity":["Part master","Bill of materials","Supplier master","Change records","Quality records"],"Rows":[len(parts),len(bom),len(suppliers),24,18],"Source":["Legacy ERP","Legacy PLM","ERP","Spreadsheet","QMS export"]}),hide_index=True,use_container_width=True)
    with right:
        st.markdown("**Integration sequence**")
        st.markdown('<div class="code">LEGACY ERP / PLM\n      ↓ extract\nSTAGING + PROFILING\n      ↓ map / transform\nVALIDATION GATE\n      ↓ approved records\nARENA PLM API (SIMULATED)\n      ↓\nIMPORT AUDIT + EXCEPTIONS</div>',unsafe_allow_html=True)
    st.info("Demo objective: demonstrate the implementation method and engineering judgement—not claim a live connection to Arena.")

elif page=="Data Mapping":
    st.markdown('<div class="section">02 / Source-to-target mapping</div>',unsafe_allow_html=True)
    st.write("Configure how the legacy part-master fields map into a normalized Arena-style target contract.")
    mapping=pd.DataFrame([
      ["part_number","number","Trim whitespace; uppercase","Required"],
      ["description","name","Trim; reject blank","Required"],
      ["part_type","type","Map to target enumeration","Required"],
      ["revision","revision","Normalize to A/B/C format","Required"],
      ["lifecycle_state","lifecycle","Map legacy state to target state","Required"],
      ["supplier_id","preferredSupplier.number","Resolve supplier reference","Optional"],
      ["quantity","defaultBOMQuantity","Numeric conversion","Optional"],
      ["uom","unitOfMeasure","Normalize EA / M / KG","Required"],
    ],columns=["Source field","Target field","Transformation rule","Requirement"])
    edited=st.data_editor(mapping,use_container_width=True,hide_index=True,disabled=["Source field"])
    st.session_state.mapping=edited
    st.markdown("**Target contract preview**")
    st.code(json.dumps({"number":"PCB-2100","name":"Main Controller PCB","type":"Electronic","revision":"B","lifecycle":"Released","preferredSupplier":{"number":"SUP-018"},"unitOfMeasure":"EA"},indent=2),language="json")
    st.download_button("Download mapping specification",edited.to_csv(index=False),"arena_field_mapping.csv","text/csv")

elif page=="Data Quality":
    st.markdown('<div class="section">03 / Data profiling & remediation</div>',unsafe_allow_html=True)
    st.write("Inspect the incoming extract, identify defects, and apply repeatable cleansing rules.")
    raw=st.file_uploader("Optional: upload a replacement part-master CSV",type=["csv"])
    if raw is not None:
        try:
            st.session_state.parts=pd.read_csv(raw); parts=st.session_state.parts.copy()
            st.success(f"Loaded {len(parts)} records from uploaded CSV.")
        except Exception as e: st.error(f"Could not read CSV: {e}")
    st.markdown("**Source extract (includes intentional anomalies)**")
    st.dataframe(parts,use_container_width=True,hide_index=True)
    p=parts.copy()
    required=[c for c in ["part_number","description","revision","lifecycle_state"] if c in p.columns]
    missing=int(p[required].isna().sum().sum()) if required else 0
    dup=int(p["part_number"].astype(str).str.strip().str.upper().duplicated().sum()) if "part_number" in p else 0
    whitespace=int(p["part_number"].astype(str).ne(p["part_number"].astype(str).str.strip()).sum()) if "part_number" in p else 0
    q1,q2,q3=st.columns(3)
    with q1:st.metric("Missing required values",missing)
    with q2:st.metric("Duplicate identifiers",dup)
    with q3:st.metric("Whitespace anomalies",whitespace)
    if st.button("Run standard cleansing pipeline"):
        cleaned=p.copy()
        if "part_number" in cleaned: cleaned["part_number"]=cleaned["part_number"].astype(str).str.strip().str.upper()
        if "description" in cleaned: cleaned["description"]=cleaned["description"].fillna("").astype(str).str.strip()
        if "revision" in cleaned: cleaned["revision"]=cleaned["revision"].astype(str).str.strip().str.upper()
        if "lifecycle_state" in cleaned: cleaned["lifecycle_state"]=cleaned["lifecycle_state"].replace({"In Review":"Under Review","Obsolete":"Obsolete"})
        st.session_state.cleaned=cleaned
        st.success("Transformation applied. Review exceptions before migration.")
    if "cleaned" in st.session_state:
        st.markdown("**Transformed dataset**")
        st.dataframe(st.session_state.cleaned,use_container_width=True,hide_index=True)
        st.download_button("Export cleansed records",st.session_state.cleaned.to_csv(index=False),"parts_cleaned.csv","text/csv")
    st.caption("Production note: cleansing is deterministic and should be version-controlled, repeatable, and auditable.")

elif page=="BOM Integrity":
    st.markdown('<div class="section">04 / Product structure validation</div>',unsafe_allow_html=True)
    st.write("A part master can be clean while its product structure is still broken. Validate parent-child references and supplier dependencies.")
    st.markdown("**Bill of materials extract**")
    st.dataframe(bom,use_container_width=True,hide_index=True)
    ids=set(parts.get("part_number",pd.Series(dtype=str)).astype(str).str.strip().str.upper())
    ids.update(st.session_state.get("cleaned",pd.DataFrame()).get("part_number",pd.Series(dtype=str)).astype(str).str.strip().str.upper())
    b=bom.copy()
    b["parent_norm"]=b.parent_part.astype(str).str.strip().str.upper()
    b["child_norm"]=b.child_part.astype(str).str.strip().str.upper()
    b["parent_exists"]=b.parent_norm.isin(ids)
    b["child_exists"]=b.child_norm.isin(ids)
    b["status"]=np.where(b.parent_exists & b.child_exists,"PASS","BROKEN REFERENCE")
    st.markdown("**Relationship validation**")
    st.dataframe(b[["parent_part","child_part","quantity","uom","parent_exists","child_exists","status"]],use_container_width=True,hide_index=True)
    invalid=b[b.status!="PASS"]
    if len(invalid):st.warning(f"{len(invalid)} BOM relationship(s) need review.")
    else:st.success("All BOM references resolve.")
    st.markdown("**Supplier reference validation**")
    if "supplier_id" in parts:
        supids=set(suppliers.supplier_id.astype(str))
        sp=parts[["part_number","supplier_id"]].copy()
        sp["supplier_exists"]=sp.supplier_id.astype(str).isin(supids)
        sp=sp.merge(suppliers[["supplier_id","quality_status"]],on="supplier_id",how="left")
        sp["status"]=np.where(~sp.supplier_exists,"UNKNOWN SUPPLIER",np.where(sp.quality_status.eq("Blocked"),"BLOCKED SUPPLIER","PASS"))
        st.dataframe(sp,use_container_width=True,hide_index=True)

elif page=="API Workbench":
    st.markdown('<div class="section">05 / API contract workbench</div>',unsafe_allow_html=True)
    st.write("Explore a representative REST payload, inspect the transformation output, and simulate an API response. This is a local mock—not a live Arena endpoint.")
    idx=st.selectbox("Select source part",range(len(parts)),format_func=lambda i:str(parts.iloc[i].get("part_number","record")))
    row=parts.iloc[idx].to_dict()
    def clean(v):
        return str(v).strip().upper() if v is not None else ""
    payload={"number":clean(row.get("part_number")),"name":str(row.get("description","")).strip(),"type":row.get("part_type"),"revision":clean(row.get("revision")),"lifecycle":row.get("lifecycle_state"),"preferredSupplier":{"number":clean(row.get("supplier_id"))},"unitOfMeasure":row.get("uom","EA")}
    st.markdown("**Outbound JSON payload**")
    st.code(json.dumps(payload,indent=2,default=str),language="json")
    if st.button("Simulate POST /parts"):
        valid=bool(payload["number"] and payload["name"])
        response={"http_status":201 if valid else 422,"result":"created" if valid else "validation_error","id":"part_"+uuid.uuid4().hex[:10] if valid else None,"message":"Part accepted by simulated target" if valid else "Required field missing: number or name","correlation_id":"req_"+uuid.uuid4().hex[:12]}
        st.session_state.api_response=response
    if "api_response" in st.session_state:st.code(json.dumps(st.session_state.api_response,indent=2),language="json")
    st.caption("A production implementation would add OAuth/token handling, pagination, retries, rate-limit handling, idempotency, logging, and customer-specific API contract verification.")

elif page=="Migration Run":
    st.markdown('<div class="section">06 / Controlled migration execution</div>',unsafe_allow_html=True)
    st.write("Run a staged migration simulation with pre-flight checks, record-level outcomes, and an audit trail.")
    dataset=st.session_state.get("cleaned",parts).copy()
    st.metric("Records queued",len(dataset))
    if st.button("Execute migration simulation"):
        results=[]
        for _,r in dataset.iterrows():
            number=str(r.get("part_number","")).strip().upper()
            name=str(r.get("description","")).strip()
            status="CREATED" if number and name else "REJECTED"
            results.append({"part_number":number,"target_status":status,"detail":"Accepted by simulated target" if status=="CREATED" else "Missing required number or description"})
        res=pd.DataFrame(results)
        run={"run_id":"MIG-"+datetime.now().strftime("%Y%m%d-%H%M%S"),"created":int((res.target_status=="CREATED").sum()),"rejected":int((res.target_status=="REJECTED").sum()),"timestamp":datetime.now().isoformat(timespec="seconds")}
        st.session_state.migration_log.append(run);st.session_state.last_results=res
    if "last_results" in st.session_state:
        res=st.session_state.last_results
        a,b=st.columns(2);a.metric("Accepted",int((res.target_status=="CREATED").sum()));b.metric("Rejected",int((res.target_status=="REJECTED").sum()))
        st.dataframe(res,use_container_width=True,hide_index=True)
        st.download_button("Download migration results",res.to_csv(index=False),"migration_results.csv","text/csv")
    if st.session_state.migration_log:
        st.markdown("**Run history**");st.dataframe(pd.DataFrame(st.session_state.migration_log),use_container_width=True,hide_index=True)

else:
    st.markdown('<div class="section">07 / Implementation playbook</div>',unsafe_allow_html=True)
    st.subheader("How I would deliver this for a real customer")
    notes=[
      ("01 · Discover","Confirm business objects, source systems, data owners, volumes, lifecycle semantics, target configuration, API access, and acceptance criteria."),
      ("02 · Profile","Sample and profile extracts; quantify nulls, duplicates, invalid enumerations, orphan references, and inconsistent identifiers."),
      ("03 · Map","Create a source-to-target mapping specification with transformation rules, defaults, mandatory fields, and customer sign-off."),
      ("04 · Transform & validate","Build repeatable ETL, preserve source identifiers, validate relationships and business rules, and produce exception files."),
      ("05 · Pilot","Load a representative subset into a non-production environment; reconcile counts, fields, relationships, and user workflows."),
      ("06 · Cut over","Execute approved migration batches with checkpoints, retry strategy, audit logs, reconciliation, and rollback plan."),
      ("07 · Handover","Deliver mapping documentation, runbook, exception register, API guidance, and customer knowledge transfer.")
    ]
    for title,desc in notes:
        with st.expander(title,expanded=True):st.write(desc)
    st.markdown("**Project estimation example**")
    st.dataframe(pd.DataFrame([
      ["Discovery & source profiling",8,"1.0 day"],["Mapping & transformation design",12,"1.5 days"],
      ["ETL build & cleansing",24,"3.0 days"],["Validation & exception resolution",16,"2.0 days"],
      ["Pilot, reconciliation & handover",16,"2.0 days"]
    ],columns=["Work package","Estimated hours","Elapsed effort"]),hide_index=True,use_container_width=True)
    st.caption("Illustrative estimate only; actual LOE depends on source quality, object count, volume, custom fields, API limits, and customer readiness.")

st.divider()
st.caption("ARENA DATA INTEGRATION LAB  /  PORTFOLIO DEMONSTRATION  /  SYNTHETIC CUSTOMER DATA")
