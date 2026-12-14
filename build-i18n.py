from pathlib import Path
import html
import json
import os
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
SOURCE_DIR = ROOT / "src" / "pages"
OUTPUT_DIR = ROOT / "docs"
PUBLIC_DIR = ROOT / "public"
NEWS_DATA_PATH = ROOT / "src" / "news.json"

GOOGLE_ADS_TAG = """<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=AW-18304743928"></script>
<script>
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());
gtag('config', 'AW-18304743928');
</script>"""

def discover_page_names() -> list[str]:
    if SOURCE_DIR.exists():
        names = sorted(path.name for path in SOURCE_DIR.glob("*.html") if path.name != "index_en.html")
        if names:
            return names
    return sorted(
        name
        for name in subprocess.run(
            ["git", "ls-files", "*.html"],
            cwd=ROOT,
            check=True,
            text=True,
            capture_output=True,
        ).stdout.splitlines()
        if "/" not in name and name != "index_en.html"
    )


PAGE_NAMES = discover_page_names()
LEGACY_PAGE_NAMES = {"news-detail.html"}


def load_news_items() -> list[dict]:
    if not NEWS_DATA_PATH.exists():
        return []
    items = json.loads(NEWS_DATA_PATH.read_text(encoding="utf-8"))
    for item in items:
        item["filename"] = f"news-{item['slug']}.html"
    return items


NEWS_ITEMS = load_news_items()
NEWS_PAGE_NAMES = [item["filename"] for item in NEWS_ITEMS]
NEWS_BY_FILENAME = {item["filename"]: item for item in NEWS_ITEMS}
SITEMAP_PAGE_NAMES = [name for name in PAGE_NAMES if name not in LEGACY_PAGE_NAMES] + NEWS_PAGE_NAMES


def default_base_path() -> str:
    remote = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    ).stdout.strip()
    match = re.search(r"/([^/]+?)(?:\.git)?$", remote)
    if not match:
        return ""
    repo = match.group(1)
    if repo.endswith(".github.io"):
        return ""
    return f"/{repo}"


def default_site_origin() -> str:
    remote = subprocess.run(
        ["git", "remote", "get-url", "origin"],
        cwd=ROOT,
        text=True,
        capture_output=True,
    ).stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+)/", remote)
    if not match:
        return ""
    return f"https://{match.group(1).lower()}.github.io"


SITE_BASE_PATH = os.environ.get("SITE_BASE_PATH", "").rstrip("/")
SITE_ORIGIN = os.environ.get("SITE_ORIGIN", "https://www.nfd.kr").rstrip("/")
SITE_URL = os.environ.get("SITE_URL", f"{SITE_ORIGIN}{SITE_BASE_PATH}").rstrip("/")
PARTIALS = ROOT / "partials"

LABELS = {
    "en": {
        "language_label": "Language",
        "menu_label": "Open navigation menu",
        "address": "9F, 114 Bongeunsa-ro, Gangnam-gu, Seoul, Republic of Korea",
        "partner_label": "Data Center Partner",
        "consulting_partner_label": "Data Center Consulting Partner",
        "about": "About",
        "about_us": "About Us",
        "mission_vision": "Mission & Vision",
        "history": "History",
        "organization": "Organization",
        "services": "Services",
        "projects": "Projects",
        "careers": "Careers",
        "our_values": "Our Values",
        "open_roles": "Open Roles",
        "news": "News",
        "contact_us": "Contact Us",
        "company": "Company",
        "more": "More",
        "development_consulting": "Development Consulting",
        "design_engineering": "Design Engineering",
        "pm_services": "PM Services",
        "operations_management": "Operations Management",
        "tagline": "We build the future of sustainable<br>digital infrastructure through expertise and trust.",
    },
    "ko": {
        "language_label": "언어 선택",
        "menu_label": "내비게이션 메뉴 열기",
        "address": "서울특별시 강남구 봉은사로 114, 9층",
        "partner_label": "데이터센터 파트너",
        "consulting_partner_label": "데이터센터 컨설팅 파트너",
        "about": "회사소개",
        "about_us": "회사소개",
        "mission_vision": "미션 & 비전",
        "history": "연혁",
        "organization": "조직도",
        "services": "서비스",
        "projects": "프로젝트",
        "careers": "채용",
        "our_values": "인재상",
        "open_roles": "채용공고",
        "news": "뉴스",
        "contact_us": "문의하기",
        "company": "회사",
        "more": "더보기",
        "development_consulting": "개발 컨설팅",
        "design_engineering": "설계 엔지니어링",
        "pm_services": "PM 서비스",
        "operations_management": "운영 관리",
        "tagline": "전문성과 신뢰를 바탕으로<br>지속 가능한 디지털 인프라의 미래를 만듭니다.",
    },
}

ABOUT_PAGES = {"about-us.html", "mission-vision.html", "history.html", "org.html"}
SERVICE_PAGES = {
    "services.html",
    "service-development.html",
    "service-engineering.html",
    "service-pm.html",
    "service-operations.html",
}
CAREERS_PAGES = {
    "careers-business-support.html",
    "careers-values.html",
    "careers.html",
    "careers-architect-engineer.html",
    "careers-csa-engineer.html",
    "careers-estate-development.html",
    "careers-mechanical-electrical.html",
    "careers-electrical-engineer.html",
}

SEO_DESCRIPTION = {
    "en": {
        "index.html": "NFD Korea, also known as nfdkorea, provides data center development, design engineering, project management, and operations consulting in Korea.",
        "about-us.html": "Learn about NFD Korea, nfdkorea, a data center consulting and development partner based in Seoul, Korea.",
        "services.html": "Explore NFD Korea services for data center development consulting, design engineering, project management, and operations.",
        "projects.html": "View data center projects developed, managed, or advised by NFD Korea, nfdkorea.",
        "contact.html": "Contact NFD Korea for data center development, engineering, project management, and operations consulting.",
    },
    "ko": {
        "index.html": "NFD Korea, nfdkorea는 데이터센터 개발, 설계 엔지니어링, 프로젝트 관리, 운영 컨설팅을 제공하는 데이터센터 전문 기업입니다.",
        "about-us.html": "NFD Korea, nfdkorea는 서울을 기반으로 데이터센터 개발 및 운영 컨설팅을 제공하는 전문 파트너입니다.",
        "services.html": "NFD Korea의 데이터센터 개발 컨설팅, 설계 엔지니어링, 프로젝트 관리, 운영 관리 서비스를 확인하세요.",
        "projects.html": "NFD Korea, nfdkorea가 개발, 관리, 자문한 데이터센터 프로젝트를 확인하세요.",
        "contact.html": "데이터센터 개발, 엔지니어링, PM, 운영 컨설팅 문의는 NFD Korea에 연락하세요.",
    },
}

DEFAULT_DESCRIPTION = {
    "en": "NFD Korea, also known as nfdkorea, is a data center consulting and development company supporting digital infrastructure projects in Korea.",
    "ko": "NFD Korea, nfdkorea는 국내 데이터센터 개발과 디지털 인프라 프로젝트를 지원하는 데이터센터 컨설팅 전문 기업입니다.",
}

SEO_KEYWORDS = {
    "en": "NFD Korea, NFDKorea, nfdkorea, NFD, data center Korea, data center consulting, data center development, IDC Korea",
    "ko": "NFD Korea, NFDKorea, nfdkorea, 엔에프디코리아, NFD, 데이터센터, 데이터센터 컨설팅, 데이터센터 개발, IDC",
}

