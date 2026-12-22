"""
Demonstration University Knowledge Base for Quill.

All institutional policies, dates, percentages, and contact points in this default dataset
belong to the fictional "Aurelia University (Demonstration Knowledge Base)" and are clearly
marked as demonstration sample data unless verified or replaced by an administrator.
"""

from __future__ import annotations

DEMO_DISCLAIMER = (
    "> *Demonstration Policy Notice: This response reflects sample data from the "
    "Aurelia University Demonstration Knowledge Base. Verify against official institutional "
    "notices before making formal academic or financial decisions.*"
)

CATEGORIES_SEED = [
    {
        "name": "Admissions",
        "description": "Application timelines, eligibility criteria, entrance exams, document verification, transfers, and fee refunds.",
        "color": "#0F766E",
        "icon": "GraduationCap",
        "display_order": 1,
    },
    {
        "name": "Academics",
        "description": "Credit framework, attendance norms, course registration, CGPA grading, minors, and academic calendars.",
        "color": "#0D9488",
        "icon": "BookOpen",
        "display_order": 2,
    },
    {
        "name": "Examinations",
        "description": "Hall tickets, evaluation weightage, re-evaluation, supplementary exams, transcripts, and convocation.",
        "color": "#0369A1",
        "icon": "FileCheck2",
        "display_order": 3,
    },
    {
        "name": "Scholarships",
        "description": "Merit awards, need-based aid, assistantships, renewal criteria, fee installments, and education loans.",
        "color": "#B45309",
        "icon": "Award",
        "display_order": 4,
    },
    {
        "name": "Internships",
        "description": "Summer internships, NOC approvals, credit transfer, evaluation rubrics, and PPO conversions.",
        "color": "#047857",
        "icon": "Briefcase",
        "display_order": 5,
    },
    {
        "name": "Placements",
        "description": "Campus recruitment eligibility, training, dream offers, verification, and alumni career pathways.",
        "color": "#1D4ED8",
        "icon": "Building2",
        "display_order": 6,
    },
    {
        "name": "Campus Facilities",
        "description": "Library access, campus Wi-Fi, hostels, dining halls, medical clinic, sports complex, and GPU labs.",
        "color": "#4338CA",
        "icon": "Landmark",
        "display_order": 7,
    },
    {
        "name": "Student Services",
        "description": "ID cards, ERP portal, certificates, counseling, grievance redressal, clubs, and emergency support.",
        "color": "#0F766E",
        "icon": "LifeBuoy",
        "display_order": 8,
    },
]


def _faq(
    id: str,
    category: str,
    question: str,
    answer: str,
    keywords: list[str],
    variations: list[str],
    source: str | None = None,
) -> dict:
    return {
        "id": id,
        "category": category,
        "question": question,
        "answer": f"{answer.strip()}\n\n{DEMO_DISCLAIMER}",
        "keywords": keywords,
        "variations": variations,
        "source": source or f"Aurelia University Demo Handbook — {category} (Sample Data)",
        "is_demo": True,
        "is_verified": False,
        "language": "en",
    }


