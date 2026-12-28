# -*- coding: utf-8 -*-
"""MISBAR — تطبيق مستقل للنشر على Render."""

import logging
import re
import hmac
import json
import os
import threading
from pathlib import Path
from datetime import datetime, timezone

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(
    title="MISBAR",
    description="منصة مسبار لتحليل العلامات التجارية"
)

HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>مسبار | MISBAR</title>

<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');

:root {
    --navy: #14243A;
    --navy-light: #1E3551;
    --teal: #16B8A6;
    --teal-light: #E5F7F4;
    --bg: #F4F7FA;
    --white: #FFFFFF;
    --text: #25364A;
    --muted: #8290A1;
    --border: #E8EDF2;
}

* { box-sizing: border-box; }

body {
    margin: 0;
    font-family: 'IBM Plex Sans Arabic', sans-serif;
    background: var(--bg);
    color: var(--text);
}

.layout {
    display: flex;
    min-height: 100vh;
}

.sidebar {
    width: 260px;
    background: var(--navy);
    color: white;
    padding: 28px 18px;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 4px 12px 34px;
}

.logo {
    width: 43px;
    height: 43px;
    border-radius: 13px;
    background: var(--teal);
    display: grid;
    place-items: center;
    font-size: 23px;
    font-weight: 700;
}

.brand-name {
    font-size: 23px;
    font-weight: 700;
    letter-spacing: 1px;
}

.brand-sub {
    font-size: 11px;
    color: #A9B9C9;
}

.menu-title {
    color: #8FA3B8;
    font-size: 11px;
    padding: 10px 14px;
    margin-top: 8px;
}

.nav-link {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 13px 14px;
    margin: 3px 0;
    border-radius: 9px;
    color: #C4D0DC;
    text-decoration: none;
    font-size: 14px;
    transition: .2s;
}

.nav-link:hover, .nav-link.active {
    background: var(--navy-light);
    color: white;
}

.nav-link.active {
    border-right: 3px solid var(--teal);
}

.nav-icon {
    font-size: 18px;
    width: 22px;
    text-align: center;
}

.sidebar-footer {
    margin-top: auto;
    padding: 15px;
    background: #1B3049;
    border-radius: 10px;
    font-size: 12px;
    color: #B8C7D6;
}

.main {
    flex: 1;
    min-width: 0;
}

.topbar {
    height: 76px;
    background: white;
    border-bottom: 1px solid var(--border);
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 38px;
}

.page-title {
    font-size: 17px;
    font-weight: 600;
}

.top-user {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 13px;
    color: var(--muted);
}

.avatar {
    width: 37px;
    height: 37px;
    border-radius: 50%;
    background: var(--teal-light);
    color: #078D80;
    display: grid;
    place-items: center;
    font-weight: 700;
}

.content {
    max-width: 1450px;
    margin: auto;
    padding: 34px 38px;
}

.welcome {
    background: linear-gradient(115deg, #14243A, #244B62);
    border-radius: 16px;
    padding: 32px 36px;
    color: white;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 20px;
    position: relative;
    overflow: hidden;
}

.welcome:after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 50%;
    left: 60px;
    top: -110px;
}

.welcome h1 {
    margin: 0 0 9px;
    font-size: 25px;
}

.welcome p {
    margin: 0;
    color: #C5D5E2;
    font-size: 14px;
}

.welcome-tag {
    background: rgba(22,184,166,.16);
    color: #6BE0D0;
    padding: 9px 15px;
    border-radius: 8px;
    font-size: 12px;
    white-space: nowrap;
}

.section-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin: 32px 0 17px;
}

.section-heading h2 {
    font-size: 17px;
    margin: 0;
}

.section-heading span {
    font-size: 12px;
    color: var(--muted);
}

.stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 17px;
}

.stat-card, .stage-card, .agent-panel {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
}

.stat-card {
    padding: 21px;
}

.stat-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: var(--muted);
    font-size: 13px;
}

.stat-icon {
    width: 39px;
    height: 39px;
    display: grid;
    place-items: center;
    border-radius: 10px;
    background: var(--teal-light);
    font-size: 19px;
}

.stat-number {
    font-size: 25px;
    font-weight: 700;
    margin-top: 15px;
    color: var(--navy);
}

.stat-note {
    color: var(--muted);
    font-size: 11px;
    margin-top: 3px;
}

.stages {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 17px;
}

.stage-card {
    padding: 22px;
    transition: .2s;
}

.stage-card:hover {
    border-color: #9ADDD5;
    transform: translateY(-2px);
}

.stage-number {
    color: var(--teal);
    font-size: 12px;
    font-weight: 700;
}

.stage-icon {
    font-size: 26px;
    margin: 17px 0 10px;
}

.stage-card h3 {
    font-size: 15px;
    margin: 0 0 8px;
}

.stage-card p {
    color: var(--muted);
    font-size: 12px;
    line-height: 1.8;
    min-height: 43px;
    margin: 0 0 17px;
}

.stage-link {
    color: #0A9B8C;
    font-size: 12px;
    text-decoration: none;
    font-weight: 600;
}

.agent-panel {
    padding: 22px;
}

.agent-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 15px 0;
    border-bottom: 1px solid var(--border);
    gap: 12px;
}

.agent-row:last-child { border: 0; }

.agent-info strong {
    display: block;
    font-size: 13px;
}

.agent-info small {
    color: var(--muted);
    font-size: 11px;
}

.status {
    padding: 5px 10px;
    border-radius: 20px;
    font-size: 10px;
    white-space: nowrap;
}

.status-approved {
    background: #E5F7F0;
    color: #16865C;
}

.status-initial {
    background: #FFF4DF;
    color: #B47A16;
}

.status-review {
    background: #EDF1F6;
    color: #66778A;
}

.footer {
    text-align: center;
    padding: 30px 0 10px;
    color: #A0AAB5;
    font-size: 11px;
}

.placeholder {
    display: none;
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 35px;
    min-height: 220px;
}

.placeholder h2 { margin-top: 0; }

@media(max-width: 900px) {
    .sidebar { width: 210px; }
    .stats, .stages { grid-template-columns: 1fr 1fr; }
    .content { padding: 25px 20px; }
    .topbar { padding: 0 20px; }
}

@media(max-width: 620px) {
    .sidebar { width: 66px; padding: 20px 8px; }
    .brand { padding: 0 3px 30px; }
    .brand-name, .brand-sub, .nav-text, .menu-title, .sidebar-footer {
        display: none;
    }
    .nav-link { justify-content: center; padding: 13px 5px; }
    .stats, .stages { grid-template-columns: 1fr; }
    .welcome { padding: 25px 20px; }
    .welcome-tag { display: none; }
    .content { padding: 20px 13px; }
}
</style>
</head>

<body>
<div class="layout">

<aside class="sidebar">
    <div class="brand">
        <div class="logo">م</div>
        <div>
            <div class="brand-name">MISBAR</div>
            <div class="brand-sub">منصة ذكاء العلامات التجارية</div>
        </div>
    </div>

    <div class="menu-title">القائمة الرئيسية</div>

    <a href="#dashboard" class="nav-link active" onclick="navigate(event,'dashboard','لوحة التحكم')">
        <span class="nav-icon">▦</span><span class="nav-text">لوحة التحكم</span>
    </a>
    <a href="#brand" class="nav-link" onclick="navigate(event,'brand','بيانات العلامة التجارية')">
        <span class="nav-icon">◇</span><span class="nav-text">بيانات العلامة</span>
    </a>
    <a href="#knowledge" class="nav-link" onclick="navigate(event,'knowledge','قاعدة المعرفة')">
        <span class="nav-icon">▤</span><span class="nav-text">قاعدة المعرفة</span>
    </a>
    <a href="#reports" class="nav-link" onclick="navigate(event,'reports','التقارير والتحليلات')">
        <span class="nav-icon">▥</span><span class="nav-text">التقارير والتحليلات</span>
    </a>

    <div class="menu-title">النظام</div>
    <a href="#agents" class="nav-link" onclick="navigate(event,'agents','وكلاء الذكاء الاصطناعي')">
        <span class="nav-icon">✧</span><span class="nav-text">وكلاء الذكاء الاصطناعي</span>
    </a>

    <div class="sidebar-footer">
        <div>منصة مسبار</div>
        <div style="margin-top:5px;color:#6BE0D0">النسخة التجريبية</div>
    </div>
</aside>

<main class="main">
    <header class="topbar">
        <div class="page-title" id="pageTitle">لوحة التحكم</div>
        <div class="top-user">
            <span>مساحة العمل التجريبية</span>
            <div class="avatar">م</div>
        </div>
    </header>

    <div class="content">

        <section id="dashboard">
            <div class="welcome">
                <div>
                    <h1>مرحباً بك في مسبار</h1>
                    <p>منصة ذكية لفهم العلامات التجارية وتحليلها واستخلاص فرص تطويرها.</p>
                </div>
                <div class="welcome-tag">منظومة ذكاء اصطناعي متعددة الوكلاء</div>
            </div>

            <div class="section-heading">
                <h2>نظرة عامة</h2>
                <span>مساحة العمل الحالية</span>
            </div>

            <div class="stats">
                <div class="stat-card">
                    <div class="stat-top">
                        <span>مراحل العمل الرئيسية</span>
                        <div class="stat-icon">◈</div>
                    </div>
                    <div class="stat-number">03</div>
                    <div class="stat-note">من إدخال البيانات إلى التقارير</div>
                </div>

                <div class="stat-card">
                    <div class="stat-top">
                        <span>وكلاء التقارير المنفذة</span>
                        <div class="stat-icon">✧</div>
                    </div>
                    <div class="stat-number">02</div>
                    <div class="stat-note">Overview وAnalysis</div>
                </div>

                <div class="stat-card">
                    <div class="stat-top">
                        <span>حالة المنظومة</span>
                        <div class="stat-icon">⌁</div>
                    </div>
                    <div class="stat-number" style="font-size:20px">تجريبية</div>
                    <div class="stat-note">قيد ربط الواجهات بمسار التشغيل</div>
                </div>
            </div>

            <div class="section-heading">
                <h2>مراحل العمل</h2>
                <span>رحلة تحليل العلامة التجارية</span>
            </div>

            <div class="stages">
                <div class="stage-card">
                    <div class="stage-number">المرحلة 01</div>
                    <div class="stage-icon">▧</div>
                    <h3>بيانات العلامة التجارية</h3>
                    <p>إدخال المعلومات الأساسية للعلامة وإرفاق الملفات والمصادر ذات الصلة.</p>
                    <a class="stage-link" href="#brand" onclick="navigate(event,'brand','بيانات العلامة التجارية')">الانتقال إلى المرحلة ←</a>
                </div>

                <div class="stage-card">
                    <div class="stage-number">المرحلة 02</div>
                    <div class="stage-icon">▤</div>
                    <h3>قاعدة المعرفة المركزية</h3>
                    <p>استعراض المعرفة المستخرجة ونتائج الفحص، ثم مراجعتها وتعديلها واعتمادها.</p>
                    <a class="stage-link" href="#knowledge" onclick="navigate(event,'knowledge','قاعدة المعرفة')">الانتقال إلى المرحلة ←</a>
                </div>

                <div class="stage-card">
                    <div class="stage-number">المرحلة 03</div>
                    <div class="stage-icon">▥</div>
                    <h3>التقارير والتحليلات</h3>
                    <p>إنشاء تقارير العلامة التجارية وعرض نتائج وكلاء التحليل المعتمدين للتجربة.</p>
                    <a class="stage-link" href="#reports" onclick="navigate(event,'reports','التقارير والتحليلات')">الانتقال إلى المرحلة ←</a>
                </div>
            </div>

            <div class="section-heading">
                <h2>وكلاء الذكاء الاصطناعي</h2>
                <span>حالة البناء والاعتماد الحالية</span>
            </div>

            <div class="agent-panel">
                <div class="agent-row">
                    <div class="agent-info">
                        <strong>Brand Knowledge Agent</strong>
                        <small>استخراج وبناء المعرفة المركزية</small>
                    </div>
                    <span class="status status-review">قيد التكامل التجريبي</span>
                </div>

                <div class="agent-row">
                    <div class="agent-info">
                        <strong>Knowledge Completeness & Quality Agent</strong>
                        <small>فحص الجودة وإنتاج ملاحظات التدقيق</small>
                    </div>
                    <span class="status status-initial">قيد التحسين</span>
                </div>

                <div class="agent-row">
                    <div class="agent-info">
                        <strong>Brand Overview Agent</strong>
                        <small>إعداد النظرة العامة للعلامة</small>
                    </div>
                    <span class="status status-approved">معتمد نهائياً</span>
                </div>

                <div class="agent-row">
                    <div class="agent-info">
                        <strong>Brand Analysis Agent</strong>
                        <small>تحليل العلامة وتقييم عناصرها</small>
                    </div>
                    <span class="status status-initial">معتمد مبدئياً</span>
                </div>
            </div>
        </section>

        <section id="brand" class="placeholder">
            <h2>بيانات العلامة التجارية</h2>
            <p>ستُبنى هنا واجهة إدخال بيانات العلامة ورفع الملفات.</p>
        </section>

        <section id="knowledge" class="placeholder">
            <h2>قاعدة المعرفة المركزية</h2>
            <p>ستُبنى هنا واجهة مراجعة المعرفة وتعديلها واعتمادها.</p>
        </section>

        <section id="reports" class="placeholder">
            <h2>التقارير والتحليلات</h2>
            <p>ستُبنى هنا واجهة تشغيل وعرض تقريري Brand Overview وBrand Analysis.</p>
        </section>

        <section id="agents" class="placeholder">
            <h2>وكلاء الذكاء الاصطناعي</h2>
            <p>ستُعرض هنا حالة الوكلاء ونتائج تشغيلهم.</p>
        </section>

        <div class="footer">
            MISBAR © 2026 — منصة ذكاء العلامات التجارية
        </div>
    </div>