KO_TEXT = {
    'Our in-house liquid cooling capability supports next-generation, high-density AI infrastructure requirements.': '자체 액체냉각 역량으로 차세대 고밀도 AI 인프라의 요구에 대응합니다.',
    'Our PM teams manage development, design, construction, commissioning, and operations readiness through a single integrated structure.': '통합 PM 조직이 개발, 설계, 시공, 시운전 및 운영 준비를 관리합니다.',
    'Optimize designs for constructability, sustainability, and structural resilience in coordination with MEP disciplines': 'MEP 분야와 협업하여 시공성, 지속가능성 및 구조적 복원력을 고려한 설계 최적화',
    'Practical analysis based on in-house development track record (Yongin Deokseong-ri IDC 80MW)': '자체 개발 실적(용인 덕성리 IDC 80MW)에 기반한 실무 분석',
    'Management (PM) Services': '관리(PM) 서비스',
    'PM Expert Organization': 'PM 전문가 조직',
    'about PM Services.': 'PM 서비스에 대해 상담하세요.',
    'Architectural revision permit completed for Yongin Deokseong-ri IDC': '용인 덕성리 IDC 건축 변경허가 완료',
    'Domestic customer acquisition in progress for Yongin Deokseong-ri IDC': '용인 덕성리 IDC 국내 고객 유치 진행',
    'Main construction launched with Samsung C&T for Yongin Deokseong-ri IDC': '삼성물산과 용인 덕성리 IDC 본공사 착수',
    'Phase 1 development launched for Dangjin Songsan IDC (200MW)': '당진 송산 IDC 1단계 개발 착수(200MW)',
    'Phase 2 development launched for Dangjin Songsan IDC (100MW)': '당진 송산 IDC 2단계 개발 착수(100MW)',
    'Engineering and PM services delivered for Ansan IDC (40MW)': '안산 IDC(40MW) 엔지니어링 및 PM 서비스 수행',
    'Global customer secured for Ansan IDC (40MW)': '안산 IDC(40MW) 글로벌 고객 유치',
    'Earthwork construction began for Yongin Deokseong-ri IDC': '용인 덕성리 IDC 토공사 착수',
    'Main construction contract executed for Yongin Deokseong-ri IDC': '용인 덕성리 IDC 본공사 계약 체결',
    'Development launched for Ansan Seonggok-dong IDC (40MW)': '안산 성곡동 IDC(40MW) 개발 착수',
    'Structural enhancement consulting performed for Ansan Seonggok-dong IDC (40MW)': '안산 성곡동 IDC(40MW) 구조 보강 컨설팅 수행',
    'Global CSP LOI received for Yongin Deokseong-ri IDC': '용인 덕성리 IDC 글로벌 CSP 투자의향서(LOI) 수령',
    'Pre-construction launched with Samsung C&T for Yongin Deokseong-ri IDC': '삼성물산과 용인 덕성리 IDC 사전 시공 단계 착수',
    'Development launched for Yongin Deokseong-ri IDC (80MW)': '용인 덕성리 IDC(80MW) 개발 착수',
    'We are seeking a Senior Project Manager with direct experience in designing and delivering large-scale infrastructure projects. This role requires a strong background in CSA (Civil, Structural, and Architectural) design, construction execution, and regulatory permitting, along with the ability to collaborate effectively with MEP disciplines and global stakeholders in English.': '대규모 인프라 프로젝트의 설계 및 수행 경험을 갖춘 시니어 프로젝트 매니저를 찾습니다. CSA(토목·구조·건축) 설계, 시공 및 인허가 분야의 전문성과 함께 MEP 분야 및 글로벌 이해관계자와 영어로 협업할 수 있는 역량이 필요합니다.',

    '90% CAPEX versus comparable IDC projects': '유사 IDC 프로젝트 대비 CAPEX 90%',
    'design PUE 1.33': '설계 PUE 1.33',
    'Phase-by-phase PM services': '단계별 PM 서비스',
    'Proven experience managing CSA permitting, including regulatory engagement and submissions': '관계 기관 협의 및 인허가 서류 제출을 포함한 CSA 인허가 관리 경험',
    'Proficiency with CSA engineering and project management tools (e.g., AutoCAD, Revit, Primavera, Procore)': 'CSA 엔지니어링 및 프로젝트 관리 도구 활용 능력(AutoCAD, Revit, Primavera, Procore 등)',
    'NFD Korea guarantees business continuity through best-in-class operations management. We respond to the SLA and contractual requirements of each tenant type, maximize facility management efficiency, and support the service reliability our clients depend on.': 'NFD Korea는 수준 높은 운영 관리로 비즈니스 연속성을 보장합니다. 임차인 유형별 SLA 및 계약 요건에 대응하고, 시설 관리 효율을 극대화하며, 고객이 신뢰할 수 있는 서비스 안정성을 지원합니다.',
    'Reliable and efficient operations management is the foundation of your competitive advantage — and NFD Korea is committed to delivering exactly that, every day.': '안정적이고 효율적인 운영 관리는 경쟁력의 기반입니다. NFD Korea는 이를 매일 실현하기 위해 최선을 다합니다.',
    'Energy management to achieve PUE targets': 'PUE 목표 달성을 위한 에너지 관리',
    'Preventive maintenance (PM) programs to minimize downtime': '가동 중단 최소화를 위한 예방 정비(PM) 프로그램',
    'NFD Korea guarantees business continuity through best-in-class operations management.': 'NFD Korea는 수준 높은 운영 관리로 비즈니스 연속성을 보장합니다.',
    'Through dedicated points of contact for each tenant, we handle SLA compliance reporting, infrastructure change requests, and issue resolution with speed and accountability. Tenant satisfaction is managed as a core KPI.': '임차인별 전담 창구를 통해 SLA 준수 보고, 인프라 변경 요청, 이슈 해결을 신속하고 책임감 있게 처리합니다. 임차인 만족도를 핵심 성과 지표(KPI)로 관리합니다.',
    'Renamed to NFD Korea through merger': '합병을 통해 NFD Korea로 사명 변경',
    'MOU signed with a Taiwan IDC developer to support customer acquisition': '고객 유치 지원을 위한 대만 IDC 개발사와의 업무협약(MOU) 체결',
    "Development of NFD's proprietary liquid cooling design initiated": 'NFD 자체 액체냉각 설계 개발 착수',
    'NFD established in Seoul': '서울에서 NFD 설립',
    'NFD Korea aims to be a trusted business partner in data center development and operations consulting, built on': 'NFD Korea는 데이터센터 개발 및 운영 컨설팅 분야에서 신뢰받는 비즈니스 파트너를 지향하며, 그 기반은',
    'NFD Korea Co., Ltd.': '엔에프디코리아 주식회사',
    'with NFD Korea.': 'NFD Korea와 함께하세요.',
    'Site selection and client land analysis for IDC development': 'IDC 개발을 위한 부지 선정 및 고객 보유 부지 분석',
    'Owner-side development experience from the 80MW Yongin IDC project': '80MW 용인 IDC 프로젝트의 사업주 관점 개발 경험',
    "At NFD Korea, specialists in architecture, electrical, mechanical, and controls engineering collaborate to provide data center-specific design and engineering consulting. We deliver optimized designs that balance quality and cost-efficiency, strengthening our clients' competitive position.": 'NFD Korea는 건축·전기·기계·제어 분야 전문가가 협업하여 데이터센터에 특화된 설계 및 엔지니어링 컨설팅을 제공합니다. 품질과 비용 효율을 균형 있게 고려한 최적의 설계로 고객의 경쟁력을 높입니다.',
    'With proprietary liquid cooling design capabilities, we are fully equipped to address next-generation high-density IDC requirements.': '자체 액체냉각 설계 역량을 바탕으로 차세대 고밀도 IDC의 요구에 대응합니다.',
    'We provide expert technical advisory from engineers with extensive IDC design and construction experience — specialists with an average of 22 years in their respective fields.': 'IDC 설계 및 시공 경험이 풍부한 엔지니어가 전문 기술 자문을 제공합니다. 각 분야 전문가의 평균 경력은 22년입니다.',
    'NFD Korea designs your data center with integrated engineering expertise.': 'NFD Korea는 통합 엔지니어링 역량으로 데이터센터를 설계합니다.',
    'From architecture to controls — every discipline required for IDC design is built in-house.': '건축부터 제어까지, IDC 설계에 필요한 모든 분야의 전문 인력을 사내에 갖추고 있습니다.',
    'Design and review of the full power infrastructure — substations, UPS, generators, PDUs and beyond. We specialize in energy efficiency (PUE) optimization and redundant power architecture design.': '변전소, UPS, 발전기, PDU 등 전력 인프라 전반을 설계하고 검토합니다. 에너지 효율(PUE) 최적화와 전력 이중화 설계에 전문성을 보유하고 있습니다.',
    'Proprietary air cooling and liquid cooling design capabilities. We engineer next-generation thermal management solutions capable of supporting high-density AI and GPU rack environments.': '자체 공랭 및 액체냉각 설계 역량을 바탕으로 고밀도 AI·GPU 랙 환경을 지원하는 차세대 열 관리 솔루션을 설계합니다.',
    'Drawing on our own development experience, NFD Korea provides systematic support across the entire process — from site selection and project due diligence (DD) to investment structure design. We leverage up-to-date IDC models and CAPEX data to maximize the probability of project success for our clients.': 'NFD Korea는 자체 개발 경험을 바탕으로 부지 선정, 프로젝트 실사(DD), 투자 구조 설계에 이르는 전 과정을 체계적으로 지원합니다. 최신 IDC 모델 및 CAPEX 데이터를 활용하여 고객 프로젝트의 성공 가능성을 높입니다.',
    'Leveraging our own development experience, we identify optimal IDC sites and conduct rigorous feasibility assessments of client-owned land.': '자체 개발 경험을 바탕으로 최적의 IDC 부지를 발굴하고 고객 보유 부지의 사업 타당성을 면밀하게 검토합니다.',
    'Using the latest IDC market data and CAPEX benchmarks, we design optimal investment structures and business models tailored to each project.': '최신 IDC 시장 데이터와 CAPEX 벤치마크를 활용하여 각 프로젝트에 맞는 최적의 투자 구조와 사업 모델을 설계합니다.',
    'Proprietary access to up-to-date IDC models and CAPEX data': '최신 IDC 모델 및 CAPEX 데이터 자체 확보',
    'NFD Korea walks alongside clients from the very first step, backed by first-hand development experience and the latest market data.': 'NFD Korea는 직접 수행한 개발 경험과 최신 시장 데이터를 바탕으로 고객의 첫걸음부터 함께합니다.',
    "We analyze candidate sites against IDC suitability criteria and identify the optimal location for each client's requirements, with a comprehensive review of power, land use, and permitting environment.": '전력, 토지 이용, 인허가 환경을 종합적으로 검토하여 후보 부지의 IDC 적합성을 분석하고 고객의 요구에 맞는 최적의 입지를 선정합니다.',
    "Using the latest IDC market data, we structure investment frameworks and business models aligned with the client's objectives, enabling strategic decisions with confidence.": '최신 IDC 시장 데이터를 활용하여 고객의 목표에 맞는 투자 구조와 사업 모델을 수립하고, 확신 있는 전략적 의사결정을 지원합니다.',
    'Specialized PM professionals optimized for each project phase — development, design, construction, and operations.': '개발·설계·시공·운영 등 각 프로젝트 단계에 최적화된 PM 전문가를 제공합니다.',
    'Full-Lifecycle Data Center PM': '데이터센터 전 생애주기 PM',
    "NFD Korea directly executes PM services across the entire project lifecycle — from development through operations — within a single, unified organization. By maintaining consistent goals and strategy throughout every phase, we support the successful delivery of our clients' projects.": 'NFD Korea는 개발부터 운영까지 프로젝트 전 생애주기에 걸친 PM 서비스를 하나의 통합 조직에서 직접 수행합니다. 모든 단계에서 일관된 목표와 전략을 유지하여 고객 프로젝트의 성공적인 완수를 지원합니다.',
    'A PM team of seasoned, multi-year specialists leads your project from front to finish.': '풍부한 실무 경험을 갖춘 PM 전문가가 프로젝트의 시작부터 완료까지 이끕니다.',
    'Hands-on experience across all IDC development, design, and construction phases': 'IDC 개발·설계·시공 전 단계의 실무 경험',
    "NFD Korea's PM organization is composed of specialists with an average of 22+ years of hands-on experience spanning architecture, civil, electrical, mechanical, and controls engineering. A single unified team takes full ownership from development to operations — ensuring consistent quality at every stage.": 'NFD Korea의 PM 조직은 건축·토목·전기·기계·제어 분야에서 평균 22년 이상의 실무 경험을 갖춘 전문가로 구성되어 있습니다. 하나의 통합 팀이 개발부터 운영까지 책임지고 일관된 품질을 제공합니다.',
    'Phase-by-Phase PM Service Details': '단계별 PM 서비스 상세',
    'Full-lifecycle data center PM — executed directly by one unified team.': '하나의 통합 팀이 직접 수행하는 데이터센터 전 생애주기 PM.',
    '(occasional overseas travel may be required)': '(필요시 해외 출장 가능)',
    'design <em>PUE 1.33</em>': '설계 <em>PUE 1.33</em>',
    'Self-Developed': '자체 개발',
    'Pre DD': '사전 실사',
    'Test Fit': '테스트핏',

    'Executive Assistant & Business Support (English-speaking)': '경영지원 겸 비서 (영어 가능자)',
    'We are looking for an Executive Assistant & Business Support Specialist to support our executives and keep day-to-day operations running smoothly. The role covers external channels such as our website and LinkedIn page, Microsoft 365-based internal IT administration, accounting support via ECOUNT ERP, executive scheduling and communication with overseas partners, and HR administration including recruitment and onboarding. The ability to communicate effectively in English with global partners is essential.': '회사 운영 전반을 지원할 경영지원 겸 비서를 찾습니다. 홈페이지·링크드인 등 대외 채널 관리, Microsoft 365 기반 사내 IT 인프라 운영, 이카운트 ERP를 활용한 회계 지원, 경영진 일정 관리와 해외 거래처 응대, 채용·온보딩 등 인사관리까지 회사의 일상 운영을 폭넓게 맡는 역할입니다. 해외 파트너와 영어로 원활하게 소통할 수 있는 분을 모십니다.',
    'Update company website content and manage the LinkedIn company page (Korean and English posts)': '회사 홈페이지 콘텐츠 업데이트 및 링크드인 회사 페이지 운영(국문·영문 게시물 작성)',
    'Set up laptops for new hires, manage Microsoft 365 accounts and permissions, and handle account deactivation and equipment return for departing employees': '신규 입사자 노트북 세팅, Microsoft 365 계정·권한 관리 및 퇴사자 계정·장비 회수',
    'Operate the Microsoft 365-based employee monitoring environment (Intune, Teams, etc.) and prepare monitoring reports': 'Intune, Teams 등 MS 기반 근무 모니터링 환경 운영 및 리포트 보고',
    'Provide internal IT/OA support for PCs, printers, and office software': '직원 PC, 프린터, 오피스 프로그램 등 사내 OA 문의 대응',
    'Prepare daily cash reports and record corporate card expenses with receipts in ECOUNT ERP': '이카운트 ERP를 활용한 자금일보 작성, 법인카드 사용 내역 입력 및 증빙 관리',
    'Manage executive schedules, prepare meetings, coordinate business travel, and handle English correspondence with overseas partners': '대표·경영진 일정 관리, 미팅 준비, 출장 지원 및 해외 거래처 이메일 응대',
    'Manage office supplies inventory and purchasing': '사무용품 재고 관리 및 구매 등 총무 업무',
    'Support recruitment, new-hire onboarding, attendance management, and employee records': '채용 진행, 신규 입사자 온보딩, 근태 및 인사 기록 관리',
    'Required Experience & Qualifications': '필수 경험 및 자격',
    '3 to 10 years of relevant working experience': '경력 3년 이상 ~ 10년 이하',
    "Bachelor's degree or higher": '4년제 대학 학사 이상',
    'English communication skills (business email and conversation)': '영어 의사소통 가능(이메일 작성, 기본 회화)',
    'Solid working proficiency with MS Office (Excel, Word, PowerPoint)': 'MS Office(Excel, Word, PowerPoint) 활용 능숙',
    'Ability to set up PCs, including OS and software installation': 'PC 기본 세팅(OS 설치, 프로그램 설치 등) 가능',
    'Strong attention to detail and a high sense of responsibility': '꼼꼼하고 책임감 있게 일하는 분',
    'Foreign applicants must have sufficient Korean language skills for the job and be eligible to reside in South Korea': '외국인 지원자의 경우 업무 수행이 가능한 수준의 한국어 능력 및 국내 체류 자격 보유',
    'Experience in business support, office administration, or executive assistant roles': '경영지원·사무 또는 비서 실무 경력',
    'Experience in HR administration (recruitment, onboarding, attendance management)': '인사관리(채용, 온보딩, 근태 관리) 경험',
    'Microsoft 365 administration experience (account management, Intune device management) and internal IT/OA support experience': 'Microsoft 365 관리자 경험(계정 생성, Intune 장비 관리 등) 및 사내 IT/OA 지원 경험',
    'Experience with ECOUNT ERP': '이카운트(ECOUNT) ERP 사용 경험',
    'Experience managing a website (CMS) or a LinkedIn company page': '홈페이지(CMS) 관리 및 링크드인 운영 경험',
    'Business-level English; English test scores (e.g., TOEIC) or related certifications': '비즈니스 영어 능통자, 관련 자격증(TOEIC 등) 보유자',
    'Seoul Headquarters (9F, 114 Bongeunsa-ro, Gangnam-gu, Seoul) | Full-time, 3-month probationary period': '서울 본사 (강남구 봉은사로 114, 9층)  |  정규직, 수습기간 3개월',
    'Business Support': '경영지원',
    'Support executive schedules, business operations, internal IT, accounting, and HR administration': '경영진 일정 관리와 사내 IT·회계·인사 등 회사 운영 전반 지원',
    '3–10 years': '경력 3~10년',
    'Executive assistance and business operations support': '경영지원 및 비서 업무',

    "Home – NFD Korea": "홈 – NFD Korea",
    "NFD Korea | Data Center Consulting & Development": "NFD Korea | 데이터센터 컨설팅 및 개발",
    "About Us": "회사소개",
    "About": "회사소개",
    "Home": "홈",
    "Mission & Vision": "미션 & 비전",
    "History": "연혁",
    "Organization": "조직도",
    "Services": "서비스",
    "Projects": "프로젝트",
    "Careers": "채용",
    "Our Values": "인재상",
    "Open Roles": "채용공고",
    "News": "뉴스",
    "Contact Us": "문의하기",
    "Company": "회사",
    "More": "더보기",
    "Data Center Partner": "데이터센터 파트너",
    "Data Center Consulting Partner": "데이터센터 컨설팅 파트너",
    "We build the future of sustainable<br>digital infrastructure through expertise and trust.": "전문성과 신뢰를 바탕으로<br>지속 가능한 디지털 인프라의 미래를 만듭니다.",
    "All rights reserved.": "All rights reserved.",
    "Drive Your Future<br><em>with Next Frontier Drive</em>": "Next Frontier Drive<br><em>미래를 이끌어갑니다</em>",
    "NFD Korea brings development, design engineering, project management, and operations together to build resilient, scalable data center platforms.": "NFD Korea는 개발, 설계 엔지니어링, 프로젝트 관리, 운영 역량을 결합해 안정적이고 확장 가능한 데이터센터 플랫폼을 구축합니다.",
    "Explore Services": "서비스 보기",
    "Why NFD Korea": "왜 NFD Korea인가",
    "Why choose<br>NFD Korea": "NFD Korea를<br>선택해야 하는 이유",
    "We provide practical answers to investor and client challenges with strong technical judgment and extensive delivery experience.": "탄탄한 기술 판단력과 풍부한 수행 경험으로 투자자와 고객의 과제에 실질적인 해답을 제공합니다.",
    "What We Offer": "제공 서비스",
    "Differentiated services<br>for each project stage": "프로젝트 단계별<br>차별화된 서비스",
    "View All Services": "전체 서비스 보기",
    "Start your data center project<br>with the right team.": "최적의 팀과 함께<br>데이터센터 프로젝트를 시작하세요.",
    "View Projects": "프로젝트 보기",
    "A selection of large-scale data center projects developed, managed, or advised by NFD Korea.": "NFD Korea가 개발, 관리, 자문한 대규모 데이터센터 프로젝트입니다.",
    "Data Center Development": "데이터센터 개발",
    "Design Engineering": "설계 엔지니어링",
    "Project Management": "프로젝트 관리",
    "Operations Management": "운영 관리",
    "Development Consulting": "개발 컨설팅",
    "PM Services": "PM 서비스",
    "Operations Leasing": "운영 및 임대",
    "Learn more": "자세히 보기",
    "One-stop total solution": "원스톱 토털 솔루션",
    "Average 22 years of field experience": "평균 22년의 현장 경험",
    "Global network": "글로벌 네트워크",
    "Proprietary liquid cooling design": "자체 액체냉각 설계",
    "Nationwide": "전국",
    "Development Footprint": "개발 지역",
    "Design Energy Efficiency": "설계 에너지 효율",
    "We are building a team that<br>can lead <em>complex data center</em><br>development.": "복잡한 <em>데이터센터</em><br>개발을 이끌 수 있는<br>팀을 만들고 있습니다.",
    "With clarity, discipline, and strong execution — we're looking for professionals who are shaping the future of digital infrastructure.": "명확함, 원칙, 강한 실행력을 바탕으로 디지털 인프라의 미래를 만들어갈 전문가를 찾습니다.",
    "Who we look for": "우리가 찾는 인재",
    "Professionals shaping the future of the data center industry.": "데이터센터 산업의 미래를 함께 만들어갈 전문가.",
    "Ownership": "주인의식",
    "Continuous Growth": "지속 성장",
    "Execution": "실행력",
    "Collaboration": "협업",
    "We are looking for people<br>who want to grow with us.": "NFD Korea와 함께<br>성장할 인재를 찾습니다.",
    "View Open Roles": "채용공고 보기",
    "Apply Now": "지원하기",
    "<h3>Apply</h3>": "<h3>지원하기</h3>",
    "Submit Your Application": "지원서 제출",
    "Use the button below to submit your application, or send your resume to enquiry@nfd.kr.": "아래 버튼으로 지원서를 제출하거나 enquiry@nfd.kr로 이력서를 보내주세요.",
    "Back to News": "뉴스 목록으로",
    "Contact": "문의",
    "Submit": "제출",
    "Send Message": "메시지 보내기",
    "CEO Message": "CEO 메시지",
    "Inquiry Type": "문의 유형",
    "Name": "이름",
    "Message": "문의 내용",
    "Email": "이메일",
    "A trusted partner for data center development and operations consulting, built on expertise and execution.": "전문성과 실행력을 바탕으로 데이터센터 개발과 운영 컨설팅을 제공하는 신뢰할 수 있는 파트너입니다.",
    "Drive Your Future": "미래를 이끄는 힘",
    "with Next Frontier Drive": "Next Frontier Drive와 함께",
    "expertise and innovation": "전문성과 혁신",
    "We place our clients' value and business success first, delivering optimal strategies and solutions tailored to the data center industry. In a rapidly evolving digital infrastructure environment, we offer expertise that keeps projects moving with clarity and confidence.": "고객의 가치와 사업 성공을 최우선으로 생각하며, 데이터센터 산업에 특화된 최적의 전략과 솔루션을 제공합니다. 빠르게 변화하는 디지털 인프라 환경에서 프로젝트가 명확하고 안정적으로 나아가도록 전문성을 제공합니다.",
    "From site selection and development strategy to customer acquisition, design management, construction management, and operational efficiency, we provide": "부지 선정과 개발 전략부터 고객 유치, 설계 관리, 시공 관리, 운영 효율화까지",
    "expert services across the full lifecycle": "데이터센터 전 생애주기에 걸친 전문 서비스를 제공합니다",
    "of the data center.": " ",
    "Our Clients": "주요 고객",
    "Our Partners": "주요 파트너",
    "We work alongside global investors and data center operators on high-value infrastructure projects.": "글로벌 투자자 및 데이터센터 운영사와 함께 고부가가치 인프라 프로젝트를 수행합니다.",
    "Data Center Operator · Partner": "데이터센터 운영사 · 파트너",
    "Start your next project": "다음 프로젝트를 시작하세요",
    "View 서비스": "서비스 보기",
    "View 인재상": "인재상 보기",
    "Next Frontier Drive Korea": "Next Frontier Drive Korea",
    "Next Frontier Drive와 함께": "Next Frontier Drive와 함께",
    "Scroll": "스크롤",
    "From site selection to capital strategy, we support the full development cycle through one integrated team.": "부지 선정부터 자본 전략까지 하나의 통합 팀으로 전체 개발 사이클을 지원합니다.",
    "Architecture, electrical, mechanical, and control systems are aligned through coordinated engineering analysis.": "건축, 전기, 기계, 제어 시스템을 통합 엔지니어링 분석으로 정렬합니다.",
    "Senior specialists with deep field experience manage schedule, cost, quality, and delivery risk together.": "풍부한 현장 경험을 갖춘 시니어 전문가들이 일정, 비용, 품질, 수행 리스크를 함께 관리합니다.",
    "Reliable and efficient facility operations protect uptime, tenant requirements, and long-term business continuity.": "안정적이고 효율적인 시설 운영으로 가동률, 임차사 요구사항, 장기적인 사업 연속성을 보호합니다.",
    "We cover the full data center lifecycle, from land sourcing and investment strategy to operations, within one organization.": "부지 발굴과 투자 전략부터 운영까지 데이터센터 전 생애주기를 하나의 조직 안에서 지원합니다.",
    "Specialists across architecture, civil, electrical, mechanical, and controls lead execution directly.": "건축, 토목, 전기, 기계, 제어 분야 전문가들이 직접 실행을 이끕니다.",
    "We help attract customers through strong relationships with global CSPs, domestic and overseas developers, and institutional investors.": "글로벌 CSP, 국내외 개발사, 기관투자자와의 강한 네트워크를 바탕으로 고객 유치를 지원합니다.",
    "Validated cost efficiency from the Yongin Deokseong-ri project and recent CAPEX benchmarking improves planning accuracy.": "용인 덕성리 프로젝트와 최신 CAPEX 벤치마킹에서 검증된 비용 효율성으로 계획 정확도를 높입니다.",
    "Optimized energy design lowers operating cost while helping clients meet uptime and ESG targets together.": "최적화된 에너지 설계로 운영비를 낮추고 가동률 및 ESG 목표 달성을 함께 지원합니다.",
    "Data center development and advisory": "데이터센터 개발 및 자문",
    "We support site selection, investment structuring, and feasibility planning with disciplined project strategy.": "체계적인 프로젝트 전략을 바탕으로 부지 선정, 투자 구조화, 사업성 검토를 지원합니다.",
    "Design and engineering consulting": "설계 및 엔지니어링 컨설팅",
    "Coordinated multidisciplinary analysis improves resiliency, constructability, and cost performance.": "통합 다분야 분석으로 복원력, 시공성, 비용 성능을 높입니다.",
    "Experienced leaders manage cost, quality, schedule, and delivery risk through every project milestone.": "경험 많은 리더들이 프로젝트의 주요 마일스톤마다 비용, 품질, 일정, 수행 리스크를 관리합니다.",
    "Colocation leasing and operations": "코로케이션 임대 및 운영",
    "Tenant-ready space and stable operations help protect service continuity and long-term performance.": "입주 준비가 완료된 공간과 안정적인 운영으로 서비스 연속성과 장기 성과를 보호합니다.",
    "Backed by accumulated experience and a global network, we help clients build successful digital infrastructure.": "축적된 경험과 글로벌 네트워크를 바탕으로 고객의 성공적인 디지털 인프라 구축을 지원합니다.",
    "Our": "우리의",
    "Mission": "미션",
    "Vision": "비전",
    "Supporting the successful delivery of digital infrastructure.": "디지털 인프라의 성공적인 구축을 지원합니다.",
    "We analyze client needs with precision and provide the most effective solutions. Our mission is to empower every client to build resilient, high-performance digital infrastructure — on time, on budget, and built to last.": "고객의 요구를 정밀하게 분석하고 가장 효과적인 솔루션을 제공합니다. 우리의 미션은 모든 고객이 정해진 일정과 예산 안에서 오래 지속되는 고성능 디지털 인프라를 구축하도록 돕는 것입니다.",
    "Building scalable and sustainable data center platforms.": "확장 가능하고 지속 가능한 데이터센터 플랫폼을 구축합니다.",
    "With expertise and execution capability, we lead the next wave of digital infrastructure. We envision a future where every data center we touch sets a new benchmark for efficiency, scalability, and sustainability.": "전문성과 실행력을 바탕으로 디지털 인프라의 다음 흐름을 이끕니다. 우리가 참여하는 모든 데이터센터가 효율성, 확장성, 지속가능성의 새로운 기준이 되는 미래를 지향합니다.",
    "Value 01": "가치 01",
    "Value 02": "가치 02",
    "Value 03": "가치 03",
    "Value 04": "가치 04",
    "Expertise": "전문성",
    "Partnership": "파트너십",
    "Innovation": "혁신",
    "Sustainability": "지속가능성",
    "Disciplined engineering and informed decision-making.": "체계적인 엔지니어링과 근거 있는 의사결정.",
    "Close collaboration with clients, investors, and operators.": "고객, 투자자, 운영사와의 긴밀한 협업.",
    "Forward-looking solutions for evolving digital infrastructure.": "진화하는 디지털 인프라를 위한 선제적 솔루션.",
    "Long-term performance shaped by efficiency and resilience.": "효율성과 복원력으로 만드는 장기 성과.",
    "Expertise · Partnership · Innovation · Sustainability": "전문성 · 파트너십 · 혁신 · 지속가능성",
    "Through advanced knowledge and close collaboration, we create innovative and sustainable value. These four pillars guide every decision, every project, and every relationship we build.": "고도화된 지식과 긴밀한 협업을 통해 혁신적이고 지속 가능한 가치를 만듭니다. 네 가지 가치는 모든 의사결정, 프로젝트, 관계의 기준입니다.",
    "we support our clients in building successful digital infrastructure.": "고객의 성공적인 디지털 인프라 구축을 지원합니다.",
    "A structured specialist organization supporting client projects from strategy through delivery.": "전략부터 실행까지 고객 프로젝트를 지원하는 전문 조직 체계입니다.",
    "Chief Executive Officer": "대표이사",
    "Finance & Management": "재무 및 경영관리",
    "HR and recruitment management": "인사 및 채용 관리",
    "Finance and accounting operations": "재무 및 회계 운영",
    "General affairs and administration support": "총무 및 행정 지원",
    "Technical Division": "기술 부문",
    "Technical DD·TestFit": "기술 DD · Test Fit",
    "Design, engineering, and VE": "설계, 엔지니어링 및 VE",
    "CAPEX development and schedule review": "CAPEX 산정 및 일정 검토",
    "Phase-by-phase PM and LLE management": "단계별 PM 및 LLE 관리",
    "Commissioning and operations management": "커미셔닝 및 운영 관리",
    "Development & Sales": "개발 및 영업",
    "New site development": "신규 부지 개발",
    "Business structure, budget, and underwriting models": "사업 구조, 예산 및 언더라이팅 모델",
    "Client management and contract execution": "고객 관리 및 계약 실행",
    "Teams Within the Technical Division": "기술 부문 산하 팀",
    "Architectural Team": "건축팀",
    "Electrical Team": "전기팀",
    "Mechanical Team": "기계팀",
    "Controls Team": "제어팀",
    "From founding to today, a fast-moving track record of growth.": "창립 이후 빠르게 성장해 온 주요 이력입니다.",
    "Acceleration of flagship developments": "핵심 개발 프로젝트 가속화",
    "Expanded execution capability and brand integration": "수행 역량 확대 및 브랜드 통합",
    "Partnership formation and pre-construction progress": "파트너십 구축 및 착공 전 단계 진전",
    "회사 launch and first major platform": "회사 출범 및 첫 주요 플랫폼 구축",
    "Service Portfolio": "서비스 포트폴리오",
    "We provide differentiated services across development, engineering, construction, and operations for data center projects.": "데이터센터 프로젝트의 개발, 엔지니어링, 시공, 운영 전반에 걸쳐 차별화된 서비스를 제공합니다.",
    "We guide site diligence, feasibility, and investment planning with practical strategies that shape project success from the earliest stage.": "초기 단계부터 프로젝트 성공을 설계하는 실질적 전략으로 부지 검토, 사업성 분석, 투자 계획을 지원합니다.",
    "Pre, technical, legal, tax DD, and test-fit execution": "Pre, 기술, 법무, 세무 DD 및 Test Fit 수행",
    "Investment structure and business model planning": "투자 구조 및 사업 모델 수립",
    "High-accuracy planning backed by current CAPEX data": "최신 CAPEX 데이터를 바탕으로 한 고정밀 계획",
    "Learn 더보기 →": "자세히 보기 →",
    "We deliver tailored design and engineering support aligned with tenant requirements, reliability targets, and operating efficiency.": "임차사 요구사항, 신뢰성 목표, 운영 효율에 맞춘 설계 및 엔지니어링 지원을 제공합니다.",
    "Integrated architectural, electrical, mechanical, and controls analysis": "건축, 전기, 기계, 제어 통합 분석",
    "Engineering tailored to target customer specifications": "목표 고객 요구사항에 맞춘 엔지니어링",
    "Design optimization with quality and cost in balance": "품질과 비용의 균형을 고려한 설계 최적화",
    "Reviews focused on operating efficiency and future expansion": "운영 효율과 향후 확장성을 고려한 검토",
    "In-house liquid cooling design capability": "자체 액체냉각 설계 역량",
    "Senior discipline experts across architecture, civil, electrical, mechanical, and controls": "건축, 토목, 전기, 기계, 제어 분야별 시니어 전문가",
    "Integrated management from development through operations": "개발부터 운영까지 통합 관리",
    "Owner-minded control of cost, quality, and schedule": "발주자 관점의 비용, 품질, 일정 관리",
    "Early risk management to protect planned milestones": "계획된 마일스톤을 지키기 위한 선제 리스크 관리",
    "Colocation leasing and operations management": "코로케이션 임대 및 운영 관리",
    "We help maintain uptime, operational efficiency, and tenant satisfaction through disciplined facilities and service management.": "체계적인 시설 및 서비스 관리를 통해 가동률, 운영 효율, 임차사 만족도를 유지합니다.",
    "Tenant-ready colocation environments for different customer profiles": "고객 유형별 입주 준비형 코로케이션 환경",
    "Support for SLA and lease requirements by tenant type": "임차사 유형별 SLA 및 임대 조건 지원",
    "Efficient facilities management and operations optimization": "효율적인 시설 관리 및 운영 최적화",
    "Ongoing infrastructure capacity management": "지속적인 인프라 용량 관리",
    "Operations structured around service stability and continuity": "서비스 안정성과 연속성을 중심으로 한 운영 체계",
    "Step-by-step service process": "단계별 서비스 프로세스",
    "From land strategy to live operations, our four-stage process keeps delivery structured and accountable.": "부지 전략부터 운영 개시까지 4단계 프로세스로 체계적이고 책임감 있게 수행합니다.",
    "Site development": "부지 개발",
    "Site Selection": "부지 선정",
    "Design and permits": "설계 및 인허가",
    "Pre-Construction": "착공 전 단계",
    "Construction": "시공",
    "Operation": "운영",
    "Site selection and test-fit review": "부지 선정 및 Test Fit 검토",
    "Preliminary due diligence": "예비 실사",
    "Technical DD for target tenants": "목표 임차사 대상 기술 DD",
    "Optimized business structure planning": "최적 사업 구조 수립",
    "Budget and investment model setup": "예산 및 투자 모델 수립",
    "Project planning and requirements definition": "프로젝트 계획 및 요구사항 정의",
    "Cost estimate and budget planning": "공사비 산정 및 예산 계획",
    "Design and permitting optimization": "설계 및 인허가 최적화",
    "Contractor and major equipment procurement support": "시공사 및 주요 장비 조달 지원",
    "LLE item selection and contracting": "LLE 품목 선정 및 계약",
    "Schedule and construction cost management": "일정 및 공사비 관리",
    "Design change and VE or VO control": "설계 변경 및 VE/VO 관리",
    "Permitting revision coordination": "인허가 변경 조율",
    "Major equipment delivery and commissioning": "주요 장비 납품 및 커미셔닝",
    "Operations readiness planning": "운영 준비 계획",
    "Data center operations management": "데이터센터 운영 관리",
    "Facilities, security, and telecom coordination": "시설, 보안, 통신 통합 관리",
    "Operating cost and efficiency oversight": "운영비 및 효율 관리",
    "Tenant interface management": "임차사 인터페이스 관리",
    "Want to discuss your service needs?": "필요한 서비스를 논의하고 싶으신가요?",
    "Speak directly with our specialists.": "전문가와 직접 상담하세요.",
    "& Consulting": "및 컨설팅",
    "From site due diligence to feasibility analysis, we deliver trusted strategies for your data center investment decisions.": "부지 실사부터 사업성 분석까지 데이터센터 투자 의사결정을 위한 신뢰도 높은 전략을 제공합니다.",
    "Overview": "개요",
    "The success of a data center project": "데이터센터 프로젝트의 성공은",
    "is decided in the early development stage.": "초기 개발 단계에서 결정됩니다.",
    "Core DD Service Areas": "핵심 DD 서비스 영역",
    "Avg. Expert Experience": "전문가 평균 경력",
    "Core Capabilities": "핵심 역량",
    "3 Core Development 서비스": "3대 핵심 개발 서비스",
    "We provide phased expertise from early-stage development through investment structure design.": "초기 개발부터 투자 구조 설계까지 단계별 전문성을 제공합니다.",
    "Site Selection & Assessment": "부지 선정 및 평가",
    "Proprietary site selection and client land assessment": "자체 부지 선정 및 고객 보유 부지 평가",
    "Risk and opportunity analysis by site condition": "부지 조건별 리스크 및 기회 분석",
    "Comprehensive review of infrastructure, power, and regulatory environment": "인프라, 전력, 인허가 환경 종합 검토",
    "Project Due Diligence (DD)": "프로젝트 실사(DD)",
    "We systematically execute Pre, Technical, Legal, and Tax DD to sharpen the accuracy of investment decision-making.": "Pre, 기술, 법무, 세무 DD를 체계적으로 수행해 투자 의사결정의 정확도를 높입니다.",
    "Pre DD · Technical DD · Legal DD · Tax DD execution": "Pre DD · 기술 DD · 법무 DD · 세무 DD 수행",
    "Application and review of proprietary Test Fit designs": "자체 Test Fit 설계 적용 및 검토",
    "Technical review reflecting target tenant requirements": "목표 임차사 요구사항을 반영한 기술 검토",
    "Risk assessment reports to support investment decisions": "투자 의사결정을 지원하는 리스크 평가 보고서",
    "Investment Structure & Business Model": "투자 구조 및 사업 모델",
    "Investment structure and business model design": "투자 구조 및 사업 모델 설계",
    "High-precision feasibility analysis and financial modeling": "고정밀 사업성 분석 및 재무 모델링",
    "Investor and financial institution presentation support": "투자자 및 금융기관 프레젠테이션 지원",
    "The success of a data center project is determined in the early development stage.": "데이터센터 프로젝트의 성공은 초기 개발 단계에서 결정됩니다.",
    "Service Process": "서비스 프로세스",
    "개발 컨설팅 Process": "개발 컨설팅 프로세스",
    "From initial site review to investment decision — we provide close support at every stage.": "초기 부지 검토부터 투자 의사결정까지 모든 단계에서 긴밀하게 지원합니다.",
    "Step 01": "1단계",
    "Step 02": "2단계",
    "Step 03": "3단계",
    "Step 04": "4단계",
    "Site Review & Selection": "부지 검토 및 선정",
    "Due Diligence (DD) 실행력": "실사(DD) 수행",
    "Starting with Pre DD, we conduct Technical, Legal, and Tax DD in sequence. Through proprietary Test Fit designs, we precisely calculate capacity and CAPEX to support confident decision-making.": "Pre DD를 시작으로 기술, 법무, 세무 DD를 순차적으로 수행합니다. 자체 Test Fit 설계를 통해 수용 용량과 CAPEX를 정밀하게 산정하여 확신 있는 의사결정을 지원합니다.",
    "Investment Structure & Business Model Planning": "투자 구조 및 사업 모델 수립",
    "Want to learn more about 개발 컨설팅?": "개발 컨설팅이 더 궁금하신가요?",
    "Speak directly with our experts.": "전문가와 직접 상담하세요.",
    "Design & Engineering": "설계 및 엔지니어링",
    "Consulting": "컨설팅",
    "We deliver customized data center design and engineering solutions tailored to each client's unique requirements.": "고객별 요구사항에 맞춘 데이터센터 설계 및 엔지니어링 솔루션을 제공합니다.",
    "Integrated Design Solutions": "통합 설계 솔루션",
    "Optimized for Tenant Requirements": "임차사 요구사항에 최적화",
    "4 Core Design & Engineering Capabilities": "4대 핵심 설계 및 엔지니어링 역량",
    "From in-house specialist engineers to client-tailored optimization — we take full responsibility for every stage of design.": "내부 전문 엔지니어부터 고객 맞춤 최적화까지 설계의 모든 단계를 책임집니다.",
    "In-House Specialist Engineers": "내부 전문 엔지니어",
    "Integrated Multi-Discipline Design": "다분야 통합 설계",
    "Through integrated analysis across architecture, electrical, mechanical, and controls, we deliver robust, coherent designs. We minimize inter-discipline interfaces to ensure design quality throughout.": "건축, 전기, 기계, 제어 분야의 통합 분석을 통해 견고하고 일관된 설계를 제공합니다. 분야 간 인터페이스를 최소화해 설계 품질을 확보합니다.",
    "Tenant-Tailored 서비스": "임차사 맞춤 서비스",
    "We provide design and engineering services that meet the specific requirements of target tenants — from hyperscalers to enterprise clients — addressing a diverse range of demand profiles.": "하이퍼스케일러부터 엔터프라이즈 고객까지 다양한 수요 특성에 맞춰 목표 임차사의 요구사항을 충족하는 설계 및 엔지니어링 서비스를 제공합니다.",
    "Client-Centered Optimization": "고객 중심 최적화",
    "We deliver design optimization consulting that balances quality and economic performance. Through detailed design reviews that consider operational efficiency and scalability, we create lasting long-term value.": "품질과 경제성을 균형 있게 고려한 설계 최적화 컨설팅을 제공합니다. 운영 효율과 확장성을 고려한 상세 설계 검토를 통해 장기적인 가치를 만듭니다.",
    "Optimal design enables optimal operations,": "최적의 설계가 최적의 운영을 가능하게 하고,",
    "and optimal operations become your competitive advantage.": "최적의 운영은 고객의 경쟁력이 됩니다.",
    "Engineering Disciplines": "엔지니어링 분야",
    "Design & Engineering Disciplines": "설계 및 엔지니어링 분야",
    "Architectural Design": "건축 설계",
    "Data center-specific architectural planning and structural review. We provide comprehensive support including space planning that reflects operational efficiency and scalability, as well as fire safety and code review.": "데이터센터에 특화된 건축 계획과 구조 검토를 수행합니다. 운영 효율과 확장성을 반영한 공간 계획, 소방 안전 및 법규 검토까지 종합적으로 지원합니다.",
    "Electrical Design": "전기 설계",
    "Mechanical Design (Cooling)": "기계 설계(냉각)",
    "Controls (BMS / DCIM)": "제어(BMS / DCIM)",
    "BMS and DCIM control system design and integration review. We architect control systems that maximize operational stability and efficiency through real-time monitoring and intelligent automation.": "BMS 및 DCIM 제어 시스템 설계와 통합 검토를 수행합니다. 실시간 모니터링과 지능형 자동화를 통해 운영 안정성과 효율을 극대화하는 제어 시스템을 설계합니다.",
    "Need Design & Engineering": "설계 및 엔지니어링",
    "Operations & Leasing": "운영 및 임대",
    "04 — Operations & Leasing": "04 — 운영 및 임대",
    "Colocation & Data Center": "코로케이션 및 데이터센터",
    "We ensure service reliability and business continuity for our clients through stable and efficient operations management.": "안정적이고 효율적인 운영 관리를 통해 고객의 서비스 신뢰성과 사업 연속성을 보장합니다.",
    "Stable Operations Are": "안정적인 운영은",
    "Your Competitive Advantage": "고객의 경쟁력입니다",
    "Core 서비스": "핵심 서비스",
    "3 Core Operations 서비스": "3대 핵심 운영 서비스",
    "Tenant-tailored leasing, operational efficiency, and service reliability — three pillars that define how we run your data center.": "임차사 맞춤 임대, 운영 효율, 서비스 신뢰성은 데이터센터 운영의 세 가지 핵심 축입니다.",
    "Tenant-Tailored Colocation": "임차사 맞춤 코로케이션",
    "We provide colocation environments customized to diverse tenant profiles, with flexible SLA and contractual terms adapted to each tenant type.": "다양한 임차사 유형에 맞춘 코로케이션 환경을 제공하고, 임차사별 특성에 맞는 유연한 SLA와 계약 조건을 지원합니다.",
    "Customized SLA and contract management by tenant type": "임차사 유형별 맞춤 SLA 및 계약 관리",
    "Appropriate CAPEX alignment with development conditions": "개발 조건에 맞춘 적정 CAPEX 정렬",
    "Tailored space configurations for hyperscalers, enterprise, and SME tenants": "하이퍼스케일러, 엔터프라이즈, 중소형 임차사를 위한 맞춤 공간 구성",
    "Tenant move-in readiness and onboarding support": "임차사 입주 준비 및 온보딩 지원",
    "High Operational Efficiency": "높은 운영 효율",
    "We maximize facility management and operational efficiency to deliver cost-effective data center operations.": "시설 관리와 운영 효율을 극대화해 비용 효율적인 데이터센터 운영을 제공합니다.",
    "Maximized facility management and operational efficiency": "시설 관리 및 운영 효율 극대화",
    "Continuous infrastructure capacity management to sustain efficiency": "효율 유지를 위한 지속적인 인프라 용량 관리",
    "Service Reliability": "서비스 신뢰성",
    "We deliver operations management that places client service reliability and business continuity at the forefront of everything we do.": "고객의 서비스 신뢰성과 사업 연속성을 최우선으로 하는 운영 관리를 제공합니다.",
    "Guaranteed client service reliability and business continuity": "고객 서비스 신뢰성 및 사업 연속성 보장",
    "24/7 monitoring and incident response framework": "24/7 모니터링 및 장애 대응 체계",
    "Business Continuity Plan (BCP)-based operations management": "BCP 기반 운영 관리",
    "Regular audits and compliance support": "정기 감사 및 컴플라이언스 지원",
    "Reliable and efficient operations management is your competitive advantage.": "안정적이고 효율적인 운영 관리는 고객의 경쟁력입니다.",
    "Operational Management Capabilities": "운영 관리 역량",
    "Facility Management": "시설 관리",
    "Integrated Facility Management": "통합 시설 관리",
    "We operate an integrated management system covering electrical, mechanical, fire safety, security, and communications infrastructure. Dedicated specialists monitor facility status in real time and carry out preventive maintenance to protect uptime.": "전기, 기계, 소방, 보안, 통신 인프라를 포괄하는 통합 관리 체계를 운영합니다. 전담 전문가가 시설 상태를 실시간으로 모니터링하고 예방 정비를 수행해 가동률을 보호합니다.",
    "Capacity Management": "용량 관리",
    "Infrastructure Capacity Management": "인프라 용량 관리",
    "We continuously analyze power, cooling, and space capacity to proactively respond to shifts in tenant demand. Through disciplined capacity planning and optimization, we sustain operational efficiency over time.": "전력, 냉각, 공간 용량을 지속적으로 분석해 임차사 수요 변화에 선제적으로 대응합니다. 체계적인 용량 계획과 최적화를 통해 운영 효율을 지속적으로 유지합니다.",
    "Tenant Interface": "임차사 인터페이스",
    "Tenant Interface Management": "임차사 인터페이스 관리",
    "Through dedicated points of contact for each tenant, we handle SLA compliance reporting, infrastructure change requests, and issue resolution with speed and accountability. Tenant satisfaction is managed as a core operating metric.": "임차사별 전담 창구를 통해 SLA 준수 보고, 인프라 변경 요청, 이슈 해결을 신속하고 책임감 있게 처리합니다. 임차사 만족도를 핵심 운영 지표로 관리합니다.",
    "Speak with our experts about": "전문가와 상담하세요",
    "Phase-by-Phase Project": "단계별 프로젝트",
    "Delivered by One Unified Team": "하나의 통합 팀이 수행합니다",
    "Our specialists in architecture, civil, electrical, mechanical, and controls engineering — with an average of 22 years' experience — take full accountability for meeting cost, quality, and schedule targets.": "평균 22년 경력의 건축, 토목, 전기, 기계, 제어 엔지니어링 전문가들이 비용, 품질, 일정 목표 달성을 책임집니다.",
    "Core Strengths": "핵심 강점",
    "Discipline-specific expertise, integrated management systems, and proactive risk control — together, they deliver your project.": "분야별 전문성, 통합 관리 체계, 선제적 리스크 관리를 결합해 프로젝트를 수행합니다.",
    "Discipline-Specific Expert Team": "분야별 전문 팀",
    "In-house experts across architecture, civil, electrical, mechanical, and controls": "건축, 토목, 전기, 기계, 제어 분야 내부 전문가",
    "Average 22+ years of experience per discipline": "분야별 평균 22년 이상 경력",
    "Efficient management of all project stakeholders": "프로젝트 이해관계자 효율적 관리",
    "Cost, Quality & Schedule Control": "비용, 품질 및 일정 관리",
    "We operate an integrated management system to achieve our clients' cost, quality, and schedule targets without compromise.": "고객의 비용, 품질, 일정 목표를 타협 없이 달성하기 위해 통합 관리 체계를 운영합니다.",
    "Consistent goals and strategy maintained by a single unified organization": "단일 통합 조직을 통한 일관된 목표와 전략 유지",
    "Proactive review of design changes (VE/VO) and cost impact analysis": "설계 변경(VE/VO) 선제 검토 및 비용 영향 분석",
    "Progress vs. plan monitoring with early corrective action": "계획 대비 진행률 모니터링 및 조기 시정 조치",
    "Owner-side quality inspection and acceptance framework": "발주자 관점의 품질 검사 및 인수 체계",
    "Proactive Risk Management": "선제적 리스크 관리",
    "We identify and manage phase-specific risks in advance to keep the project on schedule and on target.": "단계별 리스크를 사전에 식별하고 관리해 프로젝트가 일정과 목표를 지키도록 합니다.",
    "Phase-by-phase risk identification and mitigation planning": "단계별 리스크 식별 및 완화 계획",
    "Integrated management of permitting, procurement, and construction risks": "인허가, 조달, 시공 리스크 통합 관리",
    "Structured stakeholder communication framework": "체계적인 이해관계자 커뮤니케이션 체계",
    "Early operational readiness (OR) review and transition support": "초기 운영 준비(OR) 검토 및 전환 지원",
    "Our Experts": "전문가",
    "An Industry-Leading": "업계를 선도하는",
    "Avg. experience": "평균 경력",
    "per discipline": "분야별",
    "Engineering disciplines": "엔지니어링 분야",
    "(Arch · Civil · Elec · Mech · Controls)": "(건축 · 토목 · 전기 · 기계 · 제어)",
    "Project phases": "프로젝트 단계",
    "managed end-to-end": "전 과정 관리",
    "Single unified team": "단일 통합 팀",
    "integrated management": "통합 관리",
    "Service Phases": "서비스 단계",
    "We systematically manage all four phases — from development through operations.": "개발부터 운영까지 네 단계를 체계적으로 관리합니다.",
    "Development Phase": "개발 단계",
    "Site selection and Test-Fit review": "부지 선정 및 Test Fit 검토",
    "Preliminary Due Diligence (Pre DD)": "예비 실사(Pre DD)",
    "Target tenant Technical DD support": "목표 임차사 기술 DD 지원",
    "Business structure optimization planning": "사업 구조 최적화 계획",
    "Budget and investment model development": "예산 및 투자 모델 개발",
    "Design & Permitting Phase": "설계 및 인허가 단계",
    "Design and permitting optimization management": "설계 및 인허가 최적화 관리",
    "Contractor and key equipment procurement support": "시공사 및 핵심 장비 조달 지원",
    "Long-Lead Equipment (LLE) selection and contract management": "장납기 장비(LLE) 선정 및 계약 관리",
    "Construction Phase": "시공 단계",
    "Design change and VE/VO management": "설계 변경 및 VE/VO 관리",
    "Permitting change coordination": "인허가 변경 조율",
    "Key equipment delivery and commissioning management": "핵심 장비 납품 및 커미셔닝 관리",
    "Operational Readiness (OR) planning": "운영 준비(OR) 계획",
    "Operations Phase": "운영 단계",
    "Integrated facility, security, and communications management": "시설, 보안, 통신 통합 관리",
    "Operations cost and efficiency management": "운영비 및 효율 관리",
    "Consistent goals and strategy across every phase, supporting the successful delivery of your project.": "모든 단계에서 일관된 목표와 전략을 유지해 프로젝트의 성공적인 수행을 지원합니다.",
    "Speak with our experts": "전문가와 상담하기",
    "Total Pipeline": "전체 파이프라인",
    "Energy Efficiency Achieved": "달성 에너지 효율",
    "CAPEX vs. Comparable IDC": "유사 IDC 대비 CAPEX",
    "Yongin Deokseong-ri IDC": "용인 덕성리 IDC",
    "Yongin Deokseong-ri IDC · Greater Seoul Area": "용인 덕성리 IDC · 수도권",
    "Dangjin Songsan IDC": "당진 송산 IDC",
    "Dangjin Songsan IDC · One of Korea's largest hyperscale developments": "당진 송산 IDC · 국내 최대급 하이퍼스케일 개발",
    "Ansan Seonggok-dong IDC": "안산 성곡동 IDC",
    "Ansan IDC": "안산 IDC",
    "Gasan IDC": "가산 IDC",
    "Gasan IDC · Geumcheon-gu, Seoul": "가산 IDC · 서울 금천구",
    "Yongin Deokseong-ri IDC Development": "용인 덕성리 IDC 개발",
    "Hyperscale data center in the Greater Seoul Yongin market": "수도권 용인 권역의 하이퍼스케일 데이터센터",
    "Design, engineering, pre-construction, and PM execution": "설계, 엔지니어링, 착공 전 단계 및 PM 수행",
    "vs. comparable IDC": "유사 IDC 대비",
    "Global CSP": "글로벌 CSP",
    "Owner Development": "자체 개발",
    "Owner-developed projects": "자체 개발 프로젝트",
    "Owner Development · In Progress": "자체 개발 · 진행 중",
    "Owner Development · Hyperscale Program": "자체 개발 · 하이퍼스케일 프로그램",
    "Owner Development · In Development": "자체 개발 · 개발 중",
    "IT Load": "IT 부하",
    "Cooling": "냉각 방식",
    "Fully air-cooling and liquid-cooling enabled": "공기냉각 및 액체냉각 모두 지원",
    "Fully air-cooling and<br>liquid-cooling enabled": "공기냉각 및 액체냉각<br>모두 지원",
    "Data Hall": "데이터홀",
    "Site Area": "대지 면적",
    "Gross Floor Area": "연면적",
    "SCOPE OF WORK": "업무 범위",
    "Tenant attraction with global CSP LOI and carrier LOC secured": "글로벌 CSP LOI 및 통신사 LOC 확보를 통한 임차사 유치",
    "Groundbreaking Sep 2025 · Completion Q2 2028": "2025년 9월 착공 · 2028년 2분기 준공",
    "Groundbreaking Q3 2026 · Completion Q4 2028": "2026년 3분기 착공 · 2028년 4분기 준공",
    "Permitting Jul 2026 · Groundbreaking Q1 2027": "2026년 7월 인허가 · 2027년 1분기 착공",
    "Advisory 프로젝트": "자문 프로젝트",
    "Consulting engagements": "컨설팅 수행 프로젝트",
    "Consulting · Pre-Construction": "컨설팅 · 착공 전 단계",
    "Consulting · In Operation": "컨설팅 · 운영 중",
    "Scope": "범위",
    "Tenant sourcing, design, engineering": "임차사 소싱, 설계, 엔지니어링",
    "Engineering consulting": "엔지니어링 컨설팅",
    "Permitting Sep 2025 · Groundbreaking Q1 2026": "2025년 9월 인허가 · 2026년 1분기 착공",
    "Completion Jul 2025 · Operations from Oct 2025": "2025년 7월 준공 · 2025년 10월 운영 개시",
    "Case Study": "사례 연구",
    "CAPEX efficiency": "CAPEX 효율",
    "tenant secured": "임차사 확보",
    "expansion flexibility": "확장 유연성",
    "Discuss This Project →": "프로젝트 상담하기 →",
    "Let's start your next": "다음 프로젝트를",
    "project together.": "함께 시작하세요.",
    "Career opportunities": "채용 기회",
    "Driven by necessity, we provide solutions that help clients navigate challenges with integrity and foresight.": "필요에서 출발한 솔루션으로 고객이 정직함과 선견지명을 바탕으로 과제를 해결하도록 돕습니다.",
    "Development Sales": "개발 영업",
    "Full-time": "정규직",
    "Senior": "시니어",
    "Senior Manager / Director, Data Center Investment & Origination": "데이터센터 투자·발굴 매니저/디렉터",
    "Data center investment and origination role": "데이터센터 투자·발굴 포지션",
    "Data center deal origination, financial underwriting, investor negotiation, and transaction execution": "데이터센터 딜 발굴, 재무 분석, 투자자 협상 및 거래 실행",
    "Senior Project Manager": "시니어 프로젝트 매니저",
    "Senior project manager": "시니어 프로젝트 매니저",
    "Mechanical & Electrical Engineer": "기계·전기 엔지니어",
    "Mechanical and electrical engineer": "기계·전기 엔지니어",
    "Senior CSA Engineer": "시니어 CSA 엔지니어",
    "Senior CSA engineer": "시니어 CSA 엔지니어",
    "Mechanical Engineer": "기계 엔지니어",
    "Electrical Engineer": "전기 엔지니어",
    "Data Center Mechanical Engineer (Senior)": "데이터센터 기계 엔지니어 (시니어)",
    "Senior Data Center Mechanical Engineer · Experienced": "데이터센터 시니어 기계 엔지니어 · 경력",
    "Data Center Electrical Engineer (Senior)": "데이터센터 전기 엔지니어 (시니어)",
    "Senior Data Center Electrical Engineer · Experienced": "데이터센터 시니어 전기 엔지니어 · 경력",
    "Lead design review and construction oversight of data center mechanical systems from Technical DD through commissioning": "Technical DD부터 시운전까지 데이터센터 기계설비의 설계 검토와 시공 감리를 주도합니다.",
    "Lead design review and construction oversight of data center electrical systems from Technical DD through commissioning": "Technical DD부터 시운전까지 데이터센터 전기 시스템의 설계 검토와 시공 감리를 주도합니다.",
    "Land deal sourcing, structuring, due diligence, and negotiation of key terms and transaction documents": "토지 거래 발굴, 구조화, 실사 및 주요 조건·거래 문서 협상",
    "Manage data center projects from due diligence through design development, permitting, construction and turnover.": "실사부터 설계 개발, 인허가, 시공, 인계까지 데이터센터 프로젝트를 관리합니다.",
    "Create and review Civil, Structural, and Architectural design for data center facilities": "데이터센터 시설의 토목, 구조, 건축 설계를 작성하고 검토합니다.",
    "Manage project schedules, budgets, and risks from a mechanical and electrical engineering perspective": "기계·전기 엔지니어링 관점에서 프로젝트 일정, 예산, 리스크를 관리합니다.",
    "Reach out even if there is no open role.": "현재 열린 포지션이 없어도 문의해 주세요.",
    "We always welcome exceptional talent.": "NFD Korea는 뛰어난 인재를 항상 환영합니다.",
    "Position Overview": "포지션 개요",
    "Key Responsibilities": "주요 업무",
    "Required Experience and Qualifications": "필수 경험 및 자격",
    "Required Qualifications": "필수 경험 및 자격",
    "Preferred Qualifications": "우대 자격요건",
    "Location": "근무지",
    "Seoul headquarters or project sites in the Seoul metro area": "서울 본사 또는 수도권 프로젝트 현장",
    "Occasional overseas travel may be required.": "필요 시 해외 출장이 있을 수 있습니다.",
    "Seoul headquarters or project sites in the Seoul metro area</strong> (occasional overseas travel may be required)": "서울 본사 또는 수도권 프로젝트 현장</strong> (필요 시 해외 출장 있을 수 있음)",
    "Manage data center projects from due diligence through design development, permitting, construction and turnover": "실사부터 설계 개발, 인허가, 시공, 인계까지 데이터센터 프로젝트를 관리",
    "Manage overall project design, schedules, budgets, and risks": "프로젝트 설계, 일정, 예산, 리스크 전반 관리",
    "Oversee overall permitting processes, collaborating closely with local authorities and regulatory bodies": "지자체 및 관계 기관과 긴밀히 협업해 인허가 전 과정 관리",
    "Provide oversight of vendor selection, tender reviews, and contractor performance": "벤더 선정, 입찰 검토, 시공사 성과 관리",
    "Manage teams of engineering and technical staff, mentoring individuals and driving high performance": "엔지니어링 및 기술 인력 팀을 관리하고 멘토링하며 높은 성과를 이끌어냄",
    "Bachelor's degree in Architecture or Engineering": "건축 또는 엔지니어링 분야 학사 학위",
    "A minimum of 10 years of experience on large-scale infrastructure, commercial, industrial, or mission-critical projects such as data centers": "데이터센터 등 대규모 인프라, 상업, 산업 또는 미션 크리티컬 프로젝트 10년 이상 경험",
    "Solid project management experience and skills for handling multiple projects and stakeholder interfaces": "복수 프로젝트와 이해관계자 인터페이스를 관리할 수 있는 탄탄한 프로젝트 관리 경험과 역량",
    "Proficiency in English communication for technical discussions, documentation, and client interaction": "기술 논의, 문서 작성, 고객 커뮤니케이션을 위한 영어 소통 능력",
    "We are seeking a Senior CSA Engineer with direct experience in Civil, Structural, and Architectural design for large-scale data center facilities. This role requires a strong background in design documentation, permitting, and coordination with MEP disciplines.": "대규모 데이터센터 시설의 토목, 구조, 건축 설계 경험을 보유한 시니어 CSA 엔지니어를 찾습니다. 설계 문서화, 인허가, MEP 분야와의 조율 경험이 중요합니다.",
    "Create and manage CSA design documentation": "CSA 설계 문서 작성 및 관리",
    "Coordinate with MEP engineering disciplines for integrated design solutions": "통합 설계 솔루션을 위해 MEP 엔지니어링 분야와 조율",
    "Manage technical reviews and documentation to ensure permitting compliance": "인허가 적합성을 확보하기 위한 기술 검토 및 문서 관리",
    "Optimize designs for constructability, sustainability, and structural resilience": "시공성, 지속가능성, 구조적 복원력을 고려한 설계 최적화",
    "Conduct technical meetings and communicate effectively with international clients and partners in English": "기술 회의를 진행하고 해외 고객 및 파트너와 영어로 효과적으로 소통",
    "Bachelor's degree in Architecture, Civil, or Structural Engineering": "건축, 토목 또는 구조공학 학사 학위",
    "A minimum of 10 years of experience on large-scale infrastructure or mission-critical projects such as data centers": "데이터센터 등 대규모 인프라 또는 미션 크리티컬 프로젝트 10년 이상 경험",
    "Proven experience in CSA design and documentation for industrial or commercial facilities": "산업 또는 상업 시설의 CSA 설계 및 문서화 경험",
    "Proficiency with engineering tools (e.g., AutoCAD, Revit, Navisworks)": "엔지니어링 도구 활용 능력(AutoCAD, Revit, Navisworks 등)",
    "Strong English communication skills for technical discussions and client interaction": "기술 논의 및 고객 커뮤니케이션을 위한 영어 소통 능력",
    "Candidates must have no restrictions on international business travel": "해외 출장에 결격 사유가 없어야 합니다.",
    "We are seeking an investment-oriented professional to lead deal origination, deal selection, financial underwriting, investor negotiation, legal document review and transaction execution for data center investment opportunities in Korea. The successful candidate will work closely with global sponsors, investors, local partners, lenders, legal counsel and technical advisors to convert attractive market opportunities into executable transactions.": "한국 내 데이터센터 투자 기회에 대한 딜 발굴, 투자 대상 선별, 재무 분석, 투자자 협상, 법률 문서 검토 및 거래 실행을 주도할 투자형 인재를 찾습니다. 글로벌 스폰서, 투자자, 로컬 파트너, 금융기관 등과 협업하여 유망한 시장 기회를 실행 가능한 거래로 전환하는 역할입니다.",
    "Source data center investment opportunities and build a practical market map": "데이터센터 투자 기회 발굴 및 시장 매핑",
    "Screen opportunities and prepare deal screening memos": "투자 대상 선별 및 초기 검토(스크리닝)",
    "Build financial models, conduct IRR analysis, and develop investment theses": "재무모델링, IRR 분석 및 투자논리 수립",
    "Lead investor negotiations and structure transaction terms": "투자자 협상 및 거래 구조화",
    "Review legal documents and negotiate commercial terms": "법률 문서 검토 및 상업조건 협상",
    "Manage transaction execution from screening through definitive documentation": "거래 실행 관리(실사~계약 체결)",
    "7–12+ years of experience in PE, real estate/infrastructure investment, investment banking, project finance, or data center development": "PE, 부동산/인프라 투자, IB, 프로젝트파이낸싱, 데이터센터 개발 등 7~12년 이상 경력",
    "Proven ability to originate, screen, analyze, negotiate and execute investment opportunities": "투자기회 발굴·분석·협상·실행 역량",
    "Strong financial modeling and valuation skills (IRR, underwriting, sensitivity analysis, debt/equity structuring)": "IRR 분석, 밸류에이션, Debt/Equity 구조화 등 재무모델링 역량",
    "Experience negotiating with investors, JV partners, or other capital providers": "투자자, JV 파트너 등과의 협상 경험",
    "Experience reviewing commercial terms in legal documents (term sheets, JV agreements, etc.)": "Term Sheet, JV 계약 등 법률문서 상업조건 검토 경험",
    "Understanding of data center development economics (land, power, permitting, etc.)": "데이터센터 개발 경제성(토지, 전력, 인허가 등)에 대한 이해",
    "Excellent Korean and English communication skills": "한국어와 영어 모두 능숙한 커뮤니케이션 능력",
    "Prior experience at a real estate PE fund, infrastructure fund, sovereign wealth fund, investment bank, developer, or data center company": "부동산 PEF, 인프라펀드, 국부펀드, IB, 개발사, 데이터센터사 근무 경험",
    "Direct exposure to data center investment, hyperscale leasing, power procurement, or project financing": "데이터센터/하이퍼스케일 임대, 전력 확보, 개발 Underwriting 직접 경험",
    "Existing network among Korean developers, landowners, or financial institutions": "국내 개발사, 토지주, 금융기관 등 네트워크",
    "Experience working with global sponsors or foreign capital investing into Korea": "글로벌 스폰서 또는 해외자본 관련 업무 경험",
    "We are seeking a Senior Mechanical & Electrical Engineer with direct experience in designing and delivering large-scale infrastructure projects. This role requires a strong background in mechanical and electrical system design, construction execution, and commissioning (Cx), along with the ability to collaborate across disciplines and communicate effectively in English with global stakeholders.": "대규모 인프라 프로젝트의 설계와 수행 경험을 보유한 시니어 기계·전기 엔지니어를 찾습니다. 기계·전기 시스템 설계, 시공 수행, 커미셔닝(Cx)에 대한 탄탄한 경험과 함께 다양한 분야와 협업하고 글로벌 이해관계자와 영어로 효과적으로 소통할 수 있어야 합니다.",
    "Design and review mechanical systems including HVAC, piping, cooling, and fire protection for data center facilities": "데이터센터 시설의 HVAC, 배관, 냉각, 소방 등 기계 시스템 설계 및 검토",
    "Design and review electrical single line drawings including GENSET, Loadbank, UPS/BATT, MV/LV ATS, containments, power supply and fire-alarm protection": "GENSET, Loadbank, UPS/BATT, MV/LV ATS, containment, 전원 공급, 화재 경보를 포함한 전기 단선도 설계 및 검토",
    "Apply BIM tools (e.g., Revit, AutoCAD) to produce and manage design documentation": "BIM 도구(Revit, AutoCAD 등)를 활용한 설계 문서 작성 및 관리",
    "Provide technical support during construction and commissioning phases": "시공 및 커미셔닝 단계의 기술 지원",
    "Lead vendor and consultant coordination to ensure design compliance and project alignment": "설계 적합성과 프로젝트 정합성 확보를 위한 벤더 및 컨설턴트 조율",
    "Understand and apply Computational Fluid Dynamics (CFD) principles to airflow, heat distribution and cooling efficiency": "공기 흐름, 열 분포, 냉각 효율에 CFD 원리를 이해하고 적용",
    "Bachelor's degree or higher in Mechanical or Electrical Engineering": "기계 또는 전기공학 학사 이상",
    "Minimum 7 years of experience in large-scale infrastructure projects such as data centers, semiconductor facilities, or clean rooms": "데이터센터, 반도체 시설, 클린룸 등 대규모 인프라 프로젝트 7년 이상 경험",
    "Direct involvement in mechanical and electrical system design and execution": "기계 및 전기 시스템 설계와 수행 직접 경험",
    "Practical experience using BIM tools such as Revit, AutoCAD, or Navisworks": "Revit, AutoCAD, Navisworks 등 BIM 도구 실무 경험",
    "Experience in project management roles (PM or CM), including scheduling, budgeting, and vendor coordination": "일정, 예산, 벤더 조율을 포함한 PM 또는 CM 역할 경험",
    "Hands-on experience in data center construction and commissioning (Cx)": "데이터센터 시공 및 커미셔닝(Cx) 실무 경험",
    "Strong English communication skills for technical discussions, documentation, and client interaction": "기술 논의, 문서 작성, 고객 커뮤니케이션을 위한 영어 소통 능력",
    "We are seeking an experienced Mechanical Engineer to lead design review and construction oversight of data center mechanical systems, including HVAC, piping, cooling, and fire protection. This role spans the full project lifecycle — from pre-construction Technical Due Diligence and design value engineering through commissioning — and includes technical collaboration on airflow, thermal distribution, and cooling performance based on a foundational understanding of Computational Fluid Dynamics (CFD), as well as coordination with domestic and international CSPs and clients.": "데이터센터 기계설비(HVAC, 배관, 냉각, 소방 등)의 설계 검토와 시공 감리를 주도할 기계 엔지니어를 찾습니다. 착공 전 Technical DD와 설계 VE부터 시운전(Commissioning)까지 프로젝트 전 단계를 책임지며, 전산유체역학(CFD) 기본 개념을 바탕으로 데이터센터 내 공기 흐름·열 분포·냉각 성능 관련 기술 협업 및 국내외 CSP/발주처와의 기술 협의를 담당하는 역할입니다.",
    "Design and review of data center mechanical systems (HVAC, piping, cooling, fire protection, etc.)": "데이터센터 기계설비(HVAC, 배관, 냉각, 소방 등) 설계·검토",
    "Pre-construction Technical DD, design VE, and CAPEX optimization": "착공 전 Technical DD, 설계 VE, CAPEX 최적화",
    "Mechanical construction process management and quality control during the construction phase": "시공 단계 기계 공정 관리 및 품질 관리",
    "Commissioning planning and on-site support": "시운전(Commissioning) 계획 수립 및 현장 지원",
    "Technical coordination with domestic and international CSPs/clients": "국내외 CSP/발주처 기술 협의 대응",
    "Foundational understanding of Computational Fluid Dynamics (CFD) as applied to airflow, thermal distribution, and cooling performance in data centers, and technical collaboration with CFD service providers": "데이터센터 내 공기 흐름·열 분포·냉각 성능에 적용되는 전산유체역학(CFD) 기본 개념 이해 및 CFD 수행업체와의 기술 협업",
    "7–15 years of relevant experience": "경력 7년 이상 ~ 15년 이하",
    "Bachelor's degree or higher in Mechanical Engineering or a related field": "기계공학 또는 관련 전공 학사 이상",
    "Hands-on experience in HVAC and piping design/construction": "HVAC 및 배관 설계·시공 직접 수행 경험",
    "Experience in mechanical engineering for data centers or large-scale infrastructure (e.g., semiconductor cleanrooms)": "데이터센터·대형 인프라(반도체 클린룸 등) 기계 분야 유경험자",
    "Experience with BIM tools (Revit, AutoCAD, Navisworks)": "BIM 도구(Revit, AutoCAD, Navisworks) 활용 경험",
    "PM/CM experience (schedule, budget, and vendor management)": "PM/CM 경험(일정·예산·협력사 관리)",
    "Ability to write technical documents and communicate in English": "영어 기술 문서 작성 및 커뮤니케이션 가능",
    "Willingness and ability to travel overseas": "해외 출장 가능자",
    "We are seeking an experienced Electrical Engineer to lead design review and construction oversight of data center electrical systems, including substations, UPS, generators, and switchgear. This role spans the full project lifecycle — from pre-construction Technical Due Diligence and design value engineering through commissioning — and requires close technical coordination with domestic and international CSPs and clients.": "데이터센터 전기 시스템(수변전, UPS, 발전기, 배전반 등)의 설계 검토와 시공 감리를 주도할 전기 엔지니어를 찾습니다. 착공 전 Technical DD와 설계 VE부터 시운전(Commissioning)까지 프로젝트 전 단계에 걸쳐 기술적 완성도를 책임지며, 국내외 CSP 및 발주처와의 기술 협의를 담당하는 역할입니다.",
    "Design and review of data center electrical systems (substations, UPS, generators, switchgear, etc.)": "데이터센터 전기 시스템 설계 및 검토(수변전, UPS, 발전기, 배전반 등)",
    "Electrical construction supervision and quality control during the construction phase": "시공 단계 전기 공정 감리 및 품질 관리",
    "Bachelor's degree or higher in Electrical Engineering or a related field": "전기공학 또는 관련 전공 학사 이상",
    "Experience in the electrical field for data centers or large-scale infrastructure": "데이터센터, 대형 인프라 전기 분야 유경험",
    "Hands-on experience with ETAP power modeling and fault analysis": "ETAP 전력 모델링, 고장 분석 실무 경험",
    "01 — Value": "01 — 가치",
    "02 — Value": "02 — 가치",
    "03 — Value": "03 — 가치",
    "04 — Value": "04 — 가치",
    "Professionals who take ownership and responsibility to achieve company goals. We seek individuals who treat every project as their own.": "회사 목표 달성을 위해 주인의식과 책임감을 갖는 전문가. 모든 프로젝트를 자신의 일처럼 대하는 인재를 찾습니다.",
    "Professionals who continuously develop their expertise through learning and experience. Growth is not optional — it's part of the job.": "학습과 경험을 통해 전문성을 지속적으로 키우는 전문가. 성장은 선택이 아니라 업무의 일부입니다.",
    "Professionals who focus on both process and results to deliver the best outcomes. We value action, discipline, and follow-through.": "과정과 결과 모두에 집중해 최상의 성과를 만드는 전문가. 실행, 원칙, 완결성을 중요하게 생각합니다.",
    "Professionals who build strong teamwork through open communication and collaboration. Together, we build more than we could alone.": "열린 소통과 협업으로 강한 팀워크를 만드는 전문가. 함께할 때 더 큰 성과를 만듭니다.",
    "Have a project in mind or facing a critical challenge? Let's connect — we bring purpose-driven solutions, guided by expertise and integrity.": "구상 중인 프로젝트가 있거나 중요한 과제를 마주하고 계신가요? 전문성과 신뢰를 바탕으로 목적에 맞는 솔루션을 함께 찾겠습니다.",
    "Seoul Office": "서울 오피스",
    "9F, 114 Bongeunsa-ro, Gangnam-gu, Seoul, Republic of Korea": "서울특별시 강남구 봉은사로 114, 9층",
    "🚗 Parking Information": "🚗 주차안내",
    "Please use the Yeoksam-dong Nadaeji 3 Parking Lot. (615 Yeoksam-dong, Gangnam-gu, Seoul)": "역삼동 나대지 3 주차장 이용 (서울특별시 강남구 역삼동 615)",
    "Yongin Office": "용인 오피스",
    "3F, 24 Deokseongsandan 2-ro 50beon-gil, Idong-eup, Cheoin-gu, Yongin-si, Gyeonggi-do, Republic of Korea": "경기도 용인시 처인구 이동읍 덕성산단2로50번길 24, 3층",
    "Connect with us →": "LinkedIn에서 연결하기 →",
    "Business Hours": "운영 시간",
    "Weekdays 09:00 - 18:00 (KST)": "평일 09:00 - 18:00 (KST)",
    "For project inquiries, investment partnerships, hiring, or general questions, our team will respond within 1-2 business days.": "프로젝트 문의, 투자 파트너십, 채용, 일반 문의에 대해 영업일 기준 1~2일 이내에 답변드리겠습니다.",
    "Full Name *": "이름 *",
    "Your name": "이름",
    "회사 name (optional)": "회사명(선택)",
    "Email *": "이메일 *",
    "Phone": "연락처",
    "Inquiry Type *": "문의 유형 *",
    "Please select": "선택해 주세요",
    "데이터센터 개발 Consulting": "데이터센터 개발 컨설팅",
    "설계 엔지니어링 Consulting": "설계 엔지니어링 컨설팅",
    "Colocation and 운영 관리": "코로케이션 및 운영 관리",
    "Investment Partnership": "투자 파트너십",
    "채용 Inquiry": "채용 문의",
    "Other": "기타",
    "Project Scale / Scope": "프로젝트 규모 / 범위",
    "Example: 40MW IDC development (optional)": "예: 40MW IDC 개발(선택)",
    "Message *": "문의 내용 *",
    "Please share your inquiry in detail.": "문의 내용을 자세히 작성해 주세요.",
    "Send Inquiry →": "문의 보내기 →",
    "Thank you. Our team will contact you shortly.": "감사합니다. 담당자가 곧 연락드리겠습니다.",
    "We could not send your inquiry. Please try again or email enquiry@nfd.kr.": "문의 전송에 실패했습니다. 다시 시도하시거나 enquiry@nfd.kr로 이메일을 보내주세요.",
    "Submission failed: ": "전송 실패: ",
    "General Inquiry": "일반 문의",
    "* Required fields": "* 필수 입력 항목",
    "뉴스 & Insights": "뉴스 & 인사이트",
    "Latest 뉴스": "최신 뉴스",
    "Recent updates": "최근 소식",
    "Jul 25, 2025": "2025년 7월 25일",
    "Sep 24, 2025": "2025년 9월 24일",
    "An update on new strategic partnerships and the kickoff of additional large-scale data center developments.": "새로운 전략적 파트너십과 추가 대규모 데이터센터 개발 착수 소식입니다.",
    "NFD Korea continues to grow as a trusted business partner in data center development and operations consulting, backed by technical expertise and practical execution.": "NFD Korea는 기술 전문성과 실질적인 실행력을 바탕으로 데이터센터 개발 및 운영 컨설팅 분야의 신뢰받는 비즈니스 파트너로 성장하고 있습니다.",
    "Large-scale hyperscale programs including Yongin Deokseong-ri IDC, Ansan IDC, and Dangjin IDC are progressing steadily. In particular, Yongin Deokseong-ri IDC is setting a new benchmark in the domestic market with a design PUE of 1.33.": "용인 덕성리 IDC, 안산 IDC, 당진 IDC 등 대규모 하이퍼스케일 프로그램이 안정적으로 진행되고 있습니다. 특히 용인 덕성리 IDC는 design PUE 1.33을 바탕으로 국내 시장의 새로운 기준을 제시하고 있습니다.",
    "Interest from global CSPs remains strong, and collaboration with major domestic and international telecom operators continues to expand. NFD Korea will keep creating stronger outcomes and new opportunities through close partnership with clients and stakeholders.": "글로벌 CSP의 관심은 계속 높게 유지되고 있으며, 국내외 주요 통신사와의 협력도 확대되고 있습니다. NFD Korea는 고객 및 이해관계자와의 긴밀한 파트너십을 통해 더 강한 성과와 새로운 기회를 만들어가겠습니다.",
    "NFD Korea has strengthened its global network through a new partnership with a Taiwan-based IDC developer. This collaboration is expected to expand the company's presence across the Asia-Pacific data center development market.": "NFD Korea는 대만 기반 IDC 개발사와의 새로운 파트너십을 통해 글로벌 네트워크를 강화했습니다. 이번 협력은 아시아태평양 데이터센터 개발 시장에서 회사의 입지를 확대하는 계기가 될 것으로 기대됩니다.",
    "The first and second phases of Dangjin Songsan IDC have also officially moved forward. The program is planned as one of Korea's largest hyperscale data center campuses, designed to meet growing demand from global cloud service providers.": "당진 송산 IDC의 1단계와 2단계도 공식적으로 추진되고 있습니다. 이 프로그램은 글로벌 클라우드 서비스 제공자의 증가하는 수요에 대응하기 위한 국내 최대급 하이퍼스케일 데이터센터 캠퍼스로 계획되고 있습니다.",
    "Supported by its proprietary liquid cooling design capability, NFD Korea will continue delivering data center solutions optimized for high-density AI computing environments and help clients build resilient digital infrastructure through ongoing technical innovation.": "자체 액체냉각 설계 역량을 기반으로 NFD Korea는 고밀도 AI 컴퓨팅 환경에 최적화된 데이터센터 솔루션을 지속적으로 제공하고, 꾸준한 기술 혁신을 통해 고객의 견고한 디지털 인프라 구축을 지원하겠습니다.",
    "The latest updates from NFD Korea, along with perspective on the evolving data center industry.": "NFD Korea의 최신 소식과 데이터센터 산업 인사이트입니다.",
    "NFD Korea project development update": "NFD Korea 프로젝트 개발 현황 업데이트",
    "Read the latest progress across NFD Korea's data center development programs and current project milestones.": "NFD Korea의 데이터센터 개발 프로그램과 주요 프로젝트 마일스톤의 최신 진행 상황을 확인하세요.",
    "NFD Korea expands partnerships and launches new projects": "NFD Korea, 파트너십 확대 및 신규 프로젝트 착수",
    "A major update on active data center developments and current project milestones at NFD Korea.": "NFD Korea가 진행 중인 데이터센터 개발과 현재 프로젝트 마일스톤에 대한 주요 업데이트입니다.",
    "An update on broader global partnerships and the start of additional strategic data center developments.": "글로벌 파트너십 확대와 추가 전략적 데이터센터 개발 착수에 대한 소식입니다.",
    "We place our clients' value and business success first, delivering optimal strategies and solutions tailored to the data center industry. In a rapidly evolving digital infrastructure environment, we offer practical answers to the complex challenges faced by investors and clients.": "고객의 가치와 사업 성공을 최우선으로 생각하며 데이터센터 산업에 특화된 최적의 전략과 솔루션을 제공합니다. 빠르게 변화하는 디지털 인프라 환경에서 투자자와 고객이 마주한 복잡한 과제에 실질적인 해답을 제시합니다.",
    "Company launch and first major platform": "회사 출범 및 첫 주요 플랫폼 구축",
    "Company name (optional)": "회사명(선택)",
    "Backed by accumulated experience and a global network,": "축적된 경험과 글로벌 네트워크를 바탕으로",
    "Value": "가치",
    "Insights": "인사이트",
    "Learn More →": "자세히 보기 →",
    "STEP 01": "1단계",
    "STEP 02": "2단계",
    "STEP 03": "3단계",
    "STEP 04": "4단계",
    "Operations": "운영",
    "3 Core Development Services": "3대 핵심 개발 서비스",
    "Want to learn more about Development Consulting?": "개발 컨설팅이 더 궁금하신가요?",
    "Tenant-Tailored Services": "임차사 맞춤 서비스",
    "3 Core Operations Services": "3대 핵심 운영 서비스",
    "Data center-specific architectural planning and structural review. We provide comprehensive support including space planning that reflects operational efficiency and scalability, as well as fire safety and security circulation design.": "데이터센터에 특화된 건축 계획과 구조 검토를 수행합니다. 운영 효율과 확장성을 반영한 공간 계획은 물론 소방 안전과 보안 동선 설계까지 종합적으로 지원합니다.",
    "We operate an integrated management system covering electrical, mechanical, fire safety, security, and communications infrastructure. Dedicated specialists monitor facility status in real time and carry out maintenance across all disciplines.": "전기, 기계, 소방, 보안, 통신 인프라를 포괄하는 통합 관리 체계를 운영합니다. 전담 전문가가 시설 상태를 실시간으로 모니터링하고 분야별 유지보수를 수행합니다.",
    "We continuously analyze power, cooling, and space capacity to proactively respond to shifts in tenant demand. Through disciplined capacity planning and optimization, we sustain operational efficiency at all times.": "전력, 냉각, 공간 용량을 지속적으로 분석해 임차사 수요 변화에 선제적으로 대응합니다. 체계적인 용량 계획과 최적화를 통해 항상 운영 효율을 유지합니다.",
    "3 Core PM Strengths": "3대 핵심 PM 강점",
    "Cost estimation and budget planning": "공사비 산정 및 예산 계획",
    "Recruitment Inquiry": "채용 문의",
    "Careers Inquiry": "채용 문의",
    "News &amp; Insights": "뉴스 &amp; 인사이트",
    "News & Insights": "뉴스 & 인사이트",
    "Latest News": "최신 뉴스",
    "Advisory Projects": "자문 프로젝트",
    "04 — Operations Leasing": "04 — 운영 및 임대",
    "Operations Management Services.": "운영 관리 서비스.",
    "Now hiring: 2027 New Grad &amp; Experienced": "2027 신입·경력사원 채용 중",
    "Applications close Feb 28, 2027": "2027년 2월 28일까지 접수",
    "View posting": "공고 보기",
}