UNIVERSITY_FAQS: list[dict] = [
    # =========================================================================
    # 1. ADMISSIONS (14 FAQs)
    # =========================================================================
    _faq(
        "adm-01",
        "Admissions",
        "What are the eligibility criteria for undergraduate engineering and science admissions?",
        """For **Undergraduate (UG)** admission into B.Tech and B.Sc (Honours) programs at Aurelia University (Demo):

- **Academic Qualification:** Completion of 10+2 (or equivalent) with Physics and Mathematics as mandatory subjects, plus Chemistry, Computer Science, or Biology.
- **Minimum Aggregate:** At least **60% aggregate marks** (55% for reserved demonstration categories) in qualifying board examinations.
- **Entrance Score:** A valid score in the Aurelia Scholastic Aptitude Test (**ASAT**) or recognized national entrance exams.
- **Age Criteria:** Applicants should be at least 17 years old as of December 31 of the admission year.""",
        ["ug", "undergraduate", "eligibility", "btech", "bsc", "10+2", "minimum marks", "asat", "criteria"],
        [
            "Can I apply for BTech with 60 percent in 12th?",
            "What is the eligibility for undergraduate admission?",
            "Minimum marks needed for UG programs",
            "Do I need Physics and Maths for engineering admission?",
        ],
    ),
    _faq(
        "adm-02",
        "Admissions",
        "When do application deadlines close for Fall and Spring intake?",
        """Aurelia University (Demo) operates two primary admission cycles each academic year:

- **Fall Intake (August start):** Regular applications open **January 15** and close **May 31**. Early-decision applications close **March 15**.
- **Spring Intake (January start, select PG programs only):** Applications open **September 1** and close **November 15**.
- Late submissions may be considered under rolling waitlist review for up to 10 days after the deadline if seats remain open.""",
        ["deadline", "admission dates", "fall intake", "spring intake", "last date", "apply", "schedule"],
        [
            "What is the last date to submit the admission form?",
            "When does Fall admission close?",
            "Application timeline for upcoming intake",
            "Is Spring admission available?",
        ],
    ),
    _faq(
        "adm-03",
        "Admissions",
        "Which documents are required during admission verification?",
        """Applicants must upload digital scans online and present **original documents** during physical reporting:

1. Class 10 and Class 12 mark sheets and passing certificates (plus Bachelor's degree transcripts for PG applicants).
2. Official Transfer Certificate (**TC**) or Migration Certificate from the previous institution.
3. National/University entrance examination scorecard.
4. Government-issued photo ID (Passport, Aadhaar, or National ID).
5. Four recent passport-sized photographs and anti-ragging undertaking form.
6. Category, income, or disability certificates if claiming quota or financial aid.""",
        ["documents", "verification", "marksheet", "migration", "transfer certificate", "tc", "reporting", "checklist"],
        [
            "What paperwork do I need to bring for admission?",
            "Document checklist for physical reporting",
            "Is migration certificate mandatory during enrollment?",
            "Documents needed after getting an offer letter",
        ],
    ),
    _faq(
        "adm-04",
        "Admissions",
        "How do I check my application status and merit list results?",
        """You can track your admission progress live on the **Admissions Portal**:

- Log in at `admissions.aurelia.edu.example` using your registered email and Application ID (e.g., `AU-2026-XXXX`).
- Navigate to **My Applications > Status Tracker** to view stages: *Submitted -> Under Review -> Shortlisted -> Offer Released*.
- Merit lists are published in three rounds, and shortlisted candidates receive automated email and SMS notifications.""",
        ["application status", "track", "merit list", "offer letter", "portal", "result", "shortlisted"],
        [
            "Where can I see if my admission is approved?",
            "How to check merit list results?",
            "Track my application progress online",
            "Did I get shortlisted for admission?",
        ],
    ),
    _faq(
        "adm-05",
        "Admissions",
        "Does the university accept lateral entry or credit transfer students?",
        """Yes. **Lateral Entry** and **Inter-University Credit Transfers** are supported on a seat-availability basis:

- **Diploma to B.Tech (2nd Year Lateral Entry):** Candidates with a 3-year accredited engineering diploma and at least **60%** aggregate may enter Semester 3 directly.
- **Credit Transfer:** Students from accredited universities with a minimum **7.0 CGPA** and no disciplinary record can request syllabus mapping for up to **50% of total program credits**.""",
        ["lateral entry", "transfer", "credit transfer", "diploma", "second year", "migrate"],
        [
            "Can I transfer from another college mid-degree?",
            "Is diploma lateral entry into 2nd year BTech allowed?",
            "How many credits can be transferred from another university?",
            "Mid-program university migration rules",
        ],
    ),
    _faq(
        "adm-06",
        "Admissions",
        "What is the admission fee refund and seat withdrawal policy?",
        """In alignment with standard higher-education refund norms (Demonstration Policy):

- **15 days or more before classes begin:** **100% refund** of tuition and security deposit (minus a nominal administrative processing fee capped at ₹1,000 / USD 15).
- **1 to 14 days before classes begin:** **90% refund** of tuition fees plus 100% caution deposit.
- **Within 15 days after classes begin:** **80% refund** of tuition fees.
- **After 30 days of classes:** Tuition is non-refundable; refundable security deposits are returned after clearance.""",
        ["refund", "withdrawal", "cancel admission", "fee return", "seat cancellation", "caution deposit"],
        [
            "If I cancel my admission will I get my fees back?",
            "How to withdraw my seat and claim refund?",
            "Admission cancellation fee deduction rules",
            "Can I get a tuition refund before classes start?",
        ],
    ),
    _faq(
        "adm-07",
        "Admissions",
        "Are international students eligible to apply and what exams are required?",
        """International and NRI applicants are welcome across all UG, PG, and Doctoral programs:

- **Academic Equivalence:** Completion of Grade 12 (A-Levels, IB, AP, or equivalent national curriculum) recognized by the Admissions Equivalence Committee.
- **English Proficiency:** **IELTS (6.5+)**, **TOEFL iBT (80+)**, or proof that prior schooling was conducted entirely in English.
- **Entrance Waiver:** International applicants with SAT scores (1200+) or strong high-school transcripts may request an **ASAT** entrance waiver.""",
        ["international", "nri", "foreign students", "ielts", "toefl", "sat", "equivalence"],
        [
            "How can foreign nationals apply to the university?",
            "Is IELTS or TOEFL mandatory for international admission?",
            "Do international students have to write the entrance exam?",
            "Admission process for NRI applicants",
        ],
    ),
    _faq(
        "adm-08",
        "Admissions",
        "Is an application fee waiver available for economically disadvantaged students?",
        """Yes. Applicants whose annual household income is below **₹4,00,000** (or equivalent local financial hardship threshold) are eligible for a **100% Application Fee Waiver**.

- Select **Request Fee Waiver** on the payment step of the application form.
- Upload a valid government-issued income certificate or counselor attestation letter.
- Waiver approvals are processed within **2 business days**, after which you can submit the form without payment.""",
        ["fee waiver", "application fee", "discount", "free application", "income certificate", "financial hardship"],
        [
            "How do I waive the admission application fee?",
            "Can poor or low income students apply without paying the form fee?",
            "Fee exemption for entrance exam application",
        ],
    ),
    _faq(
        "adm-09",
        "Admissions",
        "Can admitted students defer their enrollment to the next academic year?",
        """Admitted candidates who have paid the seat confirmation deposit may request a **one-year Admission Deferral** under genuine circumstances (medical recovery, national service, or family emergencies):

- Submit a written deferral petition via the Admissions Portal **at least 14 days before orientation**.
- Attach supporting documentation explaining the reason for deferral.
- Your seat is held for up to **2 consecutive semesters**, though entrance scholarships must be re-evaluated for the deferred intake.""",
        ["defer", "deferral", "postpone", "next year", "gap year", "hold seat"],
        [
            "Can I postpone my admission to next year?",
            "How to request a gap year after getting accepted?",
            "Will my scholarship stay valid if I defer admission?",
        ],
    ),
    _faq(
        "adm-10",
        "Admissions",
        "What are the requirements for postgraduate (M.Tech / MBA / M.Sc) admissions?",
        """Postgraduate (**PG**) admissions require:

- **Bachelor's Degree:** A recognized 3-year or 4-year undergraduate degree in a relevant discipline with at least **55% marks (or 6.0 CGPA)**.
- **Standardized Test:** Valid **GATE** (for M.Tech), **CAT/GMAT/GRE** (for MBA), or the university's **PG-ASAT** test.
- **Interview / SOP:** Shortlisted applicants attend a 20-minute faculty panel interview and submit a Statement of Purpose (**SOP**) plus two recommendation letters (**LORs**).""",
        ["pg", "postgraduate", "mtech", "mba", "msc", "masters", "gate", "cat", "sop", "lor"],
        [
            "How to get into masters programs?",
            "Is GATE score required for MTech admission?",
            "Eligibility for MBA and MSc courses",
            "Do PG admissions have an interview?",
        ],
    ),
    _faq(
        "adm-11",
        "Admissions",
        "How does the counseling and branch seat allocation process work?",
        """Seat allocation runs through **online preference-based counseling**:

1. Shortlisted candidates submit an ordered list of preferred degree branches on the portal.
2. Seats are allotted strictly by **merit rank**, reservation category rules, and preference order across Rounds 1, 2, and 3.
3. Once allotted a seat, you may choose **Freeze** (lock seat), **Float** (accept current seat while staying eligible for higher preferences), or **Withdraw** within 72 hours.""",
        ["counseling", "seat allocation", "branch allotment", "freeze", "float", "merit rank", "rounds"],
        [
            "Difference between freeze and float in seat allotment",
            "How are engineering branches allotted during counseling?",
            "How many counseling rounds happen?",
        ],
    ),
    _faq(
        "adm-12",
        "Admissions",
        "Can I apply to multiple degree programs in a single admission cycle?",
        """Yes. Applicants can select up to **three preferred programs** on a single application form without paying multiple application fees—provided they fall under the same admission level (UG or PG).

- If applying across completely separate test tracks (e.g., Design Portfolio + Engineering Entrance), both assessments must be completed on their respective scheduled dates.""",
        ["multiple programs", "multiple courses", "preferences", "apply twice", "single form"],
        [
            "Can I apply for two courses at the same time?",
            "Do I have to pay separate fees for multiple branches?",
            "How many program choices can I put in one application?",
        ],
    ),
    _faq(
        "adm-13",
        "Admissions",
        "How can prospective students schedule a campus tour or talk to admissions counselors?",
        """Prospective students and parents can book guided campus tours **Monday through Saturday (9:30 AM – 4:30 PM)**:

- Book a slot online at `visit.aurelia.edu.example` or email `admissions@aurelia.edu.example`.
- Virtual 1-on-1 counselor video sessions are also available every **Wednesday and Friday**.
- Campus tours cover academic labs, the Central Library, hostel blocks, and the Innovation Makerspace.""",
        ["campus tour", "visit", "counselor", "helpline", "admissions office", "contact", "virtual tour"],
        [
            "How do I visit the campus before applying?",
            "Can I talk to an admissions counselor online?",
            "Admissions office contact email and timings",
        ],
    ),
    _faq(
        "adm-14",
        "Admissions",
        "Are dual-degree or integrated five-year programs offered?",
        """Yes. Aurelia University (Demo) offers **5-Year Integrated Dual-Degree** pathways such as **B.Tech + M.Tech** in AI & Data Systems and **B.Sc + M.Sc** in Computational Sciences:

- Students may either apply directly to the integrated track at entry or opt in at the end of **Semester 5** if they hold a **CGPA of 8.0 or above**.
- An early-exit option after Year 4 with a standard Bachelor's degree is supported under NEP-aligned flexible credit rules.""",
        ["dual degree", "integrated", "5 year", "btech mtech", "early exit"],
        [
            "Does the university have a 5 year integrated BTech MTech program?",
            "Can I upgrade to a dual degree after joining?",
            "Is there an early exit option in integrated courses?",
        ],
    ),
    # =========================================================================
    # 2. ACADEMICS (14 FAQs)
    # =========================================================================
    _faq(
        "aca-01",
        "Academics",
        "What is the minimum attendance requirement to appear in end-semester examinations?",
        """Students are required to maintain at least **75% attendance** in every registered course (lectures, tutorials, and practical labs counted separately):

- **65% to 74% Attendance:** Eligible for **Medical or Institutional Duty Condonation** only upon submitting verified hospital/medical records or official sports/hackathon duty letters within 7 days of absence.
- **Below 65% Attendance:** The student receives an **Attendance Detention (AT)** grade and must re-register for the course in the next available semester or summer term.""",
        ["attendance", "75%", "condonation", "medical leave", "detention", "short attendance", "classes"],
        [
            "What happens if my attendance is below 75 percent?",
            "How much attendance is compulsory for exams?",
            "Can medical certificate waive short attendance?",
            "Attendance shortage rules and condonation limit",
        ],
    ),
    _faq(
        "aca-02",
        "Academics",
        "How does the grading system and CGPA calculation work?",
        """Aurelia University (Demo) follows a **10-point relative/absolute hybrid Credit-Based Grading System**:

| Letter Grade | Grade Points | Indicative Meaning |
|---|---|---|
| **O / A+** | 10 | Outstanding |
| **A** | 9 | Excellent |
| **B+** | 8 | Very Good |
| **B** | 7 | Good |
| **C** | 6 | Above Average |
| **P** | 5 | Pass |
| **F** | 0 | Fail |

- **SGPA** = $\\frac{\\sum (\\text{Course Credits} \\times \\text{Grade Points})}{\\sum \\text{Semester Credits}}$
- **CGPA** = Cumulative credit-weighted average across all completed semesters (converting to indicative percentage via `CGPA × 9.5` where needed).""",
        ["cgpa", "sgpa", "gpa", "grading", "grade points", "percentage conversion", "grades", "calculation"],
        [
            "How is CGPA calculated from grades?",
            "How to convert CGPA to percentage?",
            "What grade points correspond to A+ and B+?",
            "Difference between SGPA and CGPA",
        ],
    ),
    _faq(
        "aca-03",
        "Academics",
        "How do course registration and the add/drop period work?",
        """Course registration happens through the **ERP Student Portal** during the week prior to semester commencement:

- **Registration Window:** Open for 5 days before classes begin; minimum **16 credits** and maximum **26 credits** per regular semester.
- **Add/Drop Period:** Students may freely add, swap, or drop electives within the **first 10 instructional days** without academic penalty or transcript notation.
- Dropping a course after Day 10 requires Faculty Advisor approval and records a **W (Withdrawn)** grade.""",
        ["course registration", "add drop", "electives", "credits", "enroll", "swap course", "erp"],
        [
            "When can I drop or change an elective course?",
            "Maximum credits allowed in a semester",
            "How do I register for classes on ERP?",
            "What happens if I withdraw from a course late?",
        ],
    ),
    _faq(
        "aca-04",
        "Academics",
        "Can students pursue a minor specialization or honors degree alongside their major?",
        """Yes. Starting in **Semester 3**, students with a **CGPA of 7.0+** and zero active backlogs can opt for either:

- **Minor Specialization (18–20 extra credits):** Taken in a secondary discipline (e.g., Computer Science major with a Minor in Financial Engineering or Robotics).
- **B.Tech / B.Sc with Honors (18 extra advanced credits):** Deep specialization and a research dissertation within your primary major.
- Minor and Honors credits are earned across Semesters 3–7 at a pace of one extra course per semester.""",
        ["minor", "honors", "specialization", "extra credits", "interdisciplinary", "major"],
        [
            "How do I enroll in a minor degree?",
            "Eligibility for BTech with Honors",
            "Can a mechanical student take a minor in AI or CS?",
        ],
    ),
    _faq(
        "aca-05",
        "Academics",
        "Is it possible to change my engineering branch after the first year?",
        """A one-time **Branch Change (Sliding)** window opens immediately after **Semester 2** results are declared:

- **Eligibility:** All first-year courses cleared on the first attempt with a **CGPA of 8.5 or higher**.
- **Seat Rule:** Branch strength cannot fall below 85% or exceed 105% of sanctioned intake.
- **Selection:** Requests are ranked purely by first-year CGPA; no additional fee is charged for approved branch transfers.""",
        ["branch change", "stream change", "sliding", "first year", "cgpa cutoff", "switch major"],
        [
            "Can I switch from ECE to CSE after 1st year?",
            "What CGPA is required for branch change?",
            "Rules for changing department after semester 2",
        ],
    ),
    _faq(
        "aca-06",
        "Academics",
        "Where can I download course syllabi, lecture plans, and academic calendars?",
        """All official academic documents are hosted inside the **LMS & Academic Portal**:

- **Academic Calendar:** Available on the public website under *Academics > Calendar* and synced as an `.ics` feed in the Student ERP.
- **Course Syllabi & Rubrics:** Log into the Learning Management System (**LMS**) and open **Course Handbook > Syllabus & Reading List**.
- Archived syllabi from prior curriculum cohorts are maintained by the Registrar for alumni verification.""",
        ["syllabus", "academic calendar", "lms", "curriculum", "course outline", "schedule", "holidays"],
        [
            "Where do I find the semester holiday list and academic calendar?",
            "How to download my subject syllabus?",
            "Where are course lecture plans uploaded?",
        ],
    ),
    _faq(
        "aca-07",
        "Academics",
        "What happens if a student is placed on academic probation?",
        """A student is placed on **Academic Probation** if their **CGPA falls below 5.0** at the end of an academic year or if they accumulate more than **3 active backlog courses**:

- Students on probation are restricted to a reduced load of **16–18 credits** so they can prioritize clearing failed prerequisites.
- Mandatory bi-weekly mentoring meetings with an assigned **Faculty Academic Advisor** are scheduled.
- Achieving a **SGPA >= 6.0** and clearing critical backlogs removes the probation status at the next review.""",
        ["academic probation", "low cgpa", "backlogs", "advisor", "warning", "credit limit"],
        [
            "What does academic probation mean?",
            "What happens if my CGPA drops below 5.0?",
            "How do I get off academic probation?",
        ],
    ),
    _faq(
        "aca-08",
        "Academics",
        "Can students audit extra courses without affecting their CGPA?",
        """Yes. Full-time students in good academic standing (**CGPA >= 6.5**) may **Audit** up to **one course per semester** with the course instructor's written consent:

- Audited courses require **75% attendance** and participation in class discussions, though end-semester exams are optional.
- Successfully completed audits appear on the official transcript with an **AU (Audit)** notation and carry zero GPA weightage.""",
        ["audit course", "sit in class", "no grade", "transcript", "extra subject"],
        [
            "Can I attend an extra subject just for learning without grades?",
            "How to register for an audit course?",
            "Do audit courses affect CGPA?",
        ],
    ),
    _faq(
        "aca-09",
        "Academics",
        "How do faculty office hours and academic mentorship work?",
        """Every full-time faculty member holds at least **3 hours of weekly open Office Hours** dedicated to student doubt-clearing and project guidance:

- Office hour slots and room numbers are pinned on each course's LMS header page.
- In addition, every incoming student is paired with a **Faculty Mentor** (1:18 ratio) who reviews course choices, internship readiness, and personal academic challenges twice each semester.""",
        ["office hours", "faculty mentor", "professor", "doubts", "advisor", "appointment"],
        [
            "How can I meet a professor for doubts outside class?",
            "Who is my faculty academic advisor?",
            "How do faculty office hours work?",
        ],
    ),
    _faq(
        "aca-10",
        "Academics",
        "What is the policy for taking a temporary academic break or semester withdrawal?",
        """Students facing prolonged illness, family hardship, or prestigious fellowship opportunities may request a **Temporary Academic Leave (Semester Break)** of up to **2 semesters**:

- Apply through the Dean of Academics portal at least 2 weeks before mid-semester exams (or immediately in medical emergencies).
- Tuition paid for an uncompleted semester may be adjusted toward the returning semester upon approval.
- The maximum allowable duration to complete a 4-year UG degree (6 years total) remains unchanged.""",
        ["semester break", "academic leave", "gap semester", "pause degree", "medical withdrawal"],
        [
            "Can I take one semester off for medical reasons?",
            "How long can I pause my degree?",
            "Process for temporary withdrawal from semester",
        ],
    ),
    _faq(
        "aca-11",
        "Academics",
        "What are the guidelines for the final-year capstone project or B.Tech thesis?",
        """All undergraduate students complete a **2-semester Capstone Project / Thesis** (total 10 credits) in Year 4:

- Teams of **1 to 3 students** select a faculty supervisor by the end of Semester 6.
- Assessment includes a **Proposal Defense** (20%), **Mid-term Prototype Demo** (30%), and **Final Viva + Thesis Report** evaluated by an external reviewer (50%).
- Projects resulting in peer-reviewed publications or patent filings receive bonus innovation honors.""",
        ["capstone", "final year project", "thesis", "dissertation", "viva", "btech project", "supervisor"],
        [
            "How many students can be in a final year project group?",
            "How is the final year capstone evaluated?",
            "When do we pick our thesis advisor?",
        ],
    ),
    _faq(
        "aca-12",
        "Academics",
        "What is the medium of instruction and language support?",
        """**English** is the primary medium of instruction, laboratory documentation, and examination across all degree programs at Aurelia University (Demo):

- Students seeking support in academic writing, technical presentations, or spoken English can enroll free of charge in the **Center for Communication & Academic Writing** workshops during Semester 1 and 2.""",
        ["language", "english", "medium of instruction", "writing center", "communication"],
        [
            "Are classes taught in English?",
            "Is there help for students struggling with academic English?",
            "What language are exams written in?",
        ],
    ),
    _faq(
        "aca-13",
        "Academics",
        "Can I complete core or elective credits through approved MOOCs like NPTEL or Coursera?",
        """Yes. Under the **Blended Credit Transfer Framework**, students may earn up to **20% of elective credits** through approved platforms (**NPTEL/SWAYAM**, edX, or faculty-vetted Coursera Specializations):

- Pre-approval from the **Department Board of Studies** is mandatory *before* enrolling.
- Credit conversion requires passing the proctored in-person certification exam with **60% or above**.""",
        ["mooc", "nptel", "swayam", "coursera", "online course", "credit transfer", "elective"],
        [
            "Can I transfer credits from NPTEL or Coursera courses?",
            "How many online MOOC credits count toward my degree?",
            "Do I need approval before taking an NPTEL course for credit?",
        ],
    ),
    _faq(
        "aca-14",
        "Academics",
        "How does the Choice-Based Credit System (CBCS) divide core and open electives?",
        """The **CBCS** curriculum balances depth and breadth across four credit buckets (typically ~160 total credits for a 4-year B.Tech):

- **Core Discipline Courses (~55%):** Foundational and advanced mandatory subjects in your major.
- **Department Electives (~18%):** Technical depth tracks chosen within your department.
- **Open Electives (~12%):** Cross-school subjects across Design, Management, Humanities, or Data Science.
- **Labs, Seminars, Internship & Capstone (~15%):** Hands-on experiential credits.""",
        ["cbcs", "credit distribution", "open elective", "core courses", "curriculum structure"],
        [
            "How many credits do I need to graduate BTech?",
            "Difference between department elective and open elective",
            "How does the CBCS curriculum work?",
        ],
    ),
    # =========================================================================
    # 3. EXAMINATIONS (14 FAQs)
    # =========================================================================
    _faq(
        "exm-01",
        "Examinations",
        "How do I download my exam hall ticket (admit card)?",
        """Hall tickets are generated on the **ERP Exam Module** **7 days prior** to the commencement of Mid-Semester and End-Semester examinations:

1. Log into `erp.aurelia.edu.example` and select **Examinations > Admit Card**.
2. Verify that all course codes, seating block, and photo details are accurate.
3. **Prerequisites:** No pending library/tuition holds and at least **75% attendance** (or approved condonation).
4. Bring a printed copy or official digital ERP pass alongside your **University ID Card** to the exam hall.""",
        ["hall ticket", "admit card", "exam pass", "download", "seating", "exam hall"],
        [
            "Where can I get my admit card for semester exams?",
            "Hall ticket download not showing on ERP",
            "Can I show a digital admit card in the exam hall?",
        ],
    ),
    _faq(
        "exm-02",
        "Examinations",
        "What is the evaluation weightage between internal assessment and end-semester exams?",
        """Most theory courses follow a **40 : 60 evaluation split** (unless specified otherwise in the course syllabus):

- **Continuous Internal Evaluation (40%):** Mid-semester exam (20%), quizzes/assignments (10%), and lab work or project presentation (10%).
- **End-Semester Examination (60%):** Comprehensive closed-book or designated open-notes proctored examination.
- Pure laboratory/studio courses are typically evaluated **60% continuous lab performance + 40% final practical viva**.""",
        ["weightage", "internal marks", "end semester", "midsem", "evaluation", "40 60", "assessment"],
        [
            "How much do internal marks count toward final grade?",
            "What is the marks split between midsem and endsem?",
            "How are lab courses graded?",
        ],
    ),
    _faq(
        "exm-03",
        "Examinations",
        "How can I apply for exam paper re-evaluation or view my checked answer script?",
        """Aurelia University (Demo) mandates transparent answer-script review before formal re-evaluation:

- **Step 1 (Paper Viewing):** Within **5 working days** of result publication, attend the scheduled *Open Script Viewing Session* or request a scanned copy on the Exam Portal (free of charge).
- **Step 2 (Re-evaluation Request):** If you notice an unchecked question, totaling error, or grading discrepancy, submit a **Re-evaluation Form** online within **7 days** of results (nominal fee ₹500 per paper, refunded in full if marks change by >= 5%).""",
        ["re-evaluation", "recheck", "rechecking", "answer script", "marks discrepancy", "paper viewing"],
        [
            "Can I see my graded exam paper?",
            "How to apply for paper rechecking?",
            "My marks are wrong how do I request re-evaluation?",
            "Is the re-evaluation fee refunded if marks increase?",
        ],
    ),
    _faq(
        "exm-04",
        "Examinations",
        "How do backlog and supplementary examinations work?",
        """If you receive an **F** grade in a course, you can clear the backlog through two paths:

- **Supplementary Exam (Summer / Special Window):** Held **4–6 weeks after Spring results** for students who met attendance requirements (>= 75%) and failed only the end-semester exam (capped at a maximum grade of **B+** in supplementary attempts unless governed by special medical make-up rules).
- **Course Repeat:** Students detained for attendance (**AT**) or seeking full grade reset must re-register when the course is offered next.""",
        ["backlog", "supplementary", "kt", "arrear", "failed exam", "re-appear", "summer exam"],
        [
            "When are supplementary exams held for failed subjects?",
            "How do I clear an F grade or backlog?",
            "Is there a grade cap on supplementary exams?",
            "Do I need to attend classes again to clear a backlog?",
        ],
    ),
    _faq(
        "exm-05",
        "Examinations",
        "What should I do if I miss an exam due to a medical emergency?",
        """If an acute medical emergency or hospitalization prevents you from taking a scheduled examination:

1. Notify the **Controller of Examinations** and your **Faculty Advisor** via email **before or within 24 hours** of the exam slot.
2. Submit certified hospital admission/discharge documents and doctor prescriptions to the Campus Medical Officer for verification within **5 days**.
3. Approved candidates are granted a **Make-Up Exam** (usually within 3 weeks) with **zero grade cap**.""",
        ["missed exam", "medical emergency", "makeup exam", "absent", "hospitalized", "sick"],
        [
            "I fell sick during exams what can I do?",
            "Will I get a zero if I miss an exam due to hospitalization?",
            "How to apply for a medical make-up exam?",
        ],
    ),
    _faq(
        "exm-06",
        "Examinations",
        "What are the minimum passing marks in a subject?",
        """To pass a standard theory-plus-internal course, a student must satisfy **both** conditions:

- Achieve at least **35% in the End-Semester Examination** alone (to prevent passing solely on internal coursework).
- Achieve at least **40% overall aggregate** (Internal + End-Semester combined).
- For laboratory courses, a minimum **50% combined score** is required to earn a passing **P** grade.""",
        ["passing marks", "minimum score", "pass criteria", "40%", "35%", "fail"],
        [
            "How many marks do I need to pass an exam?",
            "Is there a separate minimum score for the final exam?",
            "What is the pass percentage for labs?",
        ],
    ),
    _faq(
        "exm-07",
        "Examinations",
        "What are the penalties for cheating or unfair means during exams?",
        """Academic integrity violations (plagiarism, unauthorized smartwatches/phones, chits, or impersonation) are adjudicated by the **Unfair Means (UFM) Committee**:

- **Minor First Offense (e.g., forgetting to switch off a silent phone):** Cancellation of that single examination paper.
- **Possession/Use of Unauthorized Material or Plagiarism:** Cancellation of **all examinations in that semester** and placement on disciplinary probation.
- **Severe / Repeat Offense (Impersonation or Forgery):** Suspension for 1–2 semesters or permanent expulsion.""",
        ["unfair means", "ufm", "cheating", "plagiarism", "caught", "penalty", "smartwatch", "phone"],
        [
            "What happens if a student is caught cheating in an exam?",
            "Are smartwatches allowed in the examination hall?",
            "Consequences of plagiarism in assignments or exams",
        ],
    ),
    _faq(
        "exm-08",
        "Examinations",
        "Can students take grade improvement exams to raise their CGPA?",
        """Yes. Students who have passed a course with a **P or C grade** may apply once per course for a **Grade Improvement Exam** within one academic year of completing the course (maximum **3 courses across the entire degree**):

- Only the End-Semester component (60%) is re-evaluated; internal marks remain frozen.
- The **higher of the two grades** is retained on your final transcript.""",
        ["grade improvement", "improve cgpa", "retake exam", "raise grade", "p grade"],
        [
            "Can I re-write a passed exam to improve my grade?",
            "How many subjects can I take for grade improvement?",
            "If I score lower in improvement exam which grade counts?",
        ],
    ),
    _faq(
        "exm-09",
        "Examinations",
        "How do I request official transcripts and provisional degree certificates?",
        """Official academic credentials can be requested through the **Registrar Services Portal**:

- **Digital Sealed Transcripts (PDF):** Delivered within **24 hours** directly to WES, universities, or employers via verified digital signature.
- **Printed & Stamped Hardcopy Transcripts:** Ready for pickup or international courier within **3–5 business days**.
- **Provisional Degree Certificate (PDC):** Automatically issued free of charge within **10 days** after final-semester graduation clearance.""",
        ["transcript", "marksheet", "provisional degree", "pdc", "wes", "official record", "registrar"],
        [
            "How do I get my official transcript for foreign university applications?",
            "When do we receive the provisional degree certificate after final semester?",
            "Does the university send digital transcripts to WES?",
        ],
    ),
    _faq(
        "exm-10",
        "Examinations",
        "Are special exam accommodations or extra time provided for students with disabilities?",
        """Yes. In coordination with the **Inclusive Learning Support Office**, eligible students with documented learning, visual, motor, or sensory disabilities receive:

- **Extra Time:** 20 minutes per hour of examination duration.
- **Scribe / Assistive Tech:** Approved scribe, large-print question papers, or screen-reader workstations in a quiet room.
- Submit accommodation requests **at least 14 days before exams** each semester.""",
        ["accommodations", "disability", "extra time", "scribe", "accessibility", "special needs"],
        [
            "Can dyslexic or disabled students get extra time in exams?",
            "How do I request a scribe for semester exams?",
            "Accessibility support during examinations",
        ],
    ),
    _faq(
        "exm-11",
        "Examinations",
        "How do I obtain a duplicate marksheet or degree certificate if mine is lost?",
        """To request a **Duplicate Marksheet or Degree Certificate**:

1. File a lost-document declaration / police Non-Cognizable Report (**NCR**) and submit a signed affidavit.
2. Apply under **ERP > Registrar > Duplicate Documents** and pay the replacement verification fee (₹750 for marksheets, ₹1,500 for degree certificates).
3. Replacement documents carry a discrete *"Duplicate Issued"* security watermark and take **10–15 working days**.""",
        ["duplicate marksheet", "lost degree", "lost certificate", "replacement", "affidavit"],
        [
            "I lost my semester marksheet how do I get a new copy?",
            "Procedure to apply for duplicate degree certificate",
        ],
    ),
    _faq(
        "exm-12",
        "Examinations",
        "When is the annual convocation ceremony held and how do graduating students register?",
        """The Annual **Convocation Ceremony** is typically held in **November or December** for the graduating cohort of that calendar year:

- Eligible graduates receive an invitation email 6 weeks prior and must confirm attendance (in-person or *in absentia* postal delivery) via the **Convocation Portal**.
- No-dues clearance from Library, Hostel, Labs, and Accounts is required before gown allotment and final degree issuance.""",
        ["convocation", "graduation", "degree ceremony", "no dues", "gown", "in absentia"],
        [
            "When does graduation convocation take place?",
            "How do I register for convocation?",
            "Can I get my degree by post if I skip convocation?",
        ],
    ),
    _faq(
        "exm-13",
        "Examinations",
        "What calculators and reference aids are allowed inside exam halls?",
        """Unless an examination explicitly states *Open-Book*:

- **Allowed:** Non-programmable scientific calculators (e.g., fx-991ES/MS series), transparent geometry pouches, and university-supplied formula sheets.
- **Prohibited:** Programmable graphing calculators with text storage, smartwatches, Bluetooth earbuds, mobile phones, and smart glasses.""",
        ["calculator", "allowed items", "scientific calculator", "open book", "exam rules"],
        [
            "Are scientific calculators allowed in exams?",
            "Can I bring a graphing calculator to the test?",
            "What items are banned in the exam hall?",
        ],
    ),
    _faq(
        "exm-14",
        "Examinations",
        "How quickly are semester examination results published?",
        """Aurelia University (Demo) follows a strict result turnaround SLA:

- **Mid-Semester Marks:** Graded and displayed on the LMS within **10 days** of the exam.
- **End-Semester Final Results:** Declared on the ERP Portal within **18 to 21 calendar days** after the final examination date of the semester.""",
        ["results", "result date", "grades published", "when", "declaration", "turnaround"],
        [
            "How many days after exams are results declared?",
            "Where can I check my semester result?",
            "When do midsem grades come out?",
        ],
    ),
    # =========================================================================
    # 4. SCHOLARSHIPS (14 FAQs)
    # =========================================================================
    _faq(
        "sch-01",
        "Scholarships",
        "What merit scholarships are offered to incoming students?",
        """Incoming students automatically qualify for **Aurelia Merit Entrance Scholarships** (Demo) based on entrance rank and Class 12 marks:

- **Chancellor's Excellence Grant (100% Tuition Waiver):** Top 2% ASAT/National rankers with >= 92% board aggregate.
- **Dean's Merit Award (50% Tuition Waiver):** Top 5% rankers with >= 85% board aggregate.
- **Academic Achiever Award (25% Tuition Waiver):** Top 15% rankers with >= 80% board aggregate.
- No separate scholarship form is required at entry—offers appear directly on your admission letter.""",
        ["merit scholarship", "tuition waiver", "entrance scholarship", "100% waiver", "chancellor", "dean"],
        [
            "How can I get a 100% scholarship at admission?",
            "Are there merit scholarships for high board or entrance marks?",
            "Do I need to apply separately for entrance merit scholarship?",
        ],
    ),
    _faq(
        "sch-02",
        "Scholarships",
        "What is the CGPA required to renew a scholarship each year?",
        """All multi-year merit scholarships are reviewed annually after Spring semester results:

- **100% Tuition Scholarship:** Maintain **CGPA >= 8.50** with zero active backlogs and no disciplinary sanctions.
- **50% Tuition Scholarship:** Maintain **CGPA >= 8.00** with zero backlogs.
- **25% Tuition Scholarship:** Maintain **CGPA >= 7.50** with zero backlogs.
- Need-based grants require maintaining a **CGPA >= 6.50** and passing all credits.""",
        ["scholarship renewal", "cgpa requirement", "keep scholarship", "maintain", "annual review"],
        [
            "What CGPA do I need to keep my scholarship?",
            "Will I lose my scholarship if I get a backlog?",
            "Criteria to renew merit tuition waiver",
        ],
    ),
    _faq(
        "sch-03",
        "Scholarships",
        "Are need-based financial aid grants available for families with financial constraints?",
        """Yes. The **Aurelia Opportunity Grant** provides **25% to 100% tuition support** (and partial hostel subsidies in severe hardship cases) for students whose gross annual family income is under **₹6,00,000** (or equivalent threshold):

- Submit the **Financial Aid Application** via ERP within 30 days of enrollment (or before May 15 for continuing students).
- Required proofs include latest family ITR / income certificate, bank statements, and an explanatory personal note.""",
        ["need based", "financial aid", "income", "poor", "tuition assistance", "opportunity grant", "hostel subsidy"],
        [
            "How to apply for need-based financial aid?",
            "Is there financial assistance for low income families?",
            "Can scholarships cover hostel fees too?",
        ],
    ),
    _faq(
        "sch-04",
        "Scholarships",
        "Are there scholarships for excellence in sports, music, or debate?",
        """Yes. Under the **Co-Curricular & Sports Excellence Scheme**, state, national, and international medalists receive **25% to 75% tuition scholarships**:

- Eligible disciplines include athletics, badminton, basketball, chess, swimming, classical arts, robotics, and national debate.
- Trials and portfolio reviews are conducted by the **Directorate of Student Sports & Culture** each July.
- Recipients represent the university in inter-university tournaments.""",
        ["sports scholarship", "cultural", "athlete", "extracurricular", "medal", "trials"],
        [
            "Does the college offer sports scholarships?",
            "Fee discount for national level players",
            "Scholarships for arts, music, or robotics achievements",
        ],
    ),
    _faq(
        "sch-05",
        "Scholarships",
        "Can students combine university scholarships with external government scholarships?",
        """Generally, **tuition-specific waivers cannot exceed 100% of total tuition**. However:

- If you receive an **external government or corporate scholarship** (e.g., NSP, state post-matric scheme, or foundation fellowship) that covers living expenses, books, or research stipends, you may **combine it** with university tuition waivers.
- The **Scholarship Cell** provides official fee receipts and Bonafide verification within 48 hours for external portal uploads.""",
        ["government scholarship", "nsp", "combine", "external scholarship", "stackable", "bonafide"],
        [
            "Can I apply for government scholarships while holding a college waiver?",
            "Are two scholarships allowed at the same time?",
            "Help with National Scholarship Portal verification",
        ],
    ),
    _faq(
        "sch-06",
        "Scholarships",
        "Do postgraduate and PhD students receive Teaching or Research Assistantships?",
        """Yes. Full-time **M.Tech, M.Sc, and PhD** scholars may apply for **Teaching Assistantships (TA)** and **Research Assistantships (RA)**:

- **M.Tech / M.Sc TA:** Monthly stipend of **₹12,400** (Demo) for 8 hours/week of undergraduate lab mentoring and tutorial support.
- **PhD Research Fellowship:** Monthly stipend of **₹37,000 – ₹42,000** (Demo) plus annual conference travel grants up to ₹50,000.""",
        ["ta", "ra", "teaching assistantship", "research assistantship", "stipend", "phd", "masters funding"],
        [
            "Do MTech students get a monthly stipend?",
            "How much is the PhD fellowship stipend?",
            "How to apply for Teaching Assistantship?",
        ],
    ),
    _faq(
        "sch-07",
        "Scholarships",
        "Is there a sibling or alumni family fee concession?",
        """Yes. When two or more siblings are simultaneously enrolled full-time at Aurelia University (Demo), the younger sibling receives a **15% Tuition Concession** for the duration of overlapping study. Children and spouses of verified degree-holding alumni also qualify for a **10% Legacy Tuition Discount**.""",
        ["sibling discount", "alumni discount", "family concession", "brother sister", "legacy"],
        [
            "Do twins or siblings studying together get a fee discount?",
            "Is there a fee waiver for children of alumni?",
        ],
    ),
    _faq(
        "sch-08",
        "Scholarships",
        "Can semester tuition fees be paid in installments instead of one lump sum?",
        """Yes. Students may opt for the **3-Installment Semester Payment Plan** via the ERP Accounts Portal:

- **Installment 1 (50%):** Before semester registration.
- **Installment 2 (25%):** By Day 45 of the semester.
- **Installment 3 (25%):** By Day 90 of the semester.
- Zero interest is charged if installments are settled on schedule; a nominal ₹500 setup fee applies.""",
        ["installment", "emi", "split fee", "tuition payment plan", "late fee", "accounts"],
        [
            "Can I pay my semester fees in parts or installments?",
            "Does the university offer an EMI or split tuition plan?",
        ],
    ),
    _faq(
        "sch-09",
        "Scholarships",
        "How does the university assist students applying for bank education loans?",
        """The **Accounts & Financial Aid Desk** maintains tie-ups with major public and private banks for collateral-free and subsidized student education loans:

- Request an **Official Fee Structure & Admission Confirmation Letter** under `ERP > Finance > Education Loan Pack`.
- Documents are digitally signed within **24 hours** and accepted by all nationalized and private education loan portals.""",
        ["education loan", "bank loan", "fee structure letter", "loan documents", "financing"],
        [
            "How do I get a fee structure letter for my bank education loan?",
            "Does the university help with student loans?",
        ],
    ),
    _faq(
        "sch-10",
        "Scholarships",
        "What is the Student Emergency Hardship Fund?",
        """The **Student Emergency Hardship Fund** offers short-term interest-free advances or non-repayable emergency grants (up to **₹75,000**, Demo) to enrolled students facing sudden crises such as the loss of an earning parent, unexpected medical emergencies, or natural disasters. Applications are handled confidentially by the **Dean of Student Welfare** within 72 hours.""",
        ["emergency fund", "hardship", "crisis", "sudden loss", "dean of students", "urgent help"],
        [
            "What financial help exists if a student loses a parent mid-degree?",
            "Emergency grant for unexpected family crisis",
        ],
    ),
    _faq(
        "sch-11",
        "Scholarships",
        "Can I appeal if my scholarship is revoked due to a temporary dip in CGPA?",
        """Yes. If your CGPA dropped below the renewal threshold due to documented illness or bereavement, you may file a **One-Time Academic Grace Appeal** within **15 days** of renewal notification. If approved by the Scholarship Committee, your waiver enters a **1-semester grace probation** instead of immediate termination.""",
        ["scholarship appeal", "revoked", "lost scholarship", "grace period", "cgpa drop"],
        [
            "I lost my scholarship because I was sick during exams can I appeal?",
            "How to restore a revoked merit scholarship?",
        ],
    ),
    _faq(
        "sch-12",
        "Scholarships",
        "How and when are scholarship amounts credited or disbursed?",
        """Institutional tuition waivers are **automatically deducted** from your semester fee invoice before payment—you do not need to pay upfront and wait for reimbursement. External research stipends and TA/RA fellowships are credited directly via NEFT/bank transfer on the **5th working day of each month**.""",
        ["disbursement", "credit", "fee deduction", "stipend date", "bank transfer"],
        [
            "Do I pay full fee first or is scholarship deducted automatically?",
            "When do monthly TA stipends get credited?",
        ],
    ),
    _faq(
        "sch-13",
        "Scholarships",
        "Are there funding grants for students attending hackathons or research conferences?",
        """Yes! Under the **Student Innovation & Travel Grant**, full-time students presenting an accepted paper at a peer-reviewed conference or competing in national/international finals (e.g., ICPC, SIH, IEEE competitions) may claim up to **₹25,000 (national)** or **₹60,000 (international)** toward registration and travel.""",
        ["conference grant", "hackathon funding", "travel grant", "paper presentation", "research funding"],
        [
            "Does the university sponsor travel for hackathons or IEEE conferences?",
            "How to get funding for presenting a research paper?",
        ],
    ),
    _faq(
        "sch-14",
        "Scholarships",
        "Do students get scholarships for outstanding semester performance even if they didn't get one at admission?",
        """Yes. The **Continuing Student Academic Excellence Award** is awarded every August to the **top 5% of students per branch** who entered without an entrance scholarship and achieved a **CGPA >= 9.0** across the preceding academic year, granting a **25% tuition waiver** for the upcoming year.""",
        ["continuing scholarship", "topper", "merit list", "second year scholarship", "9 cgpa"],
        [
            "Can I earn a scholarship in 2nd or 3rd year by scoring high CGPA?",
            "Is there a branch topper scholarship?",
        ],
    ),
    # =========================================================================
    # 5. INTERNSHIPS (14 FAQs)
    # =========================================================================
    _faq(
        "int-01",
        "Internships",
        "Is a summer internship mandatory to graduate?",
        """Yes. All undergraduate engineering and management students must complete **at least one verified 6-to-8 week Summer Internship** (or faculty-supervised research internship) after **Semester 6** (carrying **3 to 4 academic credits**). Select final-year tracks also allow a **6-month Semester 8 Industry Immersion** worth **12 credits**.""",
        ["mandatory internship", "summer internship", "credits", "semester 6", "6 month", "graduation requirement"],
        [
            "Is doing an internship compulsory for BTech degree?",
            "How many weeks must a summer internship be?",
            "When do students usually do their mandatory internship?",
        ],
    ),
    _faq(
        "int-02",
        "Internships",
        "How do I apply for an Internship No Objection Certificate (NOC)?",
        """To obtain an **Internship NOC** for an external company or research lab:

1. Log into `erp.aurelia.edu.example` and navigate to **Career & Internships > Request NOC**.
2. Upload your official internship **Offer Letter** specifying role, duration, work mode, and supervisor contact.
3. Your Department Internship Coordinator and Career Cell approve valid requests digitally within **2 working days**, generating a QR-verifiable PDF NOC.""",
        ["noc", "no objection certificate", "internship letter", "offer letter", "approval", "erp"],
        [
            "How do I get an NOC for my summer internship?",
            "Where to apply for No Objection Certificate?",
            "How long does Internship NOC approval take?",
        ],
    ),
    _faq(
        "int-03",
        "Internships",
        "Can an on-campus or external research internship satisfy the internship requirement?",
        """Yes. Students targeting research careers or graduate school may fulfill the mandatory internship requirement through:

- Funded research fellowships (e.g., **SRFP, Mitacs, DAAD**, or IIT/IISc summer research programs).
- An approved **On-Campus Faculty Research Lab Internship** (minimum 8 full-time weeks with a weekly logbook and technical paper draft).""",
        ["research internship", "faculty lab", "mitacs", "iisc", "academic internship"],
        [
            "Does a research internship with a professor count as mandatory internship?",
            "Can I do my summer internship in a university research lab?",
        ],
    ),
    _faq(
        "int-04",
        "Internships",
        "Can students take paid or unpaid part-time internships during regular semester classes?",
        """Part-time remote internships (**up to 15 hours/week**) during regular semesters are permitted **only** if they do not conflict with scheduled lectures, labs, or the **75% attendance rule**. Full-time on-site internships during a regular teaching semester are not permitted unless enrolled in the designated **Semester 8 Industry Cooperative Track**.""",
        ["part time internship", "during semester", "remote internship", "attendance", "semester 8"],
        [
            "Am I allowed to do an internship while classes are going on?",
            "Can I get attendance relaxation for a part-time internship?",
        ],
    ),
    _faq(
        "int-05",
        "Internships",
        "How are internships evaluated and converted into academic grades?",
        """Internship evaluation combines industry feedback with faculty assessment:

- **Industry Supervisor Evaluation (40%):** Punctuality, technical contribution, teamwork, and completion certificate.
- **Faculty Mentor & Viva Presentation (40%):** Oral defense before a 2-faculty department panel upon returning to campus.
- **Internship Report & Weekly Logbook (20%):** Formatted technical summary submitted via LMS within 14 days of completion.""",
        ["internship evaluation", "grading", "viva", "report", "supervisor feedback", "marks"],
        [
            "How are internship credits graded?",
            "Do we have to give a viva after finishing our summer internship?",
            "What goes into the internship final report?",
        ],
    ),
    _faq(
        "int-06",
        "Internships",
        "Does the university support converting a summer internship into a Pre-Placement Offer (PPO)?",
        """Yes! Students who perform strongly during their summer or 6-month internships frequently receive **Pre-Placement Offers (PPOs)**:

- Inform the **Career & Placement Cell** immediately upon receiving a PPO or Pre-Placement Interview (**PPI**) invite.
- Accepting a PPO counts as your primary campus offer under placement tier rules (and frees you from placement interviews while remaining eligible for *Super-Dream* upgrades if applicable).""",
        ["ppo", "pre placement offer", "ppi", "full time conversion", "job offer"],
        [
            "What happens if my internship company gives me a PPO?",
            "Can I still sit for placements after accepting a PPO?",
        ],
    ),
    _faq(
        "int-07",
        "Internships",
        "Are remote or virtual internships accepted for credit?",
        """Fully **remote internships** are accepted for academic credit provided the host organization is a **verifiable registered company or research institute**, assigns a named technical mentor, runs for the full required weeks, and provides weekly verifiable deliverables.""",
        ["remote internship", "work from home", "virtual internship", "wfh", "credit"],
        [
            "Will a work from home online internship count for college credits?",
            "Are virtual internships valid for BTech requirement?",
        ],
    ),
    _faq(
        "int-08",
        "Internships",
        "Can working on my own registered startup count toward internship credits?",
        """Yes, under the **Entrepreneurship-in-Residence (EIR) Internship Track** incubated at the **Aurelia Venture Studio**:

- Present a validated problem statement, prototype roadmap, and DPIIT/company registration or incubator acceptance to the Entrepreneurship Cell.
- An external industry mentor evaluates your sprint milestones in lieu of a corporate manager.""",
        ["startup internship", "entrepreneurship", "eir", "own company", "venture studio", "incubator"],
        [
            "Can I do my internship at my own startup?",
            "How does the Entrepreneurship-in-Residence internship track work?",
        ],
    ),
    _faq(
        "int-09",
        "Internships",
        "Are unpaid internships allowed or does the university enforce a minimum stipend?",
        """While the Career Cell actively prioritizes **paid internships** (typical campus internship stipends range ₹15,000–₹60,000/month in demo records), **unpaid internships** are permitted strictly for **registered NGOs, government agencies, early-stage research labs, or public hospitals**. Commercial for-profit companies recruiting on campus must offer at least a modest stipend.""",
        ["unpaid internship", "stipend", "ngo", "minimum pay", "salary"],
        [
            "Can I take an unpaid internship for credit?",
            "Does the placement cell allow companies offering zero stipend?",
        ],
    ),
    _faq(
        "int-10",
        "Internships",
        "What if I am doing an international internship abroad during the summer?",
        """International internships require **International Mobility Clearance** at least **4 weeks before departure**:

- Upload the host offer letter, valid visa/invitation, travel medical insurance, and emergency contact details on the International Office portal.
- Students may apply for the **Global Mobility Micro-Grant** for partial airfare reimbursement.""",
        ["international internship", "abroad", "visa", "foreign", "mobility"],
        [
            "Rules for doing a summer internship outside the country",
            "Does the university help with foreign internship travel costs?",
        ],
    ),
    _faq(
        "int-11",
        "Internships",
        "How do I find internships through the university Career Cell?",
        """The **Internship & Career Portal** opens every **October** for the following summer cycle:

- Complete your verified student profile and resume review with the Career Cell.
- Apply directly to curated corporate internship drives, startup showcases, and faculty-matched industry projects listed on `careers.aurelia.edu.example`.
- You are also free to apply off-campus independently and register your offer for NOC approval.""",
        ["find internship", "internship portal", "apply", "campus internships", "career cell"],
        [
            "When do companies come to campus for summer internships?",
            "How do I apply for internships via the college portal?",
        ],
    ),
    _faq(
        "int-12",
        "Internships",
        "What happens if a company cancels an internship or I fall sick mid-internship?",
        """If an internship is terminated due to company restructuring or documented medical emergency:

- Contact your **Department Internship Coordinator** within 3 days.
- The Career Cell fast-tracks placement into an **On-Campus Research Sprint** or partner incubator project so you can still complete the required weeks before Semester 7 begins without delaying graduation.""",
        ["cancelled internship", "rescinded", "dropped", "fallback", "delayed"],
        [
            "What if my internship offer gets revoked?",
            "I couldn't finish my internship due to health issues what now?",
        ],
    ),
    _faq(
        "int-13",
        "Internships",
        "Who assigns my faculty mentor during the internship?",
        """Once your NOC or internship registration is approved on the ERP portal, the **Department Internship Coordinator** assigns a **Faculty Mentor** matched to your domain (e.g., AI/ML, Embedded Systems, Finance) within 5 working days. You must submit bi-weekly check-in summaries to your mentor via LMS.""",
        ["faculty mentor", "internship guide", "coordinator", "check-in"],
        [
            "Who is my college guide during summer internship?",
            "How are internship faculty mentors assigned?",
        ],
    ),
    _faq(
        "int-14",
        "Internships",
        "Is a 6-month final semester internship available for B.Tech students?",
        """Yes. Eligible final-year students who have **completed all core credits up to Semester 7** with **zero active backlogs** may opt for the **6-Month Semester 8 Industry Internship** (January–June). Remaining capstone project evaluations are integrated into your industry engineering deliverables with joint corporate-faculty assessment.""",
        ["6 month internship", "semester 8", "final semester", "long term internship", "co-op"],
        [
            "Can I do a 6-month internship in my last semester instead of attending classes?",
            "Eligibility for 8th semester full-time internship",
        ],
    ),
    # =========================================================================
    # 6. PLACEMENTS (14 FAQs)
    # =========================================================================
    _faq(
        "plc-01",
        "Placements",
        "When does campus placement registration start and what are the eligibility rules?",
        """Campus Placement registration opens in **July** prior to the final academic year (Semester 7 for UG, Semester 3 for 2-year PG):

- **Baseline Eligibility:** Enrolled final-year student, **zero disciplinary holds**, and completion of mandatory Career Readiness Workshops.
- **CGPA & Backlog Rules:** General placement eligibility requires **CGPA >= 6.0** (individual recruiting companies set their own cutoffs ranging from 6.5 to 8.5 and backlog limits).
- Students planning solely for higher studies may formally **Opt-Out** to preserve seat access for peers.""",
        ["placement registration", "eligibility", "campus placements", "cgpa cutoff", "final year", "career cell"],
        [
            "When do campus placements start?",
            "Minimum CGPA required to sit in placements",
            "Am I eligible for placements if I have an active backlog?",
        ],
    ),
    _faq(
        "plc-02",
        "Placements",
        "How does the placement offer tier policy (Standard, Dream, Super-Dream) work?",
        """To balance fairness and student career growth, Aurelia University (Demo) operates a **Three-Tier Offer Policy**:

- **Tier 1 — Standard Offer:** Base/Core packages up to threshold *X* (e.g., < ₹8 LPA).
- **Tier 2 — Dream Offer:** Packages between *X* and *Y* (e.g., ₹8–15 LPA). Students holding a Tier 1 offer may sit for **Dream** drives.
- **Tier 3 — Super-Dream Offer:** Packages above *Y* (e.g., >= ₹15 LPA). Students holding Tier 1 or Tier 2 offers may still compete for **one Super-Dream upgrade**, capped at a maximum of **2 campus offers** per student.""",
        ["dream offer", "super dream", "multiple offers", "placement policy", "two offers", "ctc tier"],
        [
            "Can I sit for another company after getting placed?",
            "Explain Dream and Super-Dream placement rules",
            "Maximum number of job offers one student can get on campus",
        ],
    ),
    _faq(
        "plc-03",
        "Placements",
        "What placement preparation and training programs does the Career Cell provide?",
        """The **Career Development & Placement Cell (CDPC)** runs structured pre-placement preparation starting in **Semester 5**:

- **Technical Bootcamps:** Data Structures & Algorithms, System Design, SQL, Core Engineering problem solving, and timed coding assessments.
- **Aptitude & Communication:** Quantitative reasoning, verbal logic, group discussion drills, and resume clinics.
- **Mock Interviews:** 1-on-1 mock technical and HR interviews conducted by **alumni engineers and hiring managers**.""",
        ["placement training", "mock interviews", "resume review", "dsa", "aptitude", "cdpc", "preparation"],
        [
            "Does the college prepare students for placement interviews?",
            "How do I book a mock interview or resume review?",
            "Are coding and aptitude classes provided before placements?",
        ],
    ),
    _faq(
        "plc-04",
        "Placements",
        "Can students participate in placements if they have active backlogs?",
        """While the Placement Cell allows registration with up to **1 active backlog** for training access, **most visiting recruiters require zero active backlogs** at the time of online assessment or joining. Students who clear pending backlogs in the **Winter Supplementary Window** immediately become eligible for Spring placement drives.""",
        ["active backlog", "kt", "sitting in placements", "history of arrears", "failed subject"],
        [
            "Can I sit for campus placements with 1 backlog?",
            "Do companies allow history of backlogs?",
        ],
    ),
    _faq(
        "plc-05",
        "Placements",
        "Is there a standardized resume format required for campus drives?",
        """Yes. All students applying through the Campus Placement Portal must use the **Verified Single-Page Aurelia Resume Template** (available in LaTeX, Word, and portal auto-builder):

- All CGPA figures, 10th/12th percentages, internship durations, and project links are **verified by the Placement Coordinator** against ERP records before your profile goes live to recruiters.""",
        ["resume format", "cv template", "latex resume", "verification", "one page"],
        [
            "Do we have to use a fixed college resume template?",
            "How does resume verification work on the placement portal?",
        ],
    ),
    _faq(
        "plc-06",
        "Placements",
        "What happens if a student misses an interview after getting shortlisted or rejects an offer?",
        """Campus recruiting relies on institutional credibility with partner employers:

- **Skipping a Confirmed Shortlist / Interview** without a verified emergency leads to a **temporary 2-drive cooldown**.
- **Declining a Final Offer** accepted during on-campus interviews is discouraged unless upgrading within Dream/Super-Dream rules; unapproved backing out after accepting a formal offer forfeits further campus placement support.""",
        ["skip interview", "reject offer", "back out", "cooldown", "placement rules", "penalty"],
        [
            "What happens if I don't attend an interview after getting shortlisted?",
            "Can I decline a campus placement offer?",
        ],
    ),
    _faq(
        "plc-07",
        "Placements",
        "How should off-campus job offers be reported to the Placement Cell?",
        """Students who secure **off-campus offers** independently are encouraged to upload their offer letter under `Placement Portal > Report External Offer`:

- You remain eligible for **Dream/Super-Dream** on-campus upgrades if your off-campus CTC falls below those thresholds.
- Reporting your offer ensures smooth **attendance exemptions** for joining formalities and background verification.""",
        ["off campus", "external offer", "report offer", "self placed"],
        [
            "Do I need to inform college if I get an off-campus job?",
            "Can I sit in campus placements if I already have an off-campus offer?",
        ],
    ),
    _faq(
        "plc-08",
        "Placements",
        "Do students get attendance exemptions on placement interview days?",
        """Yes. Students shortlisted for **verified on-campus recruitment tests, pre-placement talks, or interviews** receive automatic **Placement Duty Attendance Credit** for missed classes on that date, synced directly from the Placement Cell attendance sheet to ERP within 48 hours.""",
        ["placement attendance", "duty leave", "interview absence", "exempt"],
        [
            "Do we get attendance for missing class due to placement interviews?",
            "How does duty leave for campus recruitment work?",
        ],
    ),
    _faq(
        "plc-09",
        "Placements",
        "How can students opt out of campus placements for higher studies or entrepreneurship?",
        """Students preparing for **MS/PhD abroad, GATE, CAT, UPSC**, or launching a venture can sign the **Placement Opt-Out Form** on the Career Portal at the start of Semester 7. Opting out connects you instead to the **Higher Studies Advising & LOR Tracking Cell** for GRE/GMAT workshops and SOP reviews.""",
        ["opt out", "higher studies", "masters abroad", "gate", "cat", "entrepreneurship"],
        [
            "How do I opt out of placements for MS or MBA?",
            "What support does the college give for studying abroad?",
        ],
    ),
    _faq(
        "plc-10",
        "Placements",
        "What is the dress code for campus placement drives and interviews?",
        """For in-person **Pre-Placement Talks, Group Discussions, and Interviews**, candidates must wear **formal business attire** (collared shirt/blouse, formal trousers or blazer, formal shoes; university blazer optional). For online proctored tests from hostel or labs, neat smart-casual attire and a well-lit quiet background are required.""",
        ["dress code", "formal attire", "interview clothes", "blazer"],
        [
            "What should I wear for campus placement interviews?",
            "Is a suit or blazer compulsory for placements?",
        ],
    ),
    _faq(
        "plc-11",
        "Placements",
        "How does the university help verify academic records for employer background checks?",
        """Employers or third-party verification agencies (e.g., HireRight, AuthBridge) verify candidate credentials via the **Registrar Verification Portal** (`verify.aurelia.edu.example`) using the student's Roll Number and consent token. Standard employment background verifications are completed within **2–3 business days**.""",
        ["background verification", "bgv", "hireright", "authbridge", "degree verification", "employer"],
        [
            "How do companies verify my degree during background checks?",
            "Where should HR send background verification requests?",
        ],
    ),
    _faq(
        "plc-12",
        "Placements",
        "Does the Career Cell explain CTC vs base salary and offer letter terms before joining?",
        """Yes. Before students sign final employment agreements, the **Career Cell hosts Offer Literacy Clinics** breaking down **Fixed Base Pay, Joining Bonus, Variable Performance Pay, ESOP vesting schedules, and service bonds**. Students may book confidential 1-on-1 consultations to compare multiple offers.""",
        ["ctc", "in hand salary", "offer letter", "esop", "bond", "compensation"],
        [
            "Can someone help me understand CTC vs in-hand salary in my offer?",
            "Are companies with employment bonds allowed on campus?",
        ],
    ),
    _faq(
        "plc-13",
        "Placements",
        "How can graduating students access alumni referrals for target companies?",
        """Final-year students and recent graduates can join the **Aurelia Alumni Connect Network** (`alumni.aurelia.edu.example`), searchable by company, graduation year, and job role. Verified alumni volunteers host monthly AMA sessions and review portfolio links for direct referrals.""",
        ["alumni referrals", "networking", "alumni portal", "mentors", "referrals"],
        [
            "How do I contact alumni for job referrals?",
            "Is there an official university alumni networking portal?",
        ],
    ),
    _faq(
        "plc-14",
        "Placements",
        "Do graduated students still receive placement support if they remain unplaced after May?",
        """Yes! Under the **Extended Career Guarantee Window**, unplaced graduates continue receiving curated **Off-Campus Job Alerts, Pool-Campus Drives, and 1-on-1 Alumni Coaching** for up to **6 months post-graduation** at zero cost.""",
        ["unplaced", "after graduation", "post graduation support", "pool campus", "alumni support"],
        [
            "What happens if I don't get placed before graduation?",
            "Does the placement cell help graduates after college ends?",
        ],
    ),
    # =========================================================================
    # 7. CAMPUS FACILITIES (14 FAQs)
    # =========================================================================
    _faq(
        "fac-01",
        "Campus Facilities",
        "What are the Central Library timings and book borrowing limits?",
        """The **Aurelia Central Knowledge Library** operates on extended academic schedules:

- **Regular Semester Hours:** **8:00 AM – 11:00 PM** (Monday–Saturday) and **10:00 AM – 8:00 PM** (Sunday).
- **Exam Week Hours:** Open **24/7** in the Quiet Reading Wings during Mid-Sem and End-Sem fortnights.
- **Borrowing Limits:** Undergraduate students may borrow up to **5 books for 14 days**; PG & PhD scholars may borrow **10 books for 30 days**, plus remote VPN access to IEEE, ACM, Springer, and Elsevier journals.""",
        ["library", "timings", "books", "borrowing limit", "24/7", "ieee", "journals", "reading room"],
        [
            "What time does the college library close?",
            "How many books can a student issue from the library?",
            "Is the library open 24 hours during exams?",
            "How do I access IEEE or ACM research papers?",
        ],
    ),
    _faq(
        "fac-02",
        "Campus Facilities",
        "How do students connect to campus Wi-Fi and eduroam?",
        """High-speed Wi-Fi 6 covers all academic buildings, hostels, and outdoor quads:

- **Network SSID:** Connect to **`Aurelia-Campus`** or **`eduroam`** using your official university email (`rollno@aurelia.edu.example`) and ERP password (WPA2/WPA3-Enterprise).
- **Device Limit:** Up to **4 concurrent devices** per student (laptop, phone, tablet, IoT kit via MAC whitelist).
- For Linux/macOS certificate setup or IoT board registration, visit the **IT Helpdesk** or `wifi.aurelia.edu.example`.""",
        ["wifi", "wi-fi", "internet", "eduroam", "network", "password", "connect", "it helpdesk"],
        [
            "How do I log in to campus WiFi on my laptop?",
            "How do I get the campus Wi-Fi password and login credentials?",
            "What is the Wi-Fi SSID and network setup?",
            "How many devices can connect to hostel WiFi?",
            "Does the campus support eduroam?",
        ],
    ),
    _faq(
        "fac-03",
        "Campus Facilities",
        "How are on-campus hostel rooms allotted and what amenities are included?",
        """On-campus residence halls offer **Single, Twin-Sharing AC/Non-AC, and Studio PG Suites**:

- **Allotment:** First-year students are guaranteed hostel allotment on a distance-priority and first-confirmed basis upon paying the seat deposit.
- **Amenities:** Furnished study desk, ergonomic chair, wardrobe, high-speed LAN + Wi-Fi, RO drinking water, shared laundry machines, and biometric entry.
- **Hostel Preferences:** Roommate requests can be matched digitally during July room selection.""",
        ["hostel", "dorm", "accommodation", "room allotment", "ac room", "single room", "laundry"],
        [
            "Are hostels guaranteed for first year students?",
            "What facilities are inside the hostel rooms?",
            "Can I choose my hostel roommate?",
            "Are AC single rooms available in the dorms?",
        ],
    ),
    _faq(
        "fac-04",
        "Campus Facilities",
        "What are the hostel curfew timings and overnight visitor rules?",
        """Hostel security balances safety with student autonomy:

- **Campus Gate Entry:** Resident students have **24/7 biometric access** between hostels, the 24-hour library, and labs inside campus. Off-campus return check-in is **11:30 PM** on weekdays and **12:30 AM** on weekends (late returns or weekend home leaves are logged cleanly via the **Hostel App**).
- **Visitors:** Parents and visiting guests may stay in the **University Guest House** (advance booking) or visit common lounges between **8:00 AM and 8:00 PM**; overnight visitors inside student rooms are prohibited.""",
        ["curfew", "hostel timings", "late entry", "visitors", "parents stay", "night out", "leave app"],
        [
            "What is the hostel in-time or curfew?",
            "Can parents or friends visit inside the hostel?",
            "How do I apply for weekend night-out leave from hostel?",
        ],
    ),
    _faq(
        "fac-05",
        "Campus Facilities",
        "What dining mess plans and dietary options are available on campus?",
        """Campus dining includes two **Central Dining Halls** plus four late-night cafes:

- **Standard Mess Plan:** Covers 4 daily meals (Breakfast, Lunch, Evening Snacks, Dinner) with rotating regional Indian, Continental, and high-protein wellness menus.
- **Dietary Support:** Dedicated **Vegetarian, Jain, Vegan, Halal, and Allergen-Aware** counters are clearly labeled.
- Students can switch mess plans or pause billing during approved vacation leaves (> 5 consecutive days) via the Dining Portal.""",
        ["mess", "dining", "food", "canteen", "jain", "vegan", "halal", "meal plan", "cafeteria"],
        [
            "Is Jain or vegan food available in the hostel mess?",
            "Can I get a mess fee rebate when I go home on vacation?",
            "What meals are served in the campus dining hall?",
        ],
    ),
    _faq(
        "fac-06",
        "Campus Facilities",
        "What medical and emergency healthcare services are available on campus?",
        """The **Campus Health & Wellness Clinic** provides free primary care for all enrolled students:

- **Clinic Hours:** General physicians and nurses are available **8:00 AM – 10:00 PM** daily, with **24/7 emergency triage nurses** and an on-campus **ALS Ambulance**.
- **Hospital Tie-Ups:** Cashless emergency coverage up to ₹2,00,000 under the mandatory **Student Group Health Insurance** at two partner multi-specialty hospitals within 10 minutes of campus.""",
        ["medical", "clinic", "doctor", "ambulance", "health insurance", "hospital", "24/7", "sick"],
        [
            "Is there a 24 hour doctor or ambulance on campus?",
            "Does college cover medical insurance for students?",
            "Where do I go if I get sick in the hostel at night?",
        ],
    ),
    _faq(
        "fac-07",
        "Campus Facilities",
        "How do students access the sports complex, swimming pool, and fitness gym?",
        """All full-time students receive complimentary membership to the **Aurelia Athletics Complex** using their Student ID card:

- **Facilities:** Olympic-size heated swimming pool, indoor badminton/squash courts, FIFA-standard turf ground, basketball/tennis courts, and a modern strength & conditioning gym.
- **Hours:** **5:30 AM – 9:30 PM** daily (separate beginner/certified swim slots with lifeguards on duty).""",
        ["sports", "gym", "swimming pool", "badminton", "fitness", "athletics", "grounds"],
        [
            "Is the campus gym free for students?",
            "What are the timings for the swimming pool and sports courts?",
        ],
    ),
    _faq(
        "fac-08",
        "Campus Facilities",
        "Are high-performance compute labs or GPU servers available for AI projects?",
        """Yes! Students working on coursework, capstones, or research have access to:

- **24/7 Computing Commons:** 220 Linux/macOS/Windows dual-boot workstations.
- **Aurelia AI Compute Cluster:** Multi-GPU nodes (A100/L40S equivalents in demo architecture) accessible via **SLURM** or **JupyterHub** once your faculty advisor approves your compute quota request.""",
        ["gpu", "computer lab", "ai cluster", "hpc", "jupyterhub", "workstations", "24/7 lab"],
        [
            "Can students get GPU access for machine learning projects?",
            "Are computer labs open overnight?",
            "How to request compute quota for deep learning thesis?",
        ],
    ),
    _faq(
        "fac-09",
        "Campus Facilities",
        "Does the campus run shuttle buses and allow student vehicles or parking?",
        """Yes. **Electric Campus Shuttles** run every **15 minutes (7:00 AM – 10:30 PM)** connecting academic blocks, outer hostel blocks, and the nearest metro/city transit hub free of charge with a Student ID.
- Bicycles and electric scooters are encouraged across dedicated campus lanes.
- Day-scholar motorized two-wheelers and cars require a semester **Campus Parking Decal** issued by Security.""",
        ["shuttle", "bus", "transport", "parking", "bike", "car", "commute", "metro"],
        [
            "Is there a college bus or shuttle to the metro station?",
            "Can day scholars park their bikes or cars inside campus?",
        ],
    ),
    _faq(
        "fac-10",
        "Campus Facilities",
        "Where can students print documents, bind theses, or buy lab supplies?",
        """The **Campus Reprographics & Supply Hub** (Ground Floor, Student Commons) operates **8:30 AM – 8:30 PM** Monday–Saturday and offers cloud-upload self-service printing, thesis hard-binding, engineering drawing sheets, and microcontroller/lab starter kits at subsidized student pricing.""",
        ["print", "photocopy", "binding", "stationery", "xerox", "supplies"],
        [
            "Where can I print assignments or bind my project report on campus?",
            "Is there a stationery shop inside the college?",
        ],
    ),
    _faq(
        "fac-11",
        "Campus Facilities",
        "How do I report or recover a lost item on campus?",
        """The **Central Lost & Found Desk** is managed by Campus Security at the **Main Administration Gate** and mirrored digitally under `erp.aurelia.edu.example/lost-found`:

- Found items (ID cards, laptops, water bottles, chargers) are logged with photos within 2 hours.
- Present your Student ID and verify unique item details to claim recovered property.""",
        ["lost and found", "lost item", "missing", "security desk", "stolen", "laptop"],
        [
            "I lost my charger or ID card on campus where should I check?",
            "Is there a lost and found portal?",
        ],
    ),
    _faq(
        "fac-12",
        "Campus Facilities",
        "Are campus buildings, classrooms, and hostels wheelchair-accessible?",
        """Yes. All academic blocks, libraries, dining halls, and designated ground-floor hostel wings feature **step-free ramps, tactile paving, Braille elevator panels, and accessible restrooms**. Students needing motorized mobility carts or priority ground-floor housing can request them via the Inclusive Campus Desk.""",
        ["wheelchair", "accessibility", "elevators", "ramps", "accessible hostel"],
        [
            "Is the campus accessible for wheelchair users?",
            "Are elevators and ramps available in every academic building?",
        ],
    ),
    _faq(
        "fac-13",
        "Campus Facilities",
        "What tools are inside the Innovation Makerspace and can any student use them?",
        """The **Aurelia Makerspace & FabLab** is open to students across *all* majors after completing a 45-minute safety induction:

- Includes FDM/SLA 3D printers, CO2 laser cutters, CNC mills, PCB prototyping stations, and oscilloscope benches.
- Basic prototyping filaments and components for academic courses and club builds are provided free via your department token allowance.""",
        ["makerspace", "3d printer", "fablab", "laser cutter", "pcb", "robotics lab"],
        [
            "Can first year students use the 3D printers in the Makerspace?",
            "How do I get access to the FabLab for hardware prototyping?",
        ],
    ),
    _faq(
        "fac-14",
        "Campus Facilities",
        "Are there ATMs, bank branches, and courier/parcel lockers on campus?",
        """Yes. Two **24/7 multi-bank ATMs** and an on-campus banking kiosk sit beside the Student Center. Additionally, **Smart Parcel Lockers** near the Main Gate securely receive Amazon/Flipkart/courier deliveries—students receive an OTP SMS to pick up packages at any hour.""",
        ["atm", "bank", "parcel", "courier", "amazon delivery", "lockers"],
        [
            "Where do online shopping parcels get delivered on campus?",
            "Is there an ATM inside the university campus?",
        ],
    ),
    # =========================================================================
    # 8. STUDENT SERVICES (14 FAQs)
    # =========================================================================
    _faq(
        "stu-01",
        "Student Services",
        "How do I get my Student ID card or replace a lost one?",
        """New students receive their RFID-enabled **Smart Student ID Card** during Orientation Week upon completing biometric & photo check-in:

- **Lost or Damaged Card:** Report immediately under `ERP > Student Services > ID Card Replacement` to deactivate the lost card's hostel/library RFID access.
- Pay the nominal ₹250 re-issuance fee and collect your replacement card from the **Student Services Desk** within **2 working days**.""",
        ["id card", "student id", "rfid", "lost card", "replacement", "smart card"],
        [
            "I lost my college ID card how do I get a new one?",
            "When do freshers get their student ID cards?",
        ],
    ),
    _faq(
        "stu-02",
        "Student Services",
        "How do I reset my Student ERP Portal or university email password?",
        """If you are locked out of `erp.aurelia.edu.example` or your `@aurelia.edu.example` Workspace account:

- **Self-Service Reset:** Click **Forgot Password** on the SSO login screen to receive a recovery OTP on your registered personal email or mobile number.
- **Locked Account / Changed Phone:** Visit the **IT Service Desk** (Academic Block A-102) with your physical ID card or email `ithelp@aurelia.edu.example` for identity-verified recovery within 2 hours.""",
        ["erp", "password reset", "login", "sso", "university email", "forgot password", "locked"],
        [
            "I forgot my ERP password how do I log in?",
            "How do I activate or reset my official college email ID?",
            "Account locked on student portal",
        ],
    ),
    _faq(
        "stu-03",
        "Student Services",
        "How can I request a Bonafide Certificate or Fee Receipt for visa or passport use?",
        """**Bonafide Enrollment Certificates**, **Character Certificates**, and **Official Fee Payment Statements** are generated digitally via **ERP**:

1. Open **ERP > Services > Certificates**.
2. Select the exact purpose (*Passport, Visa, Internship, Bank Loan, Scholarship*).
3. Digitally signed PDFs with QR verification generate instantly for standard requests (or within **24 hours** if customized embassy wording is needed).""",
        ["bonafide", "certificate", "enrollment letter", "passport", "visa", "character certificate", "fee receipt"],
        [
            "How do I get a bonafide certificate for my passport?",
            "Where can I download my official tuition fee receipt?",
            "Need an enrollment verification letter for visa",
        ],
    ),
    _faq(
        "stu-04",
        "Student Services",
        "Does the university offer confidential mental health counseling?",
        """Yes. The **Aurelia Wellbeing & Counseling Center** provides **free, strictly confidential** 1-on-1 therapy and stress-management support by licensed clinical psychologists:

- **Booking:** Schedule in-person or video sessions anonymously via `wellbeing.aurelia.edu.example` or walk in Monday–Saturday (9:00 AM – 6:30 PM).
- **24/7 Crisis Helpline:** Call the dedicated Campus Wellness Hotline (`+91-000-111-2233`, Demo placeholder) anytime—counseling records are **never** linked to academic transcripts or shared with parents/faculty without explicit consent (except where legally required for imminent safety).""",
        ["counseling", "mental health", "therapist", "stress", "anxiety", "confidential", "wellness", "helpline"],
        [
            "Is there a therapist or counselor on campus?",
            "Will my parents or professors find out if I visit counseling?",
            "Free mental health support for students",
        ],
    ),
    _faq(
        "stu-05",
        "Student Services",
        "How do I report ragging, harassment, or file a formal student grievance?",
        """Aurelia University (Demo) enforces a **Zero-Tolerance Policy** against ragging, bullying, and sexual or workplace harassment:

- **24/7 Anti-Ragging & ICC Helpline:** Submit confidential or anonymous reports via `care.aurelia.edu.example` or call Campus Security immediately.
- **Grievance Redressal Portal:** Academic, hostel, or administrative complaints receive an automatic ticket ID with a mandatory **7-day escalation SLA** before the **Student Grievance Ombudsman**.""",
        ["anti ragging", "harassment", "icc", "grievance", "complaint", "bullying", "anonymous report"],
        [
            "Where can I anonymously report ragging or harassment?",
            "How do I file a complaint about hostel or academic issues?",
            "Who handles student grievances?",
        ],
    ),
    _faq(
        "stu-06",
        "Student Services",
        "How do students join or start a new student club or technical society?",
        """Over **45 student-led clubs** (Robotics, AI Guild, Music, Dramatics, Debate, Photography, Social Impact) recruit new members every **August** at the **Student Involvement Fair**:

- **Joining:** Sign up directly on `campuslife.aurelia.edu.example` (zero mandatory fee for most clubs).
- **Starting a New Club:** Gather **15 founding student signatures**, draft a 1-page charter, nominate a Faculty Advisor, and submit to the **Student Activities Council** for annual budget eligibility.""",
        ["clubs", "societies", "extracurricular", "start a club", "fests", "student council"],
        [
            "How do I join coding or robotics clubs?",
            "Can students start a new club on campus?",
            "When does club recruitment happen?",
        ],
    ),
    _faq(
        "stu-07",
        "Student Services",
        "What support is available for international students regarding visas and FRRO?",
        """The **Office of International Student Affairs (OISA)** guides all foreign students through mandatory **FRRO Registration** within 14 days of arrival, annual **Student Visa extensions**, local SIM/bank account setup, and cultural orientation. Dedicated peer buddies are paired with incoming international students prior to landing.""",
        ["frro", "visa extension", "international student office", "oisa", "foreign", "immigration"],
        [
            "Does the college help international students with FRRO and visa renewal?",
            "Who helps foreign students settle in during the first week?",
        ],
    ),
    _faq(
        "stu-08",
        "Student Services",
        "How do I access software licenses like MATLAB, JetBrains, GitHub Pro, or Office 365?",
        """Your `@aurelia.edu.example` email unlocks complimentary academic software suites:

- **Included Free:** Microsoft 365 (1 TB OneDrive), MATLAB Campus License, Autodesk Fusion/AutoCAD, Figma Education, JetBrains All Products Pack, and GitHub Student Developer Pack.
- Download installers and license keys inside the **IT Software Portal** (`software.aurelia.edu.example`).""",
        ["software", "matlab", "jetbrains", "office 365", "github", "license", "student email"],
        [
            "How do I get free MATLAB or Microsoft Office with my college email?",
            "What student discounts or free software come with campus email?",
        ],
    ),
    _faq(
        "stu-09",
        "Student Services",
        "Does the university issue travel concession certificates for trains or buses?",
        """Yes. Outstation students traveling home during official winter/summer breaks or attending approved inter-college events may request **Railway / Metro Concession Forms** under `ERP > Student Services > Travel Concession`. Processed forms can be collected from the Student Affairs Counter within 24 hours.""",
        ["railway concession", "train", "bus pass", "travel concession", "vacation"],
        [
            "Can I get a railway concession form to travel home during holidays?",
            "How to apply for student metro or bus concession?",
        ],
    ),
    _faq(
        "stu-10",
        "Student Services",
        "Are on-campus part-time jobs available for students?",
        """Yes! Under the **On-Campus Student Work-Study Program**, full-time students in good standing can work up to **10 hours/week** as Library Assistants, Lab Peer Tutors, IT Helpdesk Associates, or Campus Ambassadors, earning an hourly stipend credited monthly without interfering with classes.""",
        ["part time job", "on campus job", "work study", "peer tutor", "library assistant"],
        [
            "Can students work part-time on campus to earn extra money?",
            "How to apply for campus work-study jobs?",
        ],
    ),
    _faq(
        "stu-11",
        "Student Services",
        "How can I update my personal contact details, phone number, or emergency contact in ERP?",
        """Students can update their local address, personal phone, and emergency guardian contacts anytime under **ERP > My Profile > Contact Information**. Changes to **legal name, date of birth, or parent name** require uploading a government ID/gazette notification for Registrar verification.""",
        ["update phone", "change address", "name correction", "profile", "emergency contact", "erp"],
        [
            "How do I change my phone number or address in college records?",
            "Process for correcting a spelling mistake in my name on ERP",
        ],
    ),
    _faq(
        "stu-12",
        "Student Services",
        "How does the university organize student cultural and technical festivals?",
        """Two flagship annual festivals are hosted by student councils with institutional backing: **Technova** (Annual Tech & Hackathon Festival in February) and **Aura** (Cultural, Music & Arts Festival in October). Registered clubs can pitch flagship events and claim sponsorship support through the **Student Senate**.""",
        ["fest", "festival", "hackathon", "cultural fest", "technova", "events"],
        [
            "Does the university have an annual tech fest or cultural festival?",
            "How do student clubs get funding for college fest events?",
        ],
    ),
    _faq(
        "stu-13",
        "Student Services",
        "Who do I contact in case of a campus safety or late-night emergency?",
        """Campus Security operates **24/7/365** with CCTV monitoring across common corridors, emergency call boxes, and female/male rapid-response marshals:

- **24/7 Security Control Room (Demo):** Extension `100` on campus phones or `+91-000-111-9999` (Demo placeholder).
- **Safe Escort Service:** Any student walking late between labs and hostels after 10:00 PM can request a free security shuttle escort via the Campus Safety App.""",
        ["emergency", "security", "safety", "night escort", "helpline", "police"],
        [
            "Who should I call in a campus emergency at night?",
            "Is there a safe escort or late night security service on campus?",
        ],
    ),
    _faq(
        "stu-14",
        "Student Services",
        "What happens to my university email and cloud storage after graduation?",
        """Upon graduation, your `@aurelia.edu.example` mailbox transitions into a **Lifetime Alumni Forwarding Alias** (`alumni.aurelia.edu.example`), while active 1 TB educational cloud drive quotas remain active for **6 months post-convocation** so you have ample time to archive coursework and projects.""",
        ["after graduation", "alumni email", "onedrive", "storage", "account expiry"],
        [
            "Do I lose my college email ID after I graduate?",
            "How long do we keep cloud storage after completing the degree?",
        ],
    ),
]

# Verify count at import time in tests, currently 8 * 14 = 112 FAQs
assert len(UNIVERSITY_FAQS) == 112, f"Expected 112 FAQs, got {len(UNIVERSITY_FAQS)}"