</main>
</div>

<script>
function navigate(event, sectionId, title) {
    event.preventDefault();

    document.querySelectorAll('.nav-link').forEach(link => {
        link.classList.remove('active');
    });

    const target = document.getElementById(sectionId);
    if (!target) return;

    if (sectionId === 'dashboard') {
        document.querySelectorAll('.placeholder').forEach(section => {
            section.style.display = 'none';
        });
        document.getElementById('dashboard').style.display = 'block';
    } else {
        document.getElementById('dashboard').style.display = 'none';
        document.querySelectorAll('.placeholder').forEach(section => {
            section.style.display = 'none';
        });
        target.style.display = 'block';
    }

    event.currentTarget.classList.add('active');
    document.getElementById('pageTitle').textContent = title;
}
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE


@app.get("/health")
async def health():
    return {"status": "ok", "application": "MISBAR"}


# MISBAR — التكامل الموحد للواجهة والوكلاء
# ربط الوكلاء الفعليين بواجهة FastAPI الحالية.
# لا تعدّل ملفات المشروع الأصلية.
# ============================================================

import json
import os
import re
import hmac
import threading
import logging

from pathlib import Path
from datetime import datetime, timezone

from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse


# ------------------------------------------------------------
# 1. التحقق من بيئة التشغيل والمسارات الأساسية
# ------------------------------------------------------------

if not isinstance(HTML_PAGE, str):
    raise TypeError("HTML_PAGE يجب أن يكون نصاً.")

if "_MISBAR_BASE_HTML_PAGE" not in globals():
    _MISBAR_BASE_HTML_PAGE = HTML_PAGE

base_page = _MISBAR_BASE_HTML_PAGE

BASE_DIR = Path(__file__).resolve().parent
MISBAR_DIR = BASE_DIR / "MISBAR"
DEMO_DIR = BASE_DIR / "demo_data" / "AFAQ"
PROJECT_ROOT = str(BASE_DIR)

if not MISBAR_DIR.is_dir():
    raise FileNotFoundError(
        f"مجلد MISBAR غير موجود: {MISBAR_DIR}"
    )

if not DEMO_DIR.is_dir():
    raise FileNotFoundError(
        f"بيانات أفق غير موجودة: {DEMO_DIR}"
    )

import sys

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ------------------------------------------------------------
# 2. تحميل بيانات أفق وتعليمات الوكلاء
# ------------------------------------------------------------

DEMO_FILES = {
    "brand_data": DEMO_DIR / "brand_data.json",
    "test_input": DEMO_DIR / "test_input.txt",
    "source_context": DEMO_DIR / "source_context.txt",
    "brand_profile": DEMO_DIR / "documents" / "brand_profile.txt",
    "internal_report": DEMO_DIR / "documents" / "internal_report.txt",
}

PROMPT_FILES = {
    "brand_knowledge": MISBAR_DIR / "prompts/brand_knowledge/system_prompt.md",
    "knowledge_quality": MISBAR_DIR / "prompts/knowledge_quality/system_prompt.md",
    "brand_overview": MISBAR_DIR / "prompts/brand_overview/system_prompt.md",
    "brand_analysis": MISBAR_DIR / "prompts/brand_analysis/system_prompt.md",
}

for name, path in {**DEMO_FILES, **PROMPT_FILES}.items():
    if not path.is_file():
        raise FileNotFoundError(
            f"الملف المطلوب غير موجود ({name}): {path}"
        )

brand_data = json.loads(
    DEMO_FILES["brand_data"].read_text(encoding="utf-8")
)

if brand_data.get("brand_id") != "AFAQ-DEMO-001":
    raise ValueError(
        "بيانات العلامة لا تطابق سيناريو أفق التجريبي."
    )

PROMPTS = {
    name: path.read_text(encoding="utf-8")
    for name, path in PROMPT_FILES.items()
}

DEMO_CONTENT = {
    name: path.read_text(encoding="utf-8")
    for name, path in DEMO_FILES.items()
}


# ------------------------------------------------------------
# 3. استيراد الوكلاء ودوال المشروع الأصلية
# ------------------------------------------------------------

from MISBAR.agents.brand_knowledge.agent import (
    create_brand_knowledge_agent,
)

from MISBAR.agents.knowledge_quality.agent import (
    create_knowledge_quality_agent,
)

from MISBAR.agents.brand_overview.agent import (
    create_brand_overview_agent,
    prepare_confirmed_knowledge,
)

from MISBAR.agents.brand_analysis.agent import (
    create_brand_analysis_agent,
)

from MISBAR.system.rules.knowledge_rules import (
    process_brand_knowledge_output,
)

from MISBAR.system.configurations.model_config import create_llm


# ------------------------------------------------------------
# 4. حالة التشغيل وإدارة الوصول
# ------------------------------------------------------------

if "MISBAR_DEMO_STATE" not in globals():
    MISBAR_DEMO_STATE = {
        "brand_id": "AFAQ-DEMO-001",
        "brand_name": brand_data.get("brand_name", "أفق"),
        "stage": "ready",
        "knowledge_data": None,
        "validation_results": None,
        "evidence_warnings": [],
        "quality_output": None,
        "reports": {},
        "errors": [],
        "updated_at": None,
    }

MISBAR_DEMO_STATE.setdefault("brand_id", "AFAQ-DEMO-001")
MISBAR_DEMO_STATE.setdefault(
    "brand_name", brand_data.get("brand_name", "أفق")
)
MISBAR_DEMO_STATE.setdefault("stage", "ready")
MISBAR_DEMO_STATE.setdefault("knowledge_data", None)
MISBAR_DEMO_STATE.setdefault("validation_results", None)
MISBAR_DEMO_STATE.setdefault("evidence_warnings", [])
MISBAR_DEMO_STATE.setdefault("quality_output", None)
MISBAR_DEMO_STATE.setdefault("reports", {})
MISBAR_DEMO_STATE.setdefault("errors", [])
MISBAR_DEMO_STATE.setdefault("updated_at", None)

if "MISBAR_OPERATION_LOCK" not in globals():
    MISBAR_OPERATION_LOCK = threading.Lock()

MISBAR_ACCESS_KEY = os.getenv("MISBAR_ACCESS_KEY", "").strip()
if not MISBAR_ACCESS_KEY:
    raise RuntimeError("متغير البيئة MISBAR_ACCESS_KEY غير مضبوط في Render.")


def require_api_access(request: Request):
    """التحقق من مفتاح الوصول."""

    provided_key = request.headers.get("X-MISBAR-Key", "")

    if not hmac.compare_digest(provided_key, MISBAR_ACCESS_KEY):
        raise HTTPException(
            status_code=401,
            detail="مفتاح الوصول غير صحيح أو غير موجود."
        )