LANG_CSS = """
<style>
.n-lang{display:flex;align-items:center;gap:3px;margin-left:10px;border:1px solid var(--border,#DDE3EF);border-radius:7px;padding:3px;background:rgba(255,255,255,.72);flex-shrink:0}
.n-lang a{font-family:var(--ff-en,'DM Sans',sans-serif);font-size:12px;font-weight:700;line-height:1;color:var(--gray-t,#4A5568);padding:7px 9px;border-radius:5px;text-decoration:none}
.n-lang a.active{background:var(--navy,#1A2B52);color:#fff}
.n-toggle{display:none;align-items:center;justify-content:center;flex-direction:column;gap:5px;width:40px;height:40px;border:1px solid var(--border,#DDE3EF);border-radius:7px;background:#fff;color:var(--navy,#1A2B52);cursor:pointer;flex-shrink:0}
.n-toggle span{display:block;width:18px;height:2px;border-radius:2px;background:currentColor;transition:transform .2s,opacity .2s}
.n-toggle:hover{border-color:var(--blue,#1565C0);color:var(--blue,#1565C0)}
.n-toggle[aria-expanded="true"] span:nth-child(1){transform:translateY(7px) rotate(45deg)}
.n-toggle[aria-expanded="true"] span:nth-child(2){opacity:0}
.n-toggle[aria-expanded="true"] span:nth-child(3){transform:translateY(-7px) rotate(-45deg)}
.n-mobile-contact{display:none}
.n-menu>li .sub-menu{top:100%}
.n-menu>li.open .sub-menu{display:block}
@media(max-width:1024px){
  #nav{position:fixed}
  .n-lang{margin-left:auto}
  .n-cta{display:none}
  .n-toggle{display:flex}
  #nav .n-menu{
    display:none;position:absolute;top:70px;left:16px;right:16px;
    margin:0;padding:10px;list-style:none;flex-direction:column;align-items:stretch;gap:2px;
    background:rgba(255,255,255,.98);border:1px solid var(--border,#DDE3EF);border-radius:10px;
    box-shadow:0 18px 48px rgba(8,16,38,.14);z-index:120;
  }
  #nav.nav-open .n-menu{display:flex}
  #nav .n-menu>li{width:100%}
  #nav .n-mobile-contact{display:block}
  #nav .n-menu>li>a{width:100%;justify-content:space-between;padding:13px 14px;border-radius:7px;color:var(--navy,#1A2B52)}
  #nav .sub-menu{
    position:static;display:none;width:100%;min-width:0;margin:2px 0 6px;padding:5px;
    box-shadow:none;border:0;border-radius:8px;background:var(--off,#F4F7FB);
  }
  #nav .sub-menu a{padding:10px 14px;border-radius:6px;color:var(--gray-t,#4A5568)}
  #nav .n-menu>li.open .sub-menu{display:block}
}
html[lang="ko"] body{
  word-break:keep-all;
  overflow-wrap:break-word;
  line-height:1.76;
  letter-spacing:0;
}
html[lang="ko"] .hero-h1,
html[lang="ko"] .ph-h1,
html[lang="ko"] .h2,
html[lang="ko"] .ct-h1,
html[lang="ko"] .nd-title,
html[lang="ko"] .cv-hero-inner h1,
html[lang="ko"] .cta-band h2,
html[lang="ko"] .cs-body h2{
  letter-spacing:0 !important;
  font-weight:800 !important;
  line-height:1.26 !important;
}
html[lang="ko"] .hero-h1{font-size:64px !important;line-height:1.18 !important}
html[lang="ko"] .ph-h1{font-size:52px !important}
html[lang="ko"] .h2,
html[lang="ko"] .ct-h1,
html[lang="ko"] .nd-title{font-size:42px !important}
html[lang="ko"] .cv-hero-inner h1{font-size:60px !important}
html[lang="ko"] .cta-band h2{font-size:40px !important}
html[lang="ko"] p,
html[lang="ko"] .lead,
html[lang="ko"] .ph-sub,
html[lang="ko"] .hero-desc,
html[lang="ko"] .ct-sub,
html[lang="ko"] .nd-sub,
html[lang="ko"] .nd-body p,
html[lang="ko"] .jd-overview p,
html[lang="ko"] .jd-list li,
html[lang="ko"] .val-body p,
html[lang="ko"] .ii p,
html[lang="ko"] .kc p,
html[lang="ko"] .psc-body p,
html[lang="ko"] .svc-copy p,
html[lang="ko"] .pd-body p{
  line-height:1.88 !important;
  font-weight:400;
  letter-spacing:0;
}
html[lang="ko"] .n-menu a,
html[lang="ko"] .sub-menu a,
html[lang="ko"] .btn,
html[lang="ko"] .n-cta,
html[lang="ko"] .cf-btn{
  letter-spacing:0;
  line-height:1.35;
}
html[lang="ko"] .eyebrow span,
html[lang="ko"] .ct-tag,
html[lang="ko"] .val-num,
html[lang="ko"] .psc-num,
html[lang="ko"] .pd-tag,
html[lang="ko"] .nd-cat,
html[lang="ko"] .fg label{
  letter-spacing:.08em !important;
}
@media(max-width:768px){
  html[lang="ko"] body{font-size:15.5px}
  html[lang="ko"] .hero-h1{font-size:38px !important;line-height:1.24 !important}
  html[lang="ko"] .ph-h1{font-size:36px !important}
  html[lang="ko"] .h2,
  html[lang="ko"] .ct-h1,
  html[lang="ko"] .nd-title{font-size:30px !important}
  html[lang="ko"] .cv-hero-inner h1{font-size:36px !important;line-height:1.34 !important}
  html[lang="ko"] .cta-band h2{font-size:30px !important}
  html[lang="ko"] .ph-sub,
  html[lang="ko"] .hero-desc,
  html[lang="ko"] .lead,
  html[lang="ko"] .ct-sub,
  html[lang="ko"] .nd-sub{font-size:16px !important}
}
@media(max-width:480px){
  html[lang="ko"] .hero-h1{font-size:34px !important}
  html[lang="ko"] .ph-h1{font-size:32px !important}
  html[lang="ko"] .h2,
  html[lang="ko"] .ct-h1,
  html[lang="ko"] .nd-title{font-size:28px !important}
  html[lang="ko"] .cta-band h2{font-size:27px !important}
}
</style>
"""

LANG_SCRIPT = """
<script>
document.querySelectorAll('[data-lang-choice]').forEach((link)=>{
  link.addEventListener('click',()=>localStorage.setItem('nfd_lang',link.dataset.langChoice));
});
const nav = document.getElementById('nav');
const navToggle = document.querySelector('.n-toggle');
const setNavOpen = (open) => {
  if(!nav || !navToggle) return;
  nav.classList.toggle('nav-open', open);
  navToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
};
if(navToggle){
  navToggle.addEventListener('click', (event)=>{
    event.stopPropagation();
    setNavOpen(!nav.classList.contains('nav-open'));
  });
}
let navCloseTimer;
const closeOpenNavItems = (exceptItem) => {
  document.querySelectorAll('.n-menu>li.open').forEach((openItem)=>{
    if(openItem !== exceptItem) openItem.classList.remove('open');
  });
};
document.querySelectorAll('.n-menu>li').forEach((item)=>{
  if(!item.querySelector('.sub-menu')) return;
  item.addEventListener('mouseenter',()=>{
    if(window.innerWidth <= 1024) return;
    clearTimeout(navCloseTimer);
    closeOpenNavItems(item);
    item.classList.add('open');
  });
  item.addEventListener('mouseleave',()=>{
    if(window.innerWidth <= 1024) return;
    clearTimeout(navCloseTimer);
    navCloseTimer = setTimeout(()=>item.classList.remove('open'),180);
  });
});
document.querySelectorAll('.n-menu>li>a.has-sub').forEach((trigger)=>{
  trigger.addEventListener('click',(event)=>{
    event.preventDefault();
    const item = trigger.closest('li');
    const isOpen = item.classList.contains('open');
    clearTimeout(navCloseTimer);
    closeOpenNavItems(item);
    item.classList.toggle('open',!isOpen);
  });
});
document.addEventListener('click',(event)=>{
  if(!event.target.closest('#nav')) {
    closeOpenNavItems();
    setNavOpen(false);
  }
});
document.addEventListener('keydown',(event)=>{
  if(event.key === 'Escape'){
    closeOpenNavItems();
    setNavOpen(false);
  }
});
window.addEventListener('resize',()=>{
  if(window.innerWidth > 1024) setNavOpen(false);
});
</script>
"""