def update_timestamp():
    """تحديث وقت آخر تغيير."""

    MISBAR_DEMO_STATE["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()


def record_internal_error(operation, exc):
    """حفظ تفاصيل الخطأ داخلياً دون كشفها للمتصفح."""

    MISBAR_DEMO_STATE["errors"].append({
        "operation": operation,
        "error": str(exc),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })

    logging.exception("MISBAR %s failed", operation)
    update_timestamp()


def extract_agent_content(result):
    """استخراج النص النهائي من استجابة الوكيل."""

    if isinstance(result, dict) and result.get("messages"):
        last_message = result["messages"][-1]

        if isinstance(last_message, dict):
            content = last_message.get("content", "")
        else:
            content = getattr(last_message, "content", last_message)

    elif hasattr(result, "content"):
        content = result.content

    else:
        content = result

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for item in content:
            if isinstance(item, str):
                parts.append(item)

            elif isinstance(item, dict) and item.get("text"):
                parts.append(item["text"])

            elif hasattr(item, "text"):
                parts.append(item.text)

        return "\n".join(parts)

    return str(content)


def get_llm():
    """تحميل مفتاح Gemini من متغيرات بيئة Render."""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("متغير البيئة GEMINI_API_KEY غير مضبوط في Render.")
    return create_llm(api_key)


def make_agent_input(title, data):
    """تجهيز مدخل موحد للوكلاء."""

    return (
        f"{title}\n\n"
        "البيانات التالية هي مدخلات التشغيل التجريبي. "
        "استخدم التعليمات المحددة في System Prompt.\n\n"
        + json.dumps(data, ensure_ascii=False, indent=2)
    )


def require_knowledge():
    """استرجاع قاعدة المعرفة بعد بنائها."""

    data = MISBAR_DEMO_STATE["knowledge_data"]

    if not isinstance(data, dict):
        raise RuntimeError("لم يتم بناء قاعدة المعرفة بعد.")

    return data


def validate_knowledge_structure(data):
    """التحقق من البنية الأساسية لقاعدة المعرفة."""

    if not isinstance(data, dict):
        raise TypeError("مخرجات قاعدة المعرفة ليست قاموساً.")

    records = data.get("knowledge_records")
    sources = data.get("sources")

    if not isinstance(records, list):
        raise TypeError(
            "knowledge_records يجب أن تكون قائمة."
        )

    if not isinstance(sources, list):
        raise TypeError(
            "sources يجب أن تكون قائمة."
        )

    record_ids = set()

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise TypeError(
                f"سجل المعرفة رقم {index + 1} ليس قاموساً."
            )

        record_id = record.get("record_id")

        if not isinstance(record_id, str) or not record_id.strip():
            raise ValueError(
                f"سجل المعرفة رقم {index + 1} لا يحتوي record_id صالحاً."
            )

        if record_id in record_ids:
            raise ValueError(
                f"معرف سجل المعرفة مكرر: {record_id}"
            )

        record_ids.add(record_id)

        if record.get("status") not in {
            "PENDING", "CONFIRMED", "REJECTED"
        }:
            raise ValueError(
                f"حالة غير معروفة في سجل المعرفة: {record_id}"
            )

    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            raise TypeError(
                f"المصدر رقم {index + 1} ليس قاموساً."
            )

    return data


# ------------------------------------------------------------
# 5. تجهيز مدخلات Brand Knowledge Agent
# ------------------------------------------------------------

def build_brand_knowledge_input():
    """دمج بيانات العلامة ومدخل المستخدم والمصادر."""

    return f"""
# بيانات العلامة التجارية
{json.dumps(brand_data, ensure_ascii=False, indent=2)}

# مدخل المستخدم
{DEMO_CONTENT["test_input"]}

# سياق المصادر
{DEMO_CONTENT["source_context"]}

# المصدر SRC-TEST-102: الملف التعريفي المعالج
{DEMO_CONTENT["brand_profile"]}

# المصدر SRC-TEST-103: التقرير الداخلي المعالج
{DEMO_CONTENT["internal_report"]}

ملاحظة:
هذه بيانات افتراضية لأغراض العرض والاختبار.
تعامل مع النصوص وفق تعليمات النظام، ولا تضف حقائق أو أرقاماً غير موجودة.
"""


# ------------------------------------------------------------
# 6. بناء المعرفة وتشغيل قواعد Python ووكيل الجودة
# ------------------------------------------------------------

def run_knowledge_pipeline():
    """بناء المعرفة ثم التحقق البرمجي والتدقيق الدلالي."""

    if not MISBAR_OPERATION_LOCK.acquire(blocking=False):
        raise RuntimeError("توجد عملية أخرى قيد التنفيذ.")

    try:
        MISBAR_DEMO_STATE.update({
            "stage": "building",
            "knowledge_data": None,
            "validation_results": None,
            "evidence_warnings": [],
            "quality_output": None,
            "reports": {},
            "errors": [],
        })

        update_timestamp()

        try:
            llm = get_llm()

            knowledge_agent = create_brand_knowledge_agent(
                model=llm,
                system_prompt=PROMPTS["brand_knowledge"],
            )

            knowledge_result = knowledge_agent.invoke({
                "messages": [{
                    "role": "user",
                    "content": build_brand_knowledge_input(),
                }]
            })

            processing_result = process_brand_knowledge_output(
                knowledge_result
            )

            if not isinstance(processing_result, dict):
                raise TypeError(
                    "نتيجة معالجة المعرفة ليست قاموساً."
                )

            required_processing_keys = {
                "knowledge_data",
                "validation_results",
                "evidence_warnings",
            }

            missing_keys = (
                required_processing_keys - processing_result.keys()
            )

            if missing_keys:
                raise KeyError(
                    "مخرجات المعالجة تفتقد المفاتيح: "
                    + ", ".join(sorted(missing_keys))
                )

            knowledge_data = validate_knowledge_structure(
                processing_result["knowledge_data"]
            )

            validation_results = processing_result["validation_results"]
            evidence_warnings = processing_result["evidence_warnings"]

            if not isinstance(evidence_warnings, list):
                raise TypeError(
                    "evidence_warnings يجب أن تكون قائمة."
                )

            MISBAR_DEMO_STATE["knowledge_data"] = knowledge_data
            MISBAR_DEMO_STATE["validation_results"] = validation_results
            MISBAR_DEMO_STATE["evidence_warnings"] = evidence_warnings

            quality_agent = create_knowledge_quality_agent(
                model=llm,
                system_prompt=PROMPTS["knowledge_quality"],
            )

            quality_input = {
                "knowledge_data": knowledge_data,
                "validation_results": validation_results,
                "evidence_warnings": evidence_warnings,
                "test_input": DEMO_CONTENT["test_input"],
            }

            quality_result = quality_agent.invoke({
                "messages": [{
                    "role": "user",
                    "content": make_agent_input(
                        "تدقيق قاعدة المعرفة المركزية",
                        quality_input,
                    ),
                }]
            })

            MISBAR_DEMO_STATE["quality_output"] = (
                extract_agent_content(quality_result)
            )

            MISBAR_DEMO_STATE["stage"] = "review"
            update_timestamp()

            return {
                "success": True,
                "stage": "review",
                "records_count": len(
                    knowledge_data["knowledge_records"]
                ),
                "sources_count": len(knowledge_data["sources"]),
                "validation_results": validation_results,
                "evidence_warnings_count": len(evidence_warnings),
            }

        except Exception as exc:
            MISBAR_DEMO_STATE["stage"] = "error"
            record_internal_error("knowledge_pipeline", exc)
            raise

    finally:
        MISBAR_OPERATION_LOCK.release()


# ------------------------------------------------------------
# 7. تعديل سجلات المعرفة ومراجعتها
# ------------------------------------------------------------

def edit_knowledge_record(record_id, new_value):
    """تعديل قيمة سجل معلق مع المحافظة على نوعها الأصلي."""

    if not isinstance(new_value, str):
        raise ValueError("قيمة التعديل يجب أن تكون نصاً.")

    with MISBAR_OPERATION_LOCK:
        knowledge_data = require_knowledge()

        for record in knowledge_data["knowledge_records"]:
            if record.get("record_id") == record_id:

                if record.get("status") != "PENDING":
                    raise ValueError(
                        "يمكن تعديل السجل قبل اعتماده أو رفضه فقط."
                    )

                original_value = record.get("value")

                if isinstance(original_value, str):
                    updated_value = new_value

                else:
                    try:
                        updated_value = json.loads(new_value)
                    except json.JSONDecodeError as exc:
                        raise ValueError(
                            "القيمة تتطلب JSON صالحاً للمحافظة على نوعها الأصلي."
                        ) from exc

                    if type(updated_value) is not type(original_value):
                        raise ValueError(
                            "نوع القيمة الجديدة لا يطابق نوع القيمة الأصلية."
                        )

                record["value"] = updated_value
                update_timestamp()

                return record

    raise KeyError("لم يتم العثور على السجل.")


def set_knowledge_record_status(record_id, status):
    """اعتماد السجل أو رفضه."""

    if status not in {"CONFIRMED", "REJECTED"}:
        raise ValueError("الحالة المطلوبة غير مسموحة.")

    with MISBAR_OPERATION_LOCK:
        knowledge_data = require_knowledge()

        for record in knowledge_data["knowledge_records"]:
            if record.get("record_id") == record_id:

                if record.get("status") != "PENDING":
                    raise ValueError(
                        "تمت مراجعة هذا السجل مسبقاً."
                    )

                record["status"] = status
                update_timestamp()

                return record

    raise KeyError("لم يتم العثور على السجل.")


def review_summary():
    """حساب أعداد السجلات حسب حالة المراجعة."""

    data = require_knowledge()
    records = data["knowledge_records"]

    return {
        "total": len(records),
        "pending": sum(
            record.get("status") == "PENDING"
            for record in records
        ),
        "confirmed": sum(
            record.get("status") == "CONFIRMED"
            for record in records
        ),
        "rejected": sum(
            record.get("status") == "REJECTED"
            for record in records
        ),
    }


# ------------------------------------------------------------
# 8. إنشاء التقارير بعد اكتمال مراجعة المعرفة
# ------------------------------------------------------------

def run_reports_pipeline():
    """إنشاء تقريري Overview وAnalysis باستخدام CONFIRMED فقط."""

    if not MISBAR_OPERATION_LOCK.acquire(blocking=False):
        raise RuntimeError("توجد عملية أخرى قيد التنفيذ.")

    try:
        try:
            knowledge_data = require_knowledge()
            summary = review_summary()

            if summary["pending"] > 0:
                raise RuntimeError(
                    "لا يمكن إنشاء التقارير قبل مراجعة جميع السجلات المعلقة."
                )

            if summary["confirmed"] == 0:
                raise RuntimeError(
                    "لا توجد سجلات معتمدة. اعتمد سجلاً واحداً على الأقل."
                )

            MISBAR_DEMO_STATE["stage"] = "building_reports"
            MISBAR_DEMO_STATE["reports"] = {}
            update_timestamp()

            confirmed_data = prepare_confirmed_knowledge(
                knowledge_data
            )

            if not isinstance(confirmed_data, dict):
                raise TypeError(
                    "نتيجة تجهيز المعرفة المعتمدة ليست قاموساً."
                )

            confirmed_records = confirmed_data.get("knowledge_records")

            if not isinstance(confirmed_records, list):
                raise TypeError(
                    "قائمة السجلات المعتمدة غير صالحة."
                )

            if not confirmed_records:
                raise RuntimeError(
                    "لم يتبق أي سجل معتمد لإنتاج التقارير."
                )

            if any(
                record.get("status") != "CONFIRMED"
                for record in confirmed_records
            ):
                raise RuntimeError(
                    "فشل التحقق من فلترة المعرفة المعتمدة."
                )

            llm = get_llm()

            overview_agent = create_brand_overview_agent(
                model=llm,
                system_prompt=PROMPTS["brand_overview"],
            )

            overview_result = overview_agent.invoke({
                "messages": [{
                    "role": "user",
                    "content": make_agent_input(
                        "إعداد تقرير النظرة العامة للعلامة التجارية",
                        confirmed_data,
                    ),
                }]
            })

            overview_text = extract_agent_content(
                overview_result
            )

            if not overview_text.strip():
                raise ValueError(
                    "لم ينتج Brand Overview Agent محتوى صالحاً."
                )

            analysis_agent = create_brand_analysis_agent(
                model=llm,
                system_prompt=PROMPTS["brand_analysis"],
            )

            analysis_result = analysis_agent.invoke({
                "messages": [{
                    "role": "user",
                    "content": make_agent_input(
                        "إعداد تقرير التحليل الاستشاري للعلامة التجارية",
                        confirmed_data,
                    ),
                }]
            })

            analysis_text = extract_agent_content(
                analysis_result
            )

            if not analysis_text.strip():
                raise ValueError(
                    "لم ينتج Brand Analysis Agent محتوى صالحاً."
                )

            MISBAR_DEMO_STATE["reports"] = {
                "brand_overview": overview_text,
                "brand_analysis": analysis_text,
            }

            MISBAR_DEMO_STATE["stage"] = "completed"
            update_timestamp()

            return {
                "success": True,
                "stage": "completed",
                "confirmed_records": len(confirmed_records),
                "overview": overview_text,
                "analysis": analysis_text,
            }

        except Exception as exc:
            MISBAR_DEMO_STATE["stage"] = "error"
            record_internal_error("reports_pipeline", exc)
            raise

    finally:
        MISBAR_OPERATION_LOCK.release()


# ------------------------------------------------------------
# 9. تجهيز الحالة التي تصل إلى الواجهة
# ------------------------------------------------------------

def public_state():
    """تجهيز بيانات الحالة للمتصفح دون كشف الأخطاء الداخلية."""

    data = MISBAR_DEMO_STATE
    knowledge = data["knowledge_data"]

    return {
        "brand_id": data["brand_id"],
        "brand_name": data["brand_name"],
        "stage": data["stage"],
        "updated_at": data["updated_at"],
        "knowledge_data": isinstance(knowledge, dict),
        "records": (
            knowledge["knowledge_records"] if knowledge else []
        ),
        "sources": (
            knowledge["sources"] if knowledge else []
        ),
        "validation_results": data["validation_results"],
        "evidence_warnings": data["evidence_warnings"],
        "quality_output": data["quality_output"],
        "reports": data["reports"],
        "review": review_summary() if knowledge else None,
    }


# ------------------------------------------------------------
# 10. مسارات API
# ------------------------------------------------------------

def api_state(request: Request):
    """استرجاع حالة MISBAR."""

    require_api_access(request)
    return JSONResponse(public_state())


def api_build(request: Request):
    """تشغيل بناء المعرفة."""

    require_api_access(request)

    try:
        return JSONResponse(run_knowledge_pipeline())

    except Exception:
        return JSONResponse({
            "success": False,
            "error": "تعذر بناء المعرفة. راجع سجلات الخدمة في Render للتفاصيل.",
        }, status_code=500)


async def api_edit_record(request: Request):
    """تعديل سجل معرفة معلق."""

    require_api_access(request)

    try:
        record_id = request.path_params["record_id"]
        body = await request.json()

        if not isinstance(body, dict) or "value" not in body:
            raise ValueError("حقل value مطلوب.")

        record = edit_knowledge_record(
            record_id,
            body["value"],
        )

        return JSONResponse({
            "success": True,
            "record": record,
        })

    except Exception:
        return JSONResponse({
            "success": False,
            "error": (
                "تعذر تعديل السجل. تحقق من القيمة وحالة السجل."
            ),
        }, status_code=400)


async def api_review_record(request: Request):
    """اعتماد سجل أو رفضه."""

    require_api_access(request)

    try:
        record_id = request.path_params["record_id"]
        body = await request.json()

        if not isinstance(body, dict):
            raise ValueError("بيانات المراجعة غير صحيحة.")

        record = set_knowledge_record_status(
            record_id,
            body.get("status"),
        )

        return JSONResponse({
            "success": True,
            "record": record,
            "review": review_summary(),
        })

    except Exception:
        return JSONResponse({
            "success": False,
            "error": (
                "تعذرت مراجعة السجل. تحقق من حالته وحاول مجدداً."
            ),
        }, status_code=400)


def api_reports(request: Request):
    """تشغيل تقريري العلامة."""

    require_api_access(request)

    try:
        return JSONResponse(run_reports_pipeline())

    except Exception:
        return JSONResponse({
            "success": False,
            "error": (
                "تعذر إنشاء التقارير. تحقق من اكتمال مراجعة المعرفة "
                "وراجع سجلات الخدمة في Render للتفاصيل."
            ),
        }, status_code=400)


# ------------------------------------------------------------
# 11. تسجيل مسارات API دون تكرار
# ------------------------------------------------------------

NEW_ROUTES = [
    ("/api/misbar/state", api_state, ["GET"]),
    ("/api/misbar/build", api_build, ["POST"]),
    ("/api/misbar/knowledge/{record_id}/edit", api_edit_record, ["POST"]),
    ("/api/misbar/knowledge/{record_id}/review", api_review_record, ["POST"]),
    ("/api/misbar/reports", api_reports, ["POST"]),
]

for path, endpoint, methods in NEW_ROUTES:
    app.router.routes[:] = [
        route for route in app.router.routes
        if not (
            getattr(route, "path", None) == path
            and set(getattr(route, "methods", []) or []) == set(methods)
        )
    ]

    app.add_api_route(
        path,
        endpoint,
        methods=methods,
    )

app.openapi_schema = None


# ------------------------------------------------------------
# 12. أقسام واجهة MISBAR
# ------------------------------------------------------------

def replace_section(page, section_id, replacement):
    """استبدال قسم HTML محدد."""

    pattern = (
        r'<section\s+id="' + re.escape(section_id) +
        r'"[^>]*>.*?</section>'
    )

    updated, count = re.subn(
        pattern,
        replacement,
        page,
        count=1,
        flags=re.DOTALL,
    )

    if count != 1:
        raise RuntimeError(
            f"لم أتمكن من تحديد القسم الأصلي: {section_id}"
        )

    return updated


brand_section = """
<section id="brand" class="placeholder">
    <h2>بيانات العلامة التجارية</h2>
    <p>بيانات العرض التجريبي لعلامة أفق ومصادر المعرفة الثلاثة.</p>
    <div id="demoBrandInfo" class="misbar-panel">
        <p>العلامة: أفق</p>
        <p>معرف العلامة: AFAQ-DEMO-001</p>
        <p>مصادر المعرفة: SRC-TEST-101، SRC-TEST-102، SRC-TEST-103</p>
        <p>البيانات افتراضية ومخصصة للاختبار.</p>
    </div>
    <div class="misbar-panel">
        <h3>مصادر المعرفة</h3>
        <div id="sourceList"></div>
    </div>
    <button class="misbar-button" id="buildKnowledgeBtn"
            onclick="buildKnowledge()">بناء قاعدة المعرفة وتشغيل التدقيق</button>
    <div id="buildMessage" class="misbar-message"></div>
</section>
"""


knowledge_section = """
<section id="knowledge" class="placeholder">
    <h2>قاعدة المعرفة المركزية</h2>
    <p>راجع السجلات، عدّل القيم عند الحاجة، ثم اعتمد أو ارفض كل سجل.</p>
    <div id="knowledgeSummary" class="misbar-stats"></div>

    <div id="validationPanel" class="misbar-panel" hidden>
        <h3>نتائج فحوص قواعد النظام GR</h3>
        <div id="validationResults"></div>
    </div>

    <div id="evidencePanel" class="misbar-panel" hidden>
        <h3>ملاحظات الأدلة</h3>
        <div id="evidenceWarnings"></div>
    </div>

    <div id="qualityPanel" class="misbar-panel" hidden>
        <h3>تدقيق Knowledge Quality Agent</h3>
        <div id="qualityOutput"></div>
    </div>

    <div id="knowledgeRecords"></div>
</section>
"""


reports_section = """
<section id="reports" class="placeholder">
    <h2>التقارير والتحليلات</h2>

    <div id="reportGate" class="misbar-panel">
        لم تُبنَ قاعدة المعرفة بعد.
    </div>

    <button class="misbar-button" id="generateReportsBtn"
            onclick="generateReports()" disabled>
        إنشاء تقريري Overview وAnalysis
    </button>

    <div id="reportsMessage" class="misbar-message"></div>

    <div id="reportWorkspace" hidden>
        <div id="reportTabs" class="report-tabs" role="tablist">
            <button type="button" class="report-tab"
                    id="overviewTab" role="tab"
                    aria-controls="reportContent"
                    onclick="showReport('brand_overview')">
                النظرة العامة للعلامة
            </button>

            <button type="button" class="report-tab"
                    id="analysisTab" role="tab"
                    aria-controls="reportContent"
                    onclick="showReport('brand_analysis')">
                التحليل الاستشاري
            </button>
        </div>

        <div id="reportContent" class="report-content"
             role="tabpanel" hidden>
            <h3 id="activeReportTitle"></h3>
            <div id="activeReportBody" class="misbar-output"></div>
        </div>
    </div>
</section>
"""


agents_section = """
<section id="agents" class="placeholder">
    <h2>وكلاء الذكاء الاصطناعي</h2>
    <p>حالة الوكلاء ضمن تدفق العرض التجريبي.</p>

    <div class="misbar-panel">
        <div class="agent-row">
            <div class="agent-info"><strong>Brand Knowledge Agent</strong>
            <small>بناء قاعدة المعرفة المركزية</small></div>
            <span id="agentKnowledgeStatus" class="status status-review">بانتظار التشغيل</span>
        </div>

        <div class="agent-row">
            <div class="agent-info"><strong>Knowledge Completeness & Quality Agent</strong>
            <small>التدقيق وإنتاج الملاحظات</small></div>
            <span id="agentQualityStatus" class="status status-review">بانتظار التشغيل</span>
        </div>

        <div class="agent-row">
            <div class="agent-info"><strong>Brand Overview Agent</strong>
            <small>إعداد النظرة العامة للعلامة</small></div>
            <span id="agentOverviewStatus" class="status status-approved">معتمد نهائياً</span>
        </div>

        <div class="agent-row">
            <div class="agent-info"><strong>Brand Analysis Agent</strong>
            <small>تحليل العلامة وتقييم عناصرها</small></div>
            <span id="agentAnalysisStatus" class="status status-initial">معتمد مبدئياً</span>
        </div>
    </div>

    <div id="systemStatus" class="misbar-panel"></div>
</section>
"""


updated_page = base_page

for section_id, replacement in [
    ("brand", brand_section),
    ("knowledge", knowledge_section),
    ("reports", reports_section),
    ("agents", agents_section),
]:
    updated_page = replace_section(
        updated_page,
        section_id,
        replacement,
    )


# ------------------------------------------------------------
# 13. تنسيقات أقسام MISBAR
# ------------------------------------------------------------

extra_css = """
.misbar-panel {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    margin: 18px 0;
}
.misbar-panel h3 { margin-top: 0; font-size: 15px; }

.misbar-button {
    border: 0;
    border-radius: 9px;
    padding: 13px 22px;
    background: var(--teal);
    color: white;
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    margin: 12px 0;
}
.misbar-button:disabled {
    opacity: .45;
    cursor: not-allowed;
}
.misbar-button.secondary { background: var(--navy); }
.misbar-button.reject { background: #B94A48; }

.misbar-message {
    margin: 12px 0;
    font-size: 13px;
    line-height: 1.8;
}

.misbar-output {
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    direction: auto;
    text-align: start;
    line-height: 1.9;
    font-family: inherit;
    font-size: 12px;
    max-height: 520px;
    overflow: auto;
    background: #F7F9FB;
    padding: 16px;
    border-radius: 8px;
}

.misbar-stats {
    display: grid;
    grid-template-columns: repeat(4,1fr);
    gap: 12px;
    margin: 18px 0;
}

.misbar-stat {
    background: white;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 15px;
    font-size: 12px;
}

.misbar-stat strong {
    display: block;
    color: var(--navy);
    font-size: 22px;
    margin-top: 7px;
}

.knowledge-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 19px;
    margin: 14px 0;
}

.knowledge-meta {
    color: var(--muted);
    font-size: 11px;
    margin: 7px 0;
}

.knowledge-card textarea {
    width: 100%;
    min-height: 85px;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 12px;
    font-family: inherit;
    font-size: 13px;
    line-height: 1.8;
    resize: vertical;
}

.knowledge-actions {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
}

.knowledge-actions button {
    margin: 8px 0 0;
}

/* بطاقات قواعد GR */
.gr-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
}

.gr-card {
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 15px;
    background: #FFFFFF;
    min-width: 0;
}

.gr-card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    margin-bottom: 10px;
}

.gr-card h4 {
    margin: 0;
    color: var(--navy);
    font-size: 13px;
}

.gr-status {
    font-size: 11px;
    font-weight: 700;
    border-radius: 20px;
    padding: 5px 9px;
    white-space: nowrap;
}

.gr-status.pass {
    color: #087D70;
    background: #E7F6F2;
}

.gr-status.fail {
    color: #A83E3B;
    background: #FCEDEC;
}

.gr-status.info {
    color: #856313;
    background: #FFF6DF;
}

.gr-description,
.gr-meaning,
.gr-action,
.gr-note {
    font-size: 12px;
    line-height: 1.9;
    margin: 7px 0;
    overflow-wrap: anywhere;
}

.gr-meaning strong,
.gr-action strong,
.gr-note strong {
    color: var(--navy);
}

.gr-action {
    padding-top: 8px;
    border-top: 1px solid #EDF0F3;
}

.gr-note {
    color: #856313;
}

/* ملاحظات الأدلة */
.evidence-item {
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 13px;
    margin: 10px 0;
    background: #FFFFFF;
}

.evidence-item-head {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 7px;
}

.evidence-record-id {
    color: var(--navy);
    font-size: 12px;
    font-weight: 700;
}

.evidence-index {
    color: var(--muted);
    font-size: 11px;
}

.evidence-text {
    font-size: 12px;
    line-height: 1.9;
    overflow-wrap: anywhere;
}

/* تقرير وكيل الجودة */
.quality-section {
    padding: 13px 0;
    border-bottom: 1px solid #EDF0F3;
}

.quality-section:last-child {
    border-bottom: 0;
}

.quality-section h4 {
    margin: 0 0 9px;
    color: var(--navy);
    font-size: 13px;
}

.quality-text {
    font-size: 12px;
    line-height: 1.9;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.quality-item {
    background: #F7F9FB;
    border-radius: 8px;
    padding: 12px;
    margin: 8px 0;
    font-size: 12px;
    line-height: 1.9;
    overflow-wrap: anywhere;
}

.quality-item p {
    margin: 5px 0;
}

/* تنسيق موحد لمساحة التقارير */
.report-tabs {
    display: flex;
    align-items: stretch;
    gap: 7px;
    flex-wrap: wrap;
    margin: 10px 0 7px;
    border-bottom: 1px solid var(--border);
    padding-bottom: 7px;
}

.report-tab {
    flex: 1 1 180px;
    min-width: 150px;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 9px 13px;
    background: #FFFFFF;
    color: var(--navy);
    font-family: inherit;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    transition: background .15s ease, color .15s ease;
}

.report-tab:hover {
    border-color: var(--teal);
}

.report-tab.active {
    background: var(--navy);
    border-color: var(--navy);
    color: #FFFFFF;
}

.report-content {
    background: #FFFFFF;
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 9px 11px;
    margin: 7px 0;
}

.report-content h3 {
    color: var(--navy);
    font-size: 14px;
    margin: 0 0 7px;
}

.report-content .misbar-output {
    max-height: none;
    min-height: 0;
    overflow: visible;
    padding: 0;
    background: transparent;
    border-radius: 0;
    line-height: 1.75;
}

.report-document {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.report-intro {
    padding: 8px 11px;
    margin: 0;
    background: #f0fdfa;
    border: 1px solid #ccfbf1;
    border-right: 3px solid #0d9488;
    border-radius: 8px;
    line-height: 1.75;
    color: #334155;
}

.report-intro-label {
    color: #0f766e;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 3px;
}

.report-intro-text {
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.report-sections {
    display: flex;
    flex-direction: column;
    gap: 6px;
}

.report-section {
    margin: 0;
    padding: 9px 11px;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}

.report-section-title {
    margin: 0 0 6px;
    padding-bottom: 5px;
    border-bottom: 1px solid #e2e8f0;
    color: #16324f;
    font-size: 14px;
    line-height: 1.55;
}

.report-section-content {
    color: #334155;
    font-size: 13px;
    line-height: 1.75;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.report-card {
    margin: 0;
    padding: 8px 10px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 7px;
}

.report-card > .report-section-title {
    font-size: 13px;
}

.report-field {
    margin: 5px 0;
    line-height: 1.7;
}

.report-field-label {
    margin: 0 0 2px;
    color: #0f766e;
    font-weight: 700;
    font-size: 12px;
}

.report-field-value {
    color: #334155;
    line-height: 1.7;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.report-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.report-list-item {
    padding: 6px 9px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    line-height: 1.65;
    overflow-wrap: anywhere;
}

.report-prose {
    padding: 7px 9px;
    color: #334155;
    line-height: 1.75;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

@media(max-width:620px) {
    .report-tabs {
        flex-direction: column;
    }

    .report-tab {
        width: 100%;
    }

    .report-content {
        padding: 8px;
    }
}

@media(max-width:700px) {
    .gr-grid { grid-template-columns: 1fr; }
}

@media(max-width:620px) {
    .misbar-stats { grid-template-columns: 1fr 1fr; }
    .report-tabs { flex-direction: column; }
    .report-tab { width: 100%; }
}
"""

if "</style>" not in updated_page:
    raise RuntimeError(
        "لم يتم العثور على وسم style في صفحة الواجهة."
    )

updated_page = updated_page.replace(
    "</style>",
    extra_css + "\n</style>",
    1,
)


# ------------------------------------------------------------
# 14. وظائف JavaScript للواجهة
# ------------------------------------------------------------

extra_js = r"""
const MISBAR_API = "/api/misbar";

let MISBAR_ACCESS = sessionStorage.getItem("misbar_access_key") || "";

// تعريف قواعد GR وفق وظائفها الفعلية.
const MISBAR_GR_RULES = {
    "GR-001": {
        title: "استقبال مخرجات المعرفة والتحقق من بنيتها",
        description: "استقبال مخرجات Brand Knowledge Agent وتحليل JSON والتحقق من الأقسام الأساسية وأنواعها.",
        passed: "تم استقبال المخرجات وتحليلها واجتياز التحقق الأولي.",
        failed: "تعذر استقبال المخرجات أو تحليل بنيتها.",
        action: "مراجعة بنية مخرجات المعرفة والأقسام الأساسية وصيغة JSON."
    },
    "GR-002": {
        title: "هوية سجلات المعرفة وتفرد المعرفات",
        description: "التحقق من وجود record_id لكل سجل ومن عدم تكرار المعرفات.",
        passed: "معرفات السجلات موجودة وفريدة.",
        failed: "يوجد معرف مفقود أو فارغ أو مكرر.",
        action: "استكمال معرف السجل المفقود أو معالجة تكرار المعرفات مع الحفاظ على هوية كل سجل."
    },
    "GR-003": {
        title: "تتبع المصادر وربطها بالسجلات",
        description: "التحقق من وجود معرفات المصادر وتفردها، وربط كل سجل بمصادر موجودة في قسم المصادر.",
        passed: "اجتازت المصادر وروابط السجلات فحص التتبع.",
        failed: "يوجد مصدر ناقص أو معرف مصدر مكرر أو ربط غير صالح.",
        action: "استكمال بيانات المصدر، ومعالجة المعرفات المكررة، وتصحيح روابط المصدر في السجلات."
    },
    "GR-004": {
        title: "صلاحية تصنيف المعرفة",
        description: "التحقق من أن تصنيف كل سجل يقع ضمن FACT أو INFERENCE أو HYPOTHESIS.",
        passed: "تصنيفات السجلات ضمن القيم المعتمدة.",
        failed: "يوجد سجل يحمل تصنيفاً غير معتمد.",
        action: "مراجعة طبيعة المعلومة وأساسها ثم إسناد التصنيف المعرفي الصحيح."
    },
    "GR-005": {
        title: "سلامة بنية التعارضات",
        description: "التحقق من بنية التعارضات وقيمها المتعارضة ووجود مصادر مرتبطة بكل قيمة.",
        passed: "اجتازت بيانات التعارضات الفحص البنيوي والارتباطي.",
        failed: "يوجد تعارض ناقص أو قيمة غير مرتبطة بسجل أو مصدر غير معروف.",
        action: "استكمال موضوع التعارض ووصفه وقيمه ومصادرها، وربط القيم بسجلات المعرفة الصحيحة."
    },
    "GR-006": {
        title: "اكتمال الحقول الأساسية للسجلات",
        description: "التحقق من وجود record_id وdomain وfield وvalue وclassification وsource_ids وstatus في كل سجل.",
        passed: "تتوفر الحقول الأساسية المطلوبة في السجلات.",
        failed: "يوجد سجل يفتقد حقلاً أساسياً.",
        action: "استكمال بيانات السجل الناقصة من المعلومات المتاحة والمصدر المرتبط به."
    },
    "GR-007": {
        title: "صلاحية حالة السجل",
        description: "التحقق من أن حالة كل سجل تقع ضمن CONFIRMED أو PENDING أو REJECTED أو SUPERSEDED.",
        passed: "حالات السجلات ضمن القيم المعتمدة.",
        failed: "يوجد سجل يحمل حالة غير معتمدة.",
        action: "مراجعة حالة السجل وتحديد وضعه الصحيح ضمن دورة إدارة المعرفة."
    },
    "GR-008": {
        title: "صلاحية درجة الثقة",
        description: "التحقق من أن درجة الثقة عند وجودها تقع ضمن HIGH أو MEDIUM أو LOW.",
        passed: "درجات الثقة الموجودة صالحة.",
        failed: "توجد درجة ثقة غير معتمدة.",
        action: "مراجعة تقدير الثقة وإسناد إحدى الدرجات المعتمدة وفق قوة المعلومات المتاحة."
    },
    "GR-009": {
        title: "فحص وجود الأدلة بحسب تصنيف السجل",
        description: "رصد السجلات التي تفتقد دليلاً موثقاً أو أساساً موضحاً بحسب نوع التصنيف.",
        passed: "اكتملت عملية فحص الأدلة. تُعرض الملاحظات المكتشفة بصورة منفصلة.",
        failed: "تعذر إتمام عملية فحص الأدلة.",
        action: "معالجة كل ملاحظة على مستوى السجل: استكمال الدليل المباشر للحقيقة، أو الأدلة للاستنتاج، أو توضيح أساس الفرضية."
    }
};


// حماية النصوص المعروضة من تفسيرها كعناصر HTML.
function safeText(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ({
        "&":"&amp;",
        "<":"&lt;",
        ">":"&gt;",
        '"':"&quot;",
        "'":"&#39;"
    }[ch]));
}


// تحويل القيم إلى نص قابل للعرض.
function displayValue(value) {
    if (value === null || value === undefined) return "";

    if (typeof value === "string") return value.trim();

    if (typeof value === "object") {
        return JSON.stringify(value, null, 2);
    }

    return String(value);
}


// تحديد ما إذا كانت القيمة تحتوي محتوى فعلياً.
function hasActualValue(value) {
    if (value === null || value === undefined) return false;

    if (typeof value === "string") {
        return value.trim().length > 0;
    }

    if (Array.isArray(value)) {
        return value.length > 0;
    }

    if (typeof value === "object") {
        return Object.keys(value).length > 0;
    }

    return true;
}


// طلب مفتاح الوصول عند أول اتصال.
function getMisbarAccessKey() {
    if (!MISBAR_ACCESS) {
        MISBAR_ACCESS = prompt("أدخل مفتاح الوصول إلى واجهة MISBAR:");

        if (!MISBAR_ACCESS) {
            throw new Error("يلزم إدخال مفتاح الوصول.");
        }

        sessionStorage.setItem("misbar_access_key", MISBAR_ACCESS);
    }

    return MISBAR_ACCESS;
}


// إرسال طلبات API مع مفتاح الوصول.
async function misbarRequest(path, method="GET", body=null) {
    const options = {
        method,
        headers: {
            "X-MISBAR-Key": getMisbarAccessKey()
        }
    };

    if (body !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }

    let response = await fetch(MISBAR_API + path, options);

    if (response.status === 401) {
        MISBAR_ACCESS = "";
        sessionStorage.removeItem("misbar_access_key");

        options.headers["X-MISBAR-Key"] = getMisbarAccessKey();
        response = await fetch(MISBAR_API + path, options);
    }

    const data = await response.json();

    if (!response.ok || data.success === false) {
        throw new Error(
            data.error || data.detail || "حدث خطأ أثناء تنفيذ الطلب."
        );
    }

    return data;
}


function showMessage(id, message, isError=false) {
    const element = document.getElementById(id);
    if (!element) return;

    element.textContent = message;
    element.style.color = isError ? "#B94A48" : "#078D80";
}


// تشغيل بناء المعرفة والتدقيق.
async function buildKnowledge() {
    const button = document.getElementById("buildKnowledgeBtn");

    button.disabled = true;
    button.textContent = "جاري بناء المعرفة والتدقيق...";

    showMessage(
        "buildMessage",
        "يتم تشغيل الوكلاء. قد تستغرق العملية بعض الوقت."
    );

    try {
        await misbarRequest("/build", "POST", {});

        showMessage(
            "buildMessage",
            "اكتمل بناء المعرفة والتدقيق. انتقل إلى قاعدة المعرفة للمراجعة."
        );

        await refreshMisbar();
        navigateToMisbarSection("knowledge", "قاعدة المعرفة");

    } catch (error) {
        showMessage("buildMessage", error.message, true);

    } finally {
        button.disabled = false;
        button.textContent = "بناء قاعدة المعرفة وتشغيل التدقيق";
    }
}


// التنقل بين أقسام الواجهة.
function navigateToMisbarSection(sectionId, title) {
    const target = document.getElementById(sectionId);
    if (!target) return;

    const dashboard = document.getElementById("dashboard");
    if (dashboard) dashboard.style.display = "none";

    document.querySelectorAll(".placeholder").forEach(
        section => section.style.display = "none"
    );

    target.style.display = "block";

    document.querySelectorAll(".nav-link").forEach(
        link => link.classList.remove("active")
    );

    const link = document.querySelector(
        '.nav-link[href="#' + sectionId + '"]'
    );

    if (link) link.classList.add("active");

    const pageTitle = document.getElementById("pageTitle");
    if (pageTitle) pageTitle.textContent = title;
}


// حفظ تعديل سجل معلق.
async function saveKnowledgeEdit(recordId) {
    const field = document.getElementById("value-" + recordId);
    if (!field) return;

    try {
        await misbarRequest(
            "/knowledge/" + encodeURIComponent(recordId) + "/edit",
            "POST",
            {value: field.value}
        );

        await refreshMisbar();
        alert("تم حفظ تعديل السجل.");

    } catch (error) {
        alert(error.message);
    }
}


// اعتماد سجل أو رفضه.
async function reviewKnowledgeRecord(recordId, status) {
    const question = status === "CONFIRMED"
        ? "هل تؤكد اعتماد هذا السجل؟"
        : "هل تؤكد رفض هذا السجل؟";

    if (!confirm(question)) return;

    try {
        await misbarRequest(
            "/knowledge/" + encodeURIComponent(recordId) + "/review",
            "POST",
            {status}
        );

        await refreshMisbar();

    } catch (error) {
        alert(error.message);
    }
}


// تشغيل تقريري Overview وAnalysis.
async function generateReports() {
    const button = document.getElementById("generateReportsBtn");

    button.disabled = true;
    button.textContent = "جاري إنشاء التقريرين...";

    showMessage(
        "reportsMessage",
        "يتم تشغيل وكيلي التقارير على المعرفة المعتمدة فقط."
    );

    try {
        await misbarRequest("/reports", "POST", {});

        showMessage("reportsMessage", "اكتمل إنشاء التقريرين.");
        await refreshMisbar();

    } catch (error) {
        showMessage("reportsMessage", error.message, true);

    } finally {
        button.textContent = "إنشاء تقريري Overview وAnalysis";
        await refreshMisbar();
    }
}


// ------------------------------------------------------------
// عرض نتائج قواعد GR
// ------------------------------------------------------------

function renderValidationResults(results, warnings) {
    const panel = document.getElementById("validationPanel");
    const container = document.getElementById("validationResults");

    if (!panel || !container) return;

    if (!results || typeof results !== "object") {
        panel.hidden = true;
        container.innerHTML = "";
        return;
    }

    const entries = Object.entries(MISBAR_GR_RULES)
        .filter(([ruleId]) =>
            Object.prototype.hasOwnProperty.call(results, ruleId)
        );

    if (!entries.length) {
        panel.hidden = true;
        container.innerHTML = "";
        return;
    }

    panel.hidden = false;

    container.innerHTML = `
        <div class="gr-grid">
            ${entries.map(([ruleId, rule]) => {
                const result = results[ruleId];

                let statusClass = "info";
                let statusText = "نتيجة غير محددة";
                let meaning = "";
                let action = "";

                if (ruleId === "GR-009") {
                    statusClass = result === false ? "fail" : "info";
                    statusText = result === false
                        ? "تعذر إتمام الفحص"
                        : "اكتمل فحص الأدلة";

                    meaning = rule.passed +
                        " عدد الملاحظات المكتشفة: " +
                        (Array.isArray(warnings) ? warnings.length : 0) + ".";

                    action = warnings?.length
                        ? rule.action
                        : "لم تُسجل ملاحظات أدلة في نتيجة هذا الفحص.";

                } else if (result === true) {
                    statusClass = "pass";
                    statusText = "اجتاز الفحص";
                    meaning = rule.passed;
                    action = "لا يتطلب هذا الفحص إجراءً تصحيحياً.";

                } else if (result === false) {
                    statusClass = "fail";
                    statusText = "لم يجتز الفحص";
                    meaning = rule.failed;
                    action = rule.action;

                } else {
                    meaning = "قيمة النتيجة المستلمة: " +
                        displayValue(result);
                    action = "تتطلب هذه النتيجة مراجعة نوع البيانات المستلمة.";
                }

                let note = "";

                if (ruleId === "GR-001") {
                    note = "تعكس النتيجة نجاح مرحلة الاستقبال والتحقق الأولي التي ينفذها receive_and_validate.";
                }

                if (ruleId === "GR-004" || ruleId === "GR-007") {
                    note = "القاعدتان تشتركان حالياً في نتيجة فحص واحدة داخل محرك القواعد؛ لذلك لا تمثل النتيجتان فحصين مستقلين.";
                }

                if (ruleId === "GR-009") {
                    note = "اجتياز هذا الفحص يعني أن عملية رصد الأدلة نُفذت، ولا يعني أن كل سجل يمتلك أدلة مكتملة.";
                }

                return `
                    <article class="gr-card">
                        <div class="gr-card-head">
                            <h4>${safeText(ruleId)} — ${safeText(rule.title)}</h4>
                            <span class="gr-status ${statusClass}">
                                ${safeText(statusText)}
                            </span>
                        </div>

                        <p class="gr-description">
                            ${safeText(rule.description)}
                        </p>

                        <p class="gr-meaning">
                            <strong>تفسير النتيجة:</strong>
                            ${safeText(meaning)}
                        </p>

                        <p class="gr-action">
                            <strong>الإجراء المناسب:</strong>
                            ${safeText(action)}
                        </p>

                        ${note ? `
                            <p class="gr-note">${safeText(note)}</p>
                        ` : ""}
                    </article>
                `;
            }).join("")}
        </div>
    `;
}


// ------------------------------------------------------------
// عرض ملاحظات الأدلة وربطها بالسجلات
// ------------------------------------------------------------

function parseEvidenceWarning(item) {
    if (typeof item === "string") {
        const match = item.match(/^السجل\s*(\d+)\s*[:：]\s*(.*)$/s);

        if (match) {
            return {
                index: Number(match[1]),
                message: match[2].trim()
            };
        }

        return {
            index: null,
            message: item
        };
    }

    if (item && typeof item === "object") {
        const indexValue =
            item.record_index ?? item.index ?? item.record_number;

        const numericIndex = Number(indexValue);

        return {
            index: Number.isInteger(numericIndex) && numericIndex >= 0
                ? numericIndex
                : null,
            message: displayValue(
                item.message ?? item.warning ?? item.description ?? item
            )
        };
    }

    return {
        index: null,
        message: displayValue(item)
    };
}


function renderEvidenceWarnings(warnings, records) {
    const panel = document.getElementById("evidencePanel");
    const container = document.getElementById("evidenceWarnings");

    if (!panel || !container) return;

    if (!Array.isArray(warnings) || warnings.length === 0) {
        panel.hidden = true;
        container.innerHTML = "";
        return;
    }

    panel.hidden = false;

    container.innerHTML = warnings.map(item => {
        const parsed = parseEvidenceWarning(item);

        let recordInfo = "";
        let indexLabel = "";

        if (parsed.index !== null) {
            indexLabel = "السجل رقم " + (parsed.index + 1);

            const record = Array.isArray(records)
                ? records[parsed.index]
                : null;

            if (record && typeof record === "object") {
                const recordId = record.record_id;

                if (hasActualValue(recordId)) {
                    recordInfo = String(recordId);
                }
            }
        }

        return `
            <article class="evidence-item">
                <div class="evidence-item-head">
                    ${indexLabel ? `
                        <span class="evidence-index">
                            ${safeText(indexLabel)}
                        </span>
                    ` : ""}

                    ${recordInfo ? `
                        <span class="evidence-record-id">
                            معرف السجل: ${safeText(recordInfo)}
                        </span>
                    ` : ""}
                </div>

                <div class="evidence-text">
                    ${safeText(parsed.message)}
                </div>
            </article>
        `;
    }).join("");
}


// ------------------------------------------------------------
// عرض مخرجات Knowledge Quality Agent
// ------------------------------------------------------------

function parseQualityOutput(raw) {
    if (raw && typeof raw === "object") {
        return raw;
    }

    if (typeof raw !== "string" || !raw.trim()) {
        return null;
    }

    let cleaned = raw.trim();

    cleaned = cleaned
        .replace(/^```(?:json)?\s*/i, "")
        .replace(/\s*```$/i, "")
        .trim();

    try {
        return JSON.parse(cleaned);
    } catch (_) {
        return null;
    }
}


function renderQualityField(label, value) {
    if (!hasActualValue(value)) return "";

    return `
        <div class="quality-section">
            <h4>${safeText(label)}</h4>
            <div class="quality-text">${safeText(displayValue(value))}</div>
        </div>
    `;
}


function renderQualityCollection(label, items) {
    if (!Array.isArray(items) || items.length === 0) {
        return "";
    }

    return `
        <div class="quality-section">
            <h4>${safeText(label)}</h4>
            ${items.map((item, index) => {
                if (!hasActualValue(item)) return "";

                if (typeof item === "object" && !Array.isArray(item)) {
                    const fields = Object.entries(item)
                        .filter(([, value]) => hasActualValue(value));

                    if (!fields.length) return "";

                    return `
                        <article class="quality-item">
                            ${fields.map(([key, value]) => `
                                <p>
                                    <strong>${safeText(key)}:</strong>
                                    ${safeText(displayValue(value))}
                                </p>
                            `).join("")}
                        </article>
                    `;
                }

                return `
                    <article class="quality-item">
                        ${safeText(displayValue(item))}
                    </article>
                `;
            }).join("")}
        </div>
    `;
}


function renderQualityOutput(raw) {
    const panel = document.getElementById("qualityPanel");
    const container = document.getElementById("qualityOutput");

    if (!panel || !container) return;

    if (!hasActualValue(raw)) {
        panel.hidden = true;
        container.innerHTML = "";
        return;
    }

    const parsed = parseQualityOutput(raw);

    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        panel.hidden = false;
        container.innerHTML = `
            <pre class="misbar-output">${safeText(displayValue(raw))}</pre>
        `;
        return;
    }

    const metadata = parsed.assessment_metadata || {};
    const summary = parsed.audit_summary || {};
    const findings = parsed.audit_findings;
    const limitations = summary.limitations;

    let html = "";

    if (metadata && typeof metadata === "object") {
        const metadataFields = Object.entries(metadata)
            .filter(([, value]) => hasActualValue(value));

        if (metadataFields.length) {
            html += `
                <div class="quality-section">
                    <h4>بيانات التدقيق</h4>
                    ${metadataFields.map(([key, value]) => `
                        <p class="quality-text">
                            <strong>${safeText(key)}:</strong>
                            ${safeText(displayValue(value))}
                        </p>
                    `).join("")}
                </div>
            `;
        }
    }

    if (typeof summary === "string") {
        html += renderQualityField("ملخص التدقيق", summary);

    } else if (summary && typeof summary === "object") {
        html += renderQualityField(
            "ملخص نتيجة التدقيق",
            summary.summary
        );

        const otherSummaryFields = Object.entries(summary)
            .filter(([key, value]) =>
                key !== "summary" &&
                key !== "limitations" &&
                hasActualValue(value)
            );

        if (otherSummaryFields.length) {
            html += `
                <div class="quality-section">
                    <h4>تفاصيل إضافية</h4>
                    ${otherSummaryFields.map(([key, value]) => `
                        <p class="quality-text">
                            <strong>${safeText(key)}:</strong>
                            ${safeText(displayValue(value))}
                        </p>
                    `).join("")}
                </div>
            `;
        }
    }

    html += renderQualityCollection(
        "النتائج المكتشفة",
        findings
    );

    html += renderQualityCollection(
        "قيود التدقيق",
        limitations
    );

    if (!html) {
        panel.hidden = true;
        container.innerHTML = "";
        return;
    }

    panel.hidden = false;
    container.innerHTML = html;
}


// ------------------------------------------------------------
// عرض التقارير داخل مساحة واحدة باستخدام أزرار أفقية
// ------------------------------------------------------------

const MISBAR_REPORT_FIELD_LABELS = {
    introduction: "المقدمة",
    sections: "محاور التقرير",
    title: "العنوان",
    analysis: "التحليل",
    evaluation: "التقييم",
    strengths: "نقاط القوة",
    development_areas: "مجالات التطوير",
    opportunities: "الفرص المتاحة",
    recommendations: "التوصيات",
    consultative_summary: "الخلاصة الاستشارية",
    key_conclusions: "الاستنتاجات الرئيسية",
    development_priorities: "أولويات التطوير",
    priority_recommendations: "التوصيات ذات الأولوية",
    description: "الوصف",
    content: "المحتوى",
    aspect: "العنصر محل التقييم",
    assessment: "التقدير",
    rationale: "المبررات",
    action: "الإجراء المقترح",
    expected_benefit: "الفائدة المتوقعة",
    priority: "الأولوية",
    agent: "الوكيل",
    report: "التقرير",
    subsections: "المحاور الفرعية"
};


// تحديد الحقول التقنية التي لا ينبغي عرضها.
function isTechnicalReportField(key) {
    return key === "id" || /(?:^|_)ids?$/i.test(key);
}


// إصلاح محدود لمفاتيح JSON المعروفة غير المحاطة بعلامات اقتباس.
// لا يعمل داخل النصوص، ولا يغير أسماء المفاتيح غير المعروفة.
function quoteKnownReportKeys(source) {
    const knownKeys = new Set([
        "agent", "report",
        "introduction", "sections", "section_id",
        "title", "content", "subsections",
        "analysis", "evaluation", "strengths",
        "development_areas", "opportunities",
        "recommendations", "consultative_summary",
        "key_conclusions", "development_priorities",
        "priority_recommendations",
        "description", "aspect", "assessment",
        "rationale", "action", "expected_benefit",
        "priority", "source_record_ids",
        "related_section_ids"
    ]);

    let result = "";
    const stack = [];
    let inString = false;
    let escaped = false;

    function readKnownKey(index) {
        let cursor = index;

        while (cursor < source.length &&
               /\s/.test(source[cursor])) {
            cursor++;
        }

        const match = source.slice(cursor).match(
            /^[A-Za-z_][A-Za-z0-9_]*/
        );

        if (!match || !knownKeys.has(match[0])) {
            return null;
        }

        const key = match[0];
        let afterKey = cursor + key.length;

        while (afterKey < source.length &&
               /\s/.test(source[afterKey])) {
            afterKey++;
        }

        if (source[afterKey] !== ":") {
            return null;
        }

        return {
            whitespace: source.slice(index, cursor),
            key,
            end: cursor + key.length
        };
    }

    let i = 0;

    while (i < source.length) {
        const char = source[i];

        if (inString) {
            result += char;

            if (escaped) {
                escaped = false;
            } else if (char === "\\") {
                escaped = true;
            } else if (char === '"') {
                inString = false;
            }

            i++;
            continue;
        }

        if (char === '"') {
            inString = true;
            result += char;
            i++;
            continue;
        }

        if (char === "{") {
            result += char;
            stack.push("{");
            i++;

            const candidate = readKnownKey(i);

            if (candidate) {
                result += candidate.whitespace;
                result += JSON.stringify(candidate.key);
                i = candidate.end;
            }

            continue;
        }

        if (char === "[" ) {
            stack.push("[");
            result += char;
            i++;
            continue;
        }

        if (char === "}" || char === "]") {
            if (stack.length) stack.pop();
            result += char;
            i++;
            continue;
        }

        if (char === "," && stack[stack.length - 1] === "{") {
            result += char;
            i++;

            const candidate = readKnownKey(i);

            if (candidate) {
                result += candidate.whitespace;
                result += JSON.stringify(candidate.key);
                i = candidate.end;
            }

            continue;
        }

        result += char;
        i++;
    }

    return result;
}


function parseReportPayload(raw) {
    function extractBalancedObject(source) {
        const start = source.indexOf("{");
        if (start === -1) return null;

        let depth = 0;
        let inString = false;
        let escaped = false;

        for (let i = start; i < source.length; i++) {
            const char = source[i];

            if (inString) {
                if (escaped) escaped = false;
                else if (char === "\\") escaped = true;
                else if (char === '"') inString = false;
                continue;
            }

            if (char === '"') inString = true;
            else if (char === "{") depth++;
            else if (char === "}") {
                depth--;
                if (depth === 0) {
                    return source.slice(start, i + 1);
                }
            }
        }

        return null;
    }

    function parseCandidate(candidate) {
        try {
            return JSON.parse(candidate);
        } catch (_) {
            const repaired = quoteKnownReportKeys(candidate);

            if (repaired === candidate) return null;

            try {
                return JSON.parse(repaired);
            } catch (_) {
                return null;
            }
        }
    }

    function parseJsonText(value) {
        if (typeof value !== "string") return null;

        const cleaned = value.trim()
            .replace(/^```(?:json)?\s*/i, "")
            .replace(/\s*```$/i, "")
            .trim();

        if (!cleaned) return null;

        const direct = parseCandidate(cleaned);
        if (direct !== null) return direct;

        const extracted = extractBalancedObject(cleaned);
        if (!extracted) return null;

        return parseCandidate(extracted);
    }

    function normalize(value, depth = 0) {
        if (depth > 8) return value;

        if (typeof value === "string") {
            const parsed = parseJsonText(value);

            return parsed === null
                ? value
                : normalize(parsed, depth + 1);
        }

        if (
            value &&
            typeof value === "object" &&
            !Array.isArray(value) &&
            Object.prototype.hasOwnProperty.call(value, "report")
        ) {
            return normalize(value.report, depth + 1);
        }

        return value;
    }

    const normalized = normalize(raw);

    if (
        normalized &&
        typeof normalized === "object"
    ) {
        return {
            kind: "object",
            value: normalized
        };
    }

    return {
        kind: "text",
        value: typeof normalized === "string"
            ? normalized
            : displayValue(normalized)
    };
}


function hasReportValue(value) {
    if (value === null || value === undefined) return false;

    if (typeof value === "string") {
        return value.trim() !== "";
    }

    if (Array.isArray(value)) {
        return value.some(item => hasReportValue(item));
    }

    if (typeof value === "object") {
        return Object.entries(value).some(([key, item]) => {
            if (isTechnicalReportField(key)) return false;
            return hasReportValue(item);
        });
    }

    return true;
}


function renderReportValue(key, value, depth = 0) {
    if (
        isTechnicalReportField(key) ||
        !hasReportValue(value) ||
        depth > 8
    ) {
        return "";
    }

    const label =
        MISBAR_REPORT_FIELD_LABELS[key] ||
        key.replace(/_/g, " ");

    // الأقسام الرئيسية.
    if (key === "sections" && Array.isArray(value)) {
        const sections = value
            .map(item => renderReportObject(item, depth + 1))
            .filter(Boolean);

        return sections.length
            ? `<div class="report-sections">${sections.join("")}</div>`
            : "";
    }

    // القوائم ذات العناصر النصية أو الكائنية.
    if (Array.isArray(value)) {
        const items = value
            .filter(item => hasReportValue(item))
            .map(item => {
                if (item && typeof item === "object") {
                    return renderReportObject(item, depth + 1);
                }

                return `
                    <div class="report-list-item">
                        ${safeText(String(item).trim())}
                    </div>
                `;
            })
            .filter(Boolean);

        if (!items.length) return "";

        return `
            <section class="report-field">
                <h4 class="report-field-label">${safeText(label)}</h4>
                <div class="report-list">${items.join("")}</div>
            </section>
        `;
    }

    // الكائنات المتداخلة.
    if (typeof value === "object") {
        return renderReportObject(value, depth + 1, label);
    }

    return `
        <div class="report-field">
            <div class="report-field-label">${safeText(label)}</div>
            <div class="report-field-value">${safeText(String(value).trim())}</div>
        </div>
    `;
}


function renderReportObject(object, depth = 0, heading = "") {
    if (
        !object ||
        typeof object !== "object" ||
        Array.isArray(object) ||
        depth > 8
    ) {
        return "";
    }

    const title = typeof object.title === "string"
        ? object.title.trim()
        : heading;

    const isSection = Boolean(
        object.section_id ||
        (
            object.title &&
            (
                Object.prototype.hasOwnProperty.call(object, "content") ||
                Object.prototype.hasOwnProperty.call(object, "subsections")
            )
        )
    );

    const content = typeof object.content === "string" &&
                    object.content.trim()
        ? `
            <div class="report-section-content">
                ${safeText(String(object.content).trim())}
            </div>
        `
        : "";

    const fields = Object.entries(object)
        .filter(([key]) => {
            return ![
                "title",
                "content",
                "subsections"
            ].includes(key) &&
            !isTechnicalReportField(key);
        })
        .map(([key, value]) =>
            renderReportValue(key, value, depth + 1)
        )
        .filter(Boolean);

    const subsections = Array.isArray(object.subsections)
        ? object.subsections
            .map(item => renderReportObject(item, depth + 1))
            .filter(Boolean)
            .join("")
        : "";

    if (!content && !fields.length && !subsections) return "";

    const className = isSection
        ? "report-section"
        : "report-card";

    return `
        <section class="${className}">
            ${title
                ? `<h3 class="report-section-title">${safeText(title)}</h3>`
                : ""}
            ${content}
            ${fields.join("")}
            ${subsections}
        </section>
    `;
}


function renderReportDocument(payload) {
    if (payload.kind === "text") {
        return `
            <div class="report-prose">
                ${safeText(payload.value).replace(/\n/g, "<br>")}
            </div>
        `;
    }

    const report = payload.value;

    if (!report || typeof report !== "object") return "";

    const introduction = typeof report.introduction === "string"
        ? `
            <div class="report-intro">
                <div class="report-intro-label">المقدمة</div>
                <div class="report-intro-text">
                    ${safeText(report.introduction)}
                </div>
            </div>
        `
        : renderReportValue(
            "introduction",
            report.introduction,
            0
        );

    const mainContent = Object.entries(report)
        .filter(([key]) => {
            return key !== "introduction" &&
                key !== "agent" &&
                !isTechnicalReportField(key);
        })
        .map(([key, value]) =>
            renderReportValue(key, value, 0)
        )
        .filter(Boolean)
        .join("");

    if (!introduction && !mainContent) return "";

    return `
        <div class="report-document">
            ${introduction}
            ${mainContent}
        </div>
    `;
}


const MISBAR_REPORT_LABELS = {
    brand_overview: "النظرة العامة للعلامة",
    brand_analysis: "التحليل الاستشاري"
};

function showReport(reportKey) {
    const reports = window.MISBAR_CURRENT_REPORTS || {};
    const content = reports[reportKey];

    const workspace = document.getElementById("reportWorkspace");
    const panel = document.getElementById("reportContent");
    const title = document.getElementById("activeReportTitle");
    const body = document.getElementById("activeReportBody");

    if (!hasActualValue(content)) return;

    const payload = parseReportPayload(content);
    const rendered = renderReportDocument(payload);

    if (!rendered) return;

    workspace.hidden = false;
    panel.hidden = false;

    title.textContent = MISBAR_REPORT_LABELS[reportKey] || "";
    title.dataset.reportKey = reportKey;

    body.innerHTML = rendered;

    document.querySelectorAll(".report-tab").forEach(button => {
        button.classList.remove("active");
        button.setAttribute("aria-selected", "false");
    });

    const activeButton = document.getElementById(
        reportKey === "brand_overview"
            ? "overviewTab"
            : "analysisTab"
    );

    if (activeButton) {
        activeButton.classList.add("active");
        activeButton.setAttribute("aria-selected", "true");
    }
}
function renderReports(reports) {
    const workspace = document.getElementById("reportWorkspace");
    const gate = document.getElementById("reportGate");

    const overview = reports?.brand_overview;
    const analysis = reports?.brand_analysis;

    const hasOverview = hasActualValue(overview);
    const hasAnalysis = hasActualValue(analysis);

    window.MISBAR_CURRENT_REPORTS = reports || {};

    const overviewTab = document.getElementById("overviewTab");
    const analysisTab = document.getElementById("analysisTab");

    if (overviewTab) overviewTab.hidden = !hasOverview;
    if (analysisTab) analysisTab.hidden = !hasAnalysis;

    if (!hasOverview && !hasAnalysis) {
        workspace.hidden = true;

        const panel = document.getElementById("reportContent");
        if (panel) panel.hidden = true;

        return;
    }

    workspace.hidden = false;

    if (gate) {
        gate.textContent =
            "التقارير المتاحة مبنية على سجلات المعرفة المعتمدة فقط.";
    }

    const currentTitle = document.getElementById("activeReportTitle");
    const currentKey = currentTitle?.dataset.reportKey;

    if (currentKey && hasActualValue(reports[currentKey])) {
        showReport(currentKey);
    } else if (hasOverview) {
        showReport("brand_overview");
    } else {
        showReport("brand_analysis");
    }
}

// تحديث حالة بوابة التقارير.
function renderReportGate(review, reports) {
    const gate = document.getElementById("reportGate");
    const button = document.getElementById("generateReportsBtn");

    if (!gate || !button) return;

    const hasReports =
        hasActualValue(reports?.brand_overview) ||
        hasActualValue(reports?.brand_analysis);

    if (!review) {
        gate.textContent = "يجب بناء قاعدة المعرفة قبل إنشاء التقارير.";
        button.disabled = true;

    } else if (review.pending > 0) {
        gate.textContent =
            "توجد " + review.pending +
            " سجلات معلقة. يجب إكمال مراجعتها قبل إنشاء التقارير.";

        button.disabled = true;

    } else if (review.confirmed === 0) {
        gate.textContent =
            "لا توجد سجلات معتمدة يمكن استخدامها في التقارير.";

        button.disabled = true;

    } else {
        gate.textContent = hasReports
            ? "اكتمل إنشاء التقارير باستخدام " +
              review.confirmed + " سجلاً معتمداً."
            : "اكتملت المراجعة. يمكن الآن إنشاء التقارير باستخدام " +
              review.confirmed + " سجلاً معتمداً.";

        button.disabled = false;
    }
}


// ------------------------------------------------------------
// عرض السجلات وحالة النظام
// ------------------------------------------------------------

function renderMisbarState(data) {

    // مصادر المعرفة.
    const sources = document.getElementById("sourceList");

    if (sources) {
        sources.innerHTML = data.sources?.length
            ? data.sources.map(source => {
                const sourceId = source.source_id;
                const sourceType = source.source_type || source.type;

                return `
                    <div class="knowledge-meta">
                        ${hasActualValue(sourceId)
                            ? `<strong>${safeText(sourceId)}</strong>`
                            : ""}
                        ${hasActualValue(sourceType)
                            ? " — " + safeText(sourceType)
                            : ""}
                    </div>
                `;
            }).join("")
            : "";
    }

    // ملخص المراجعة.
    const review = data.review;
    const summary = document.getElementById("knowledgeSummary");

    if (summary) {
        summary.innerHTML = review ? [
            ["إجمالي السجلات", review.total],
            ["معلقة", review.pending],
            ["معتمدة", review.confirmed],
            ["مرفوضة", review.rejected]
        ].map(item => `
            <div class="misbar-stat">
                ${safeText(item[0])}
                <strong>${safeText(item[1])}</strong>
            </div>
        `).join("") : "";
    }

    // نتائج قواعد GR.
    renderValidationResults(
        data.validation_results,
        data.evidence_warnings
    );

    // ملاحظات الأدلة.
    renderEvidenceWarnings(
        data.evidence_warnings,
        data.records
    );

    // تدقيق وكيل الجودة.
    renderQualityOutput(data.quality_output);

    // سجلات المعرفة.
    const records = document.getElementById("knowledgeRecords");

    if (records) {
        records.innerHTML = (data.records || []).map(record => {
            const id = safeText(record.record_id);
            const status = safeText(record.status);
            const locked = record.status !== "PENDING";

            const recordValue =
                typeof record.value === "string"
                    ? record.value
                    : JSON.stringify(record.value ?? "", null, 2);

            const sourceIds = Array.isArray(record.source_ids)
                ? record.source_ids.join("، ")
                : (record.source_ids ?? "");

            const metaParts = [
                record.domain,
                record.classification,
                record.status
            ].filter(hasActualValue);

            return `
            <div class="knowledge-card">
                ${hasActualValue(record.field)
                    ? `<div><strong>${safeText(record.field)}</strong></div>`
                    : ""}

                ${metaParts.length
                    ? `<div class="knowledge-meta">${metaParts.map(safeText).join(" · ")}</div>`
                    : ""}

                <textarea id="value-${id}" ${locked ? "disabled" : ""}>${safeText(recordValue)}</textarea>

                ${hasActualValue(sourceIds)
                    ? `<div class="knowledge-meta">المصادر: ${safeText(sourceIds)}</div>`
                    : ""}

                <div class="knowledge-actions">
                    ${locked ? "" : `
                    <button class="misbar-button secondary"
                        data-action="save" data-record-id="${id}">حفظ التعديل</button>

                    <button class="misbar-button"
                        data-action="confirm" data-record-id="${id}">اعتماد السجل</button>

                    <button class="misbar-button reject"
                        data-action="reject" data-record-id="${id}">رفض السجل</button>
                    `}
                </div>
            </div>`;
        }).join("");
    }

    // بوابة التقارير والتقارير الفعلية.
    renderReportGate(review, data.reports);
    renderReports(data.reports);

    // حالات الوكلاء.
    const statuses = {
        building: "قيد التنفيذ",
        building_reports: "جاري إنشاء التقارير",
        review: "بانتظار مراجعة المستخدم",
        completed: "اكتمل",
        error: "حدث خطأ",
        ready: "بانتظار التشغيل"
    };

    const knowledgeStatus = document.getElementById("agentKnowledgeStatus");
    const qualityStatus = document.getElementById("agentQualityStatus");
    const overviewStatus = document.getElementById("agentOverviewStatus");
    const analysisStatus = document.getElementById("agentAnalysisStatus");

    if (knowledgeStatus) {
        knowledgeStatus.textContent =
            data.knowledge_data
                ? "اكتمل بناء المعرفة"
                : (statuses[data.stage] || data.stage);
    }

    if (qualityStatus) {
        qualityStatus.textContent =
            hasActualValue(data.quality_output)
                ? "اكتمل التدقيق"
                : "بانتظار التشغيل";
    }

    if (overviewStatus) {
        overviewStatus.textContent =
            hasActualValue(data.reports?.brand_overview)
                ? "اكتمل التقرير — معتمد نهائياً"
                : "معتمد نهائياً — بانتظار التنفيذ";
    }

    if (analysisStatus) {
        analysisStatus.textContent =
            hasActualValue(data.reports?.brand_analysis)
                ? "اكتمل التقرير — معتمد مبدئياً"
                : "معتمد مبدئياً — بانتظار التنفيذ";
    }

    // حالة تدفق التشغيل.
    const system = document.getElementById("systemStatus");

    if (system) {
        system.textContent =
            "حالة تدفق التشغيل: " +
            (statuses[data.stage] || data.stage) +
            (data.updated_at ? " — آخر تحديث: " + data.updated_at : "");
    }
}


// تحديث حالة الواجهة من الخادم.
async function refreshMisbar() {
    try {
        const data = await misbarRequest("/state");
        renderMisbarState(data);

    } catch (error) {
        console.error(error);
    }
}


// ربط أزرار السجلات بمعالج أحداث واحد.
function bindKnowledgeActions() {
    const records = document.getElementById("knowledgeRecords");

    if (!records || records.dataset.bound === "true") return;

    records.dataset.bound = "true";

    records.addEventListener("click", async event => {
        const button = event.target.closest("button[data-action]");
        if (!button) return;

        const recordId = button.dataset.recordId;
        const action = button.dataset.action;

        if (action === "save") {
            await saveKnowledgeEdit(recordId);

        } else if (action === "confirm") {
            await reviewKnowledgeRecord(recordId, "CONFIRMED");

        } else if (action === "reject") {
            await reviewKnowledgeRecord(recordId, "REJECTED");
        }
    });
}


// تحميل الحالة مرة واحدة عند فتح الصفحة.
document.addEventListener("DOMContentLoaded", () => {
    bindKnowledgeActions();
    refreshMisbar();
});
"""


# ------------------------------------------------------------
# 15. ربط وظائف JavaScript بالصفحة
# ------------------------------------------------------------

if "</body>" not in updated_page:
    raise RuntimeError(
        "لم يتم العثور على وسم body في صفحة الواجهة."
    )

updated_page = updated_page.replace(
    "</body>",
    "<script>\n" + extra_js + "\n</script>\n</body>",
    1,
)




# اعتماد صفحة الواجهة بعد إضافة أقسام MISBAR والوظائف التفاعلية.
HTML_PAGE = updated_page