def render_template(template_name: str, values: dict[str, str]) -> str:
    text = (PARTIALS / template_name).read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    missing = re.findall(r"{{[^}]+}}", text)
    if missing:
        raise ValueError(f"Unresolved placeholders in {template_name}: {', '.join(sorted(set(missing)))}")
    return text


def active(value: bool) -> str:
    return "active" if value else ""


def page_href(lang: str, filename: str, placement: str) -> str:
    if lang == "en":
        if placement == "root":
            return f"en/{filename}"
        return filename if placement == "en" else f"../en/{filename}"
    return filename if placement == "root" else f"../{filename}"


def asset_url(path: str) -> str:
    if SITE_URL:
        return f"{SITE_URL}/{path}"
    return f"{SITE_BASE_PATH}/{path}"


def page_relative_href(filename: str, lang: str, placement: str) -> str:
    if lang == "en":
        return filename if placement == "en" else f"en/{filename}"
    return filename if placement == "root" else f"../{filename}"


def asset_relative_path(path: str, placement: str) -> str:
    return path if placement == "root" else f"../{path}"


def partial_values(lang: str, filename: str, placement: str) -> dict[str, str]:
    values = dict(LABELS[lang])
    values.update(
        {
            "filename": filename,
            "en_href": page_href("en", filename, placement),
            "ko_href": page_href("ko", filename, placement),
            "about_active": active(filename in ABOUT_PAGES),
            "services_active": active(filename in SERVICE_PAGES),
            "projects_active": active(filename == "projects.html"),
            "careers_active": active(filename in CAREERS_PAGES),
            "news_active": active(filename == "news.html" or filename.startswith("news-") or filename in LEGACY_PAGE_NAMES),
            "en_active": active(lang == "en"),
            "ko_active": active(lang == "ko"),
        }
    )
    return values


def replace_layout_partials(text: str, lang: str, filename: str, placement: str) -> str:
    values = partial_values(lang, filename, placement)
    header = render_template("header.html", values)
    footer = render_template("footer.html", values)
    text, header_count = re.subn(r'<nav\s+id="nav"[\s\S]*?</nav>', header, text, count=1)
    text, footer_count = re.subn(r'<footer[\s\S]*?</footer>', footer, text, count=1)
    if header_count != 1:
        raise ValueError(f"{filename}: expected one <nav id=\"nav\"> block, replaced {header_count}")
    if footer_count != 1:
        raise ValueError(f"{filename}: expected one <footer> block, replaced {footer_count}")
    return text


def rewrite_assets(text: str, nested: bool = True) -> str:
    if not nested:
        return text
    text = re.sub(r'((?:src|poster)=["\'])images/', r'\1../images/', text)
    text = re.sub(r'(url\(["\']?)images/', r'\1../images/', text)
    text = re.sub(r"((?:img|image|src)\s*:\s*['\"])images/", r"\1../images/", text)
    return text


def rewrite_html_links(text: str, placement: str) -> str:
    def repl(match):
        quote, href = match.group(1), match.group(2)
        if re.match(r'^(?:https?:|mailto:|tel:|#|/|\.\./)', href):
            return match.group(0)
        if placement == "root" and href.startswith("en/"):
            return match.group(0)
        if ".html" not in href:
            return match.group(0)
        base, frag = (href.split("#", 1) + [""])[:2]
        filename = Path(base).name
        suffix = f"#{frag}" if frag else ""
        return f'href={quote}{filename}{suffix}{quote}'

    return re.sub(r'href=(["\'])([^"\']+)\1', repl, text)


def translate_ko(text: str) -> str:
    for en, ko in sorted(KO_TEXT.items(), key=lambda item: len(item[0]), reverse=True):
        # Source formatting may wrap a sentence across several lines. Match
        # equivalent whitespace so those paragraphs receive the same translation.
        for source, translated in ((en, ko), (html.escape(en), html.escape(ko))):
            pattern = r"\s+".join(re.escape(part) for part in source.split())
            text = re.sub(pattern, lambda match: translated, text)
    return text


def page_title(text: str) -> str:
    match = re.search(r"<title>(.*?)</title>", text, re.I | re.S)
    if not match:
        return "NFD Korea"
    return re.sub(r"\s+", " ", match.group(1)).strip()


def seo_description(lang: str, filename: str) -> str:
    news_item = NEWS_BY_FILENAME.get(filename)
    if news_item:
        return news_item["summary"][lang]
    return SEO_DESCRIPTION.get(lang, {}).get(filename, DEFAULT_DESCRIPTION[lang])


def seo_json_ld(lang: str, filename: str, title: str, description: str) -> str:
    news_item = NEWS_BY_FILENAME.get(filename)
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{SITE_URL}/#organization",
                "name": "NFD Korea",
                "alternateName": ["NFDKorea", "nfdkorea", "NFD Korea Co., Ltd.", "엔에프디코리아"],
                "url": SITE_URL,
                "email": "enquiry@nfd.kr",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "9F, 114 Bongeunsa-ro",
                    "addressLocality": "Gangnam-gu",
                    "addressRegion": "Seoul",
                    "addressCountry": "KR",
                },
                "sameAs": ["https://www.linkedin.com/company/nfd-home"],
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "name": "NFD Korea",
                "alternateName": ["nfdkorea", "NFDKorea"],
                "url": SITE_URL,
                "publisher": {"@id": f"{SITE_URL}/#organization"},
                "inLanguage": "ko-KR" if lang == "ko" else "en",
            },
            {
                "@type": "WebPage",
                "@id": page_url(lang, filename),
                "url": page_url(lang, filename),
                "name": title,
                "description": description,
                "isPartOf": {"@id": f"{SITE_URL}/#website"},
                "about": {"@id": f"{SITE_URL}/#organization"},
                "inLanguage": "ko-KR" if lang == "ko" else "en",
            },
        ],
    }
    if news_item:
        data["@graph"].append(
            {
                "@type": "NewsArticle",
                "@id": page_url(lang, filename) + "#article",
                "headline": news_item["title"][lang],
                "description": news_item["summary"][lang],
                "datePublished": news_item["date"]["iso"],
                "dateModified": news_item["date"]["iso"],
                "image": [asset_url(news_item["image"]["detail"])],
                "mainEntityOfPage": {"@id": page_url(lang, filename)},
                "publisher": {"@id": f"{SITE_URL}/#organization"},
                "inLanguage": "ko-KR" if lang == "ko" else "en",
            }
        )
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def inject_head(text: str, lang: str, filename: str) -> str:
    text = re.sub(r'<html\b[^>]*>', f'<html lang="{lang}">', text, count=1)
    title = page_title(text)
    description = seo_description(lang, filename)
    meta = (
        f'\n<link rel="canonical" href="{page_url(lang, filename)}">\n'
        f'<link rel="alternate" hreflang="en" href="{page_url("en", filename)}">\n'
        f'<link rel="alternate" hreflang="ko" href="{page_url("ko", filename)}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{page_url("ko", filename)}">\n'
        f'<meta name="description" content="{html.escape(description, quote=True)}">\n'
        f'<meta name="keywords" content="{html.escape(SEO_KEYWORDS[lang], quote=True)}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="NFD Korea">\n'
        f'<meta property="og:title" content="{html.escape(title, quote=True)}">\n'
        f'<meta property="og:description" content="{html.escape(description, quote=True)}">\n'
        f'<meta property="og:url" content="{page_url(lang, filename)}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
        f'<script type="application/ld+json">{seo_json_ld(lang, filename, title, description)}</script>\n'
    )
    text = re.sub(r'(<meta name="viewport"[^>]*>)', r'\1' + meta, text, count=1)
    text = re.sub(r"[ \t]*</head>", LANG_CSS + "\n" + GOOGLE_ADS_TAG + "\n</head>", text, count=1)
    return text


def inject_language_script(text: str) -> str:
    text = re.sub(r"[ \t]*</body>", LANG_SCRIPT + "\n</body>", text, count=1)
    return text


def read_source(filename: str) -> str:
    source_path = SOURCE_DIR / filename
    if source_path.exists():
        return source_path.read_text(encoding="utf-8")
    return subprocess.run(
        ["git", "show", f"HEAD:{filename}"],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    ).stdout


def ensure_source_pages():
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    for filename in PAGE_NAMES:
        source_path = SOURCE_DIR / filename
        if source_path.exists():
            continue
        source_path.write_text(
            subprocess.run(
                ["git", "show", f"HEAD:{filename}"],
                cwd=ROOT,
                check=True,
                text=True,
                capture_output=True,
            ).stdout,
            encoding="utf-8",
        )


# Sections written in Korean already (the 2027 hiring posting). They are inserted after the
# English-to-Korean word replacement, so their text stays exactly as written.
PARTIAL_MARKERS = {"<!-- partial:careers-2027-posting -->": "careers-2027-posting.html"}


def insert_marked_partials(text: str) -> str:
    for marker, partial in PARTIAL_MARKERS.items():
        if marker in text:
            text = text.replace(marker, (PARTIALS / partial).read_text(encoding="utf-8"))
    return text


def build_page(filename: str, lang: str, placement: str) -> str:
    text = read_source(filename)
    if lang == "ko":
        text = translate_ko(text)
    text = insert_marked_partials(text)
    text = replace_layout_partials(text, lang, filename, placement)
    text = rewrite_assets(text, nested=placement != "root")
    text = rewrite_html_links(text, placement)
    text = inject_head(text, lang, filename)
    text = inject_language_script(text)
    return text


def news_items_sorted() -> list[dict]:
    return sorted(NEWS_ITEMS, key=lambda item: item["date"]["iso"], reverse=True)


def build_news_cards(lang: str, placement: str) -> str:
    cards = []
    for item in news_items_sorted():
        filename = item["filename"]
        image = asset_relative_path(item["image"]["card"], placement)
        cards.append(
            f"""    <a href="{html.escape(page_relative_href(filename, lang, placement))}" class="nc">
      <div class="nc-img">
        <div class="nc-img-in" style="background-image:url('{html.escape(image)}');"></div>
        <span class="nc-cat">{html.escape(item["category"][lang])}</span>
      </div>
      <div class="nc-body">
        <div class="nc-date">{html.escape(item["date"][lang])}</div>
        <h3>{html.escape(item["title"][lang])}</h3>
        <p>{html.escape(item["summary"][lang])}</p>
      </div>
    </a>"""
        )
    return "\n".join(cards)


def build_news_listing(lang: str, placement: str) -> str:
    text = build_page("news.html", lang, placement)
    cards = build_news_cards(lang, placement)
    replacement = f"""  <div class="news-grid r">
{cards}
  </div>
</div></section>"""
    text, count = re.subn(r'  <div class="news-grid r">[\s\S]*?</div>\s*</div></section>', replacement, text, count=1)
    if count != 1:
        raise ValueError("news.html: expected one news grid section")
    return text


def link_label(link: dict, lang: str) -> str:
    label = link["label"]
    if isinstance(label, dict):
        return label.get(lang) or label.get("en") or next(iter(label.values()))
    return label


def build_news_article(item: dict, lang: str, placement: str) -> str:
    filename = item["filename"]
    text = read_source("news-detail.html")
    title = f'{item["title"][lang]} – NFD Korea'
    text = re.sub(r"<title>.*?</title>", f"<title>{html.escape(title)}</title>", text, count=1, flags=re.I | re.S)
    back_label = "뉴스로 돌아가기" if lang == "ko" else "Back to News"
    news_label = "뉴스" if lang == "ko" else "News"
    detail_image = asset_relative_path(item["image"]["detail"], placement)
    paragraphs = "\n        ".join(f"<p>{html.escape(paragraph)}</p>" for paragraph in item["body"][lang])
    links_label = "관련 링크" if lang == "ko" else "Related Links"
    links = item.get("links", [])
    links_section = ""
    if links:
        link_items = "\n          ".join(
            f'<li><a href="{html.escape(link["url"], quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(link_label(link, lang))} ↗</a></li>'
            for link in links
        )
        links_section = f"""
      <div class="nd-links">
        <h2>{html.escape(links_label)}</h2>
        <ul class="nd-link-list">
          {link_items}
        </ul>
      </div>"""
    article_body = paragraphs + links_section
    section = f"""<section class="sec" style="margin-top:70px;"><div class="sec-inner"><article class="nd-wrap r">
  <a href="{html.escape(page_relative_href("news.html", lang, placement))}" class="nd-back">← {html.escape(back_label)}</a>
  <div class="nd-meta"><span class="nd-cat">{html.escape(item["category"][lang])}</span><span class="nd-date">{html.escape(item["date"][lang])}</span></div>
  <h1 class="nd-title">{html.escape(item["title"][lang])}</h1>
  <p class="nd-sub">{html.escape(item["subtitle"][lang])}</p>
  <div class="nd-img"><img src="{html.escape(detail_image)}" alt="{html.escape(item["title"][lang])}" style="width:100%;height:100%;object-fit:cover;" onerror="this.style.background='linear-gradient(135deg,#0D1A36,#243C73)';this.removeAttribute('src')"></div>
  <div class="nd-body">
        {article_body}
  </div>
</article></div></section>"""
    text, count = re.subn(r'<section class="sec" style="margin-top:70px;">[\s\S]*?</section>', section, text, count=1)
    if count != 1:
        raise ValueError("news-detail.html: expected one article section")
    text = re.sub(r'\n<script>\s*const NEWS = \{[\s\S]*?</script>', "", text, count=1)
    text = text.replace('style="color:rgba(255,255,255,.75)">News</span>', f'style="color:rgba(255,255,255,.75)">{html.escape(news_label)}</span>')
    text = replace_layout_partials(text, lang, filename, placement)
    text = rewrite_assets(text, nested=placement != "root")
    text = rewrite_html_links(text, placement)
    text = inject_head(text, lang, filename)
    text = inject_language_script(text)
    return text


def legacy_news_detail_page(lang: str, placement: str) -> str:
    target = page_relative_href("news.html", lang, placement)
    canonical = page_url(lang, "news.html")
    title = "뉴스 – NFD Korea" if lang == "ko" else "News – NFD Korea"
    message = "뉴스 목록으로 이동합니다." if lang == "ko" else "Redirecting to news."
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="canonical" href="{canonical}">
<meta http-equiv="refresh" content="0; url={html.escape(target)}">
<title>{html.escape(title)}</title>
<script>location.replace("{html.escape(target)}" + location.search + location.hash);</script>
{GOOGLE_ADS_TAG}
</head>
<body>
<p>{html.escape(message)} <a href="{html.escape(target)}">{html.escape(title)}</a></p>
</body>
</html>
"""


def root_stub(filename: str, title: str) -> str:
    safe_title = html.escape(title)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex,follow">
<link rel="alternate" hreflang="en" href="{page_url("en", filename)}">
<link rel="alternate" hreflang="ko" href="{page_url("ko", filename)}">
<link rel="alternate" hreflang="x-default" href="{page_url("ko", filename)}">
<title>{safe_title}</title>
<script>
(function(){{
  var page = "{filename}";
  var saved = localStorage.getItem("nfd_lang");
  var browser = (navigator.languages && navigator.languages[0]) || navigator.language || "";
  var tz = "";
  try {{ tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; }} catch(e) {{}}
  var lang = saved || (/^ko\\b/i.test(browser) || tz === "Asia/Seoul" ? "ko" : "en");
  if (lang !== "ko" && lang !== "en") lang = "en";
  location.replace("./" + lang + "/" + page + location.search + location.hash);
}}());
</script>
</head>
<body>
<p>Redirecting to <a href="./en/{filename}">English</a> / <a href="./ko/{filename}">Korean</a>.</p>
</body>
</html>
"""


def page_url(lang: str, filename: str) -> str:
    if lang == "ko":
        if filename == "index.html":
            return f"{SITE_URL}/" if SITE_URL else f"{SITE_BASE_PATH}/"
        return f"{SITE_URL}/{filename}" if SITE_URL else f"{SITE_BASE_PATH}/{filename}"
    if SITE_URL:
        return f"{SITE_URL}/{lang}/{filename}"
    return f"{SITE_BASE_PATH}/{lang}/{filename}"


def generate_sitemap() -> str:
    urls = []
    for filename in SITEMAP_PAGE_NAMES:
        for lang in ("en", "ko"):
            urls.append(
                f"""  <url>
    <loc>{html.escape(page_url(lang, filename))}</loc>
    <xhtml:link rel="alternate" hreflang="en" href="{html.escape(page_url("en", filename))}" />
    <xhtml:link rel="alternate" hreflang="ko" href="{html.escape(page_url("ko", filename))}" />
    <xhtml:link rel="alternate" hreflang="x-default" href="{html.escape(page_url("ko", filename))}" />
  </url>"""
            )
    body = "\n".join(urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:xhtml="http://www.w3.org/1999/xhtml">
{body}
</urlset>
"""


def generate_robots() -> str:
    sitemap_url = f"{SITE_URL}/sitemap.xml" if SITE_URL else f"{SITE_BASE_PATH}/sitemap.xml"
    return f"""User-agent: *
Allow: /

User-agent: Yeti
Allow: /

Sitemap: {sitemap_url}
"""


def copy_public_files():
    if not PUBLIC_DIR.exists():
        return
    for source in PUBLIC_DIR.rglob("*"):
        if not source.is_file():
            continue
        relative = source.relative_to(PUBLIC_DIR)
        target = OUTPUT_DIR / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)


def main():
    ensure_source_pages()
    if OUTPUT_DIR.exists():
        shutil.rmtree(OUTPUT_DIR)
    for lang in ("en", "ko"):
        (OUTPUT_DIR / lang).mkdir(parents=True, exist_ok=True)
    for filename in PAGE_NAMES:
        if filename in LEGACY_PAGE_NAMES:
            continue
        if filename == "news.html":
            (OUTPUT_DIR / "en" / filename).write_text(build_news_listing("en", "en"), encoding="utf-8")
            (OUTPUT_DIR / "ko" / filename).write_text(build_news_listing("ko", "ko"), encoding="utf-8")
            continue
        (OUTPUT_DIR / "en" / filename).write_text(build_page(filename, "en", "en"), encoding="utf-8")
        (OUTPUT_DIR / "ko" / filename).write_text(build_page(filename, "ko", "ko"), encoding="utf-8")

    for filename in PAGE_NAMES:
        if filename in LEGACY_PAGE_NAMES:
            continue
        if filename == "news.html":
            (OUTPUT_DIR / filename).write_text(build_news_listing("ko", "root"), encoding="utf-8")
            continue
        (OUTPUT_DIR / filename).write_text(build_page(filename, "ko", "root"), encoding="utf-8")

    for item in NEWS_ITEMS:
        filename = item["filename"]
        (OUTPUT_DIR / "en" / filename).write_text(build_news_article(item, "en", "en"), encoding="utf-8")
        (OUTPUT_DIR / "ko" / filename).write_text(build_news_article(item, "ko", "ko"), encoding="utf-8")
        (OUTPUT_DIR / filename).write_text(build_news_article(item, "ko", "root"), encoding="utf-8")

    (OUTPUT_DIR / "en" / "news-detail.html").write_text(legacy_news_detail_page("en", "en"), encoding="utf-8")
    (OUTPUT_DIR / "ko" / "news-detail.html").write_text(legacy_news_detail_page("ko", "ko"), encoding="utf-8")
    (OUTPUT_DIR / "news-detail.html").write_text(legacy_news_detail_page("ko", "root"), encoding="utf-8")

    if (ROOT / "images").exists():
        shutil.copytree(ROOT / "images", OUTPUT_DIR / "images")
    (OUTPUT_DIR / ".nojekyll").write_text("", encoding="utf-8")
    (OUTPUT_DIR / "CNAME").write_text("www.nfd.kr\n", encoding="utf-8")
    (OUTPUT_DIR / "sitemap.xml").write_text(generate_sitemap(), encoding="utf-8")
    (OUTPUT_DIR / "robots.txt").write_text(generate_robots(), encoding="utf-8")
    copy_public_files()


if __name__ == "__main__":
    main()
