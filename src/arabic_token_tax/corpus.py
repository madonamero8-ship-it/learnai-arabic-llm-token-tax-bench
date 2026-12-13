"""60-document paired English/Arabic enterprise corpus across 6 MENA/GCC verticals.

Each `PairedDocument` contains semantically equivalent English and Arabic enterprise
text reflecting real-world Unicode artifacts found in GCC and Egyptian production
pipelines (Eastern Arabic-Indic numerals, tatweel/kashida justification from Word/PDF
legal templates, optional legal/clinical tashkeel, BiDi marks from WhatsApp/PDF/ICD-10
mixed spans, and verbose Arabic JSON keys in ERP/ReAct tool payloads).

Verticals (10 paired documents each = 60 pairs total):
1. `financial_disclosures`     — SEC 10-Q/8-K style vs. Tadawul (TASI), DFM, ADX, EGX30, QSE
2. `regulatory_compliance`     — EU GDPR vs. Saudi SDAIA PDPL, UAE DIFC Reg 10, QDPPL, Egypt PDPL
3. `commercial_contracts`      — GCC/MENA MSA, SLA, NDA, procurement, arbitration & penalty clauses
4. `customer_support_whatsapp` — Gulf & Egyptian WhatsApp Business / CRM enterprise tickets
5. `healthcare_claims`         — NPHIES / DHA / Shafafiya / UHIS pre-auth & clinical discharge notes
6. `erp_rag_chunks`            — SAP/Oracle invoices, HR policies & multi-turn ReAct JSON payloads
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple


@dataclass(frozen=True)
class PairedDocument:
    """One semantically aligned English/Arabic enterprise document pair."""

    doc_id: str
    vertical: str
    vertical_label_en: str
    vertical_label_ar: str
    title_en: str
    title_ar: str
    region: str
    english: str
    arabic: str
    json_payload_en: Optional[Dict[str, Any]] = None
    json_payload_ar: Optional[Dict[str, Any]] = None


VERTICAL_METADATA: Dict[str, Dict[str, str]] = {
    "financial_disclosures": {
        "label_en": "Financial Disclosures (Tadawul / DFM / EGX30)",
        "label_ar": "الإفصاحات المالية (تداول / سوق دبي / البورصة المصرية)",
        "short_en": "Financial Filings",
    },
    "regulatory_compliance": {
        "label_en": "Regulatory Compliance (SDAIA PDPL / DIFC / QDPPL)",
        "label_ar": "الامتثال التنظيمي (حماية البيانات / سدايا / DIFC)",
        "short_en": "Regulatory & PDPL",
    },
    "commercial_contracts": {
        "label_en": "Commercial Contracts (MSA / SLA / NDA / Procurement)",
        "label_ar": "العقود التجارية (MSA / SLA / عدم الإفصاح / المشتريات)",
        "short_en": "Commercial Contracts",
    },
    "customer_support_whatsapp": {
        "label_en": "Customer Support (Gulf & Egyptian WhatsApp/CRM)",
        "label_ar": "دعم العملاء (واتساب الأعمال وأنظمة CRM الخليجية والمصرية)",
        "short_en": "WhatsApp & CRM",
    },
    "healthcare_claims": {
        "label_en": "Healthcare Claims (NPHIES / DHA / Clinical Notes)",
        "label_ar": "مطالبات الرعاية الصحية (نفيس / هيئة صحة دبي / التقارير السريرية)",
        "short_en": "Healthcare Claims",
    },
    "erp_rag_chunks": {
        "label_en": "ERP RAG Chunks & ReAct JSON Payloads (SAP / ZATCA)",
        "label_ar": "مقاطع أنظمة ERP وبيانات JSON لوكلاء الذكاء الاصطناعي",
        "short_en": "ERP & Agent JSON",
    },
}


PAIRED_CORPUS: Tuple[PairedDocument, ...] = (
    # =========================================================================
    # 1. FINANCIAL DISCLOSURES (10 paired docs: fin_01 .. fin_10)
    # =========================================================================
    PairedDocument(
        doc_id="fin_01",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Q3 Interim Consolidated Earnings Release (Tadawul TASI)",
        title_ar="إعلان النتائج المالية الأولية للربع الثالث (تداول)",
        region="Saudi Arabia (TASI)",
        english=(
            "Riyadh Industrial Holdings (TASI: 2290) announced interim consolidated revenues of "
            "SAR 1,482.6 million for Q3 2026, representing a 14.8% year-on-year increase compared "
            "to SAR 1,291.5 million in Q3 2025. Gross profit rose 18.2% to SAR 467.4 million, "
            "expanding gross margin by 90 basis points to 31.5%. Net income after Zakat and tax "
            "reached SAR 219.8 million, supported by higher domestic industrial demand and lower "
            "freight unit costs across the Riyadh and Dammam distribution corridors."
        ),
        arabic=(
            "\u200fأعلنت شركة الرياض القابضة للصناعات (\u200eTASI: 2290\u200f) عن تحقيق إيـــرادات موحدة أولية "
            "بقيمة ١٬٤٨٢٫٦ مليون ريال سعودي خلال الربع الثالث من عام ٢٠٢٦، بنمو سنوي نسبته ١٤٫٨٪ "
            "مقارنةً بمبلغ ١٬٢٩١٫٥ مليون ريال في الربع المماثل من عام ٢٠٢٥. وارتفع إجمالي الربـــح "
            "بنسبة ١٨٫٢٪ ليصل إلى ٤٦٧٫٤ مليون ريال، مما رفع هامش الربح الإجمالي بمقدار ٩٠ نقطة أساس "
            "إلى ٣١٫٥٪. وبلغ صافي الدخل بعد الزكاة والضريبة ٢١٩٫٨ مليون ريال، مدعوماً بارتفاع الطلب "
            "الصناعي المحلي وانخفاض تكلفة الشحن للوحدة عبر ممرات التوزيع في الرياض والدمام."
        ),
    ),
    PairedDocument(
        doc_id="fin_02",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Cash Dividend Distribution Announcement (Dubai DFM)",
        title_ar="إعلان توزيع أرباح نقدية للمساهمين (سوق دبي المالي)",
        region="UAE (DFM)",
        english=(
            "The Board of Directors of Emirates Logistics & Ports PJSC (DFM: ELPP) approved an "
            "interim cash dividend distribution of AED 385.0 million for H1 2026, equivalent to "
            "AED 0.14 per ordinary share or 14.0% of paid-up share capital. Shareholders registered "
            "in the Dubai Financial Market depository by the record date of 24 September 2026 will "
            "receive direct electronic disbursements within 15 business days via their designated "
            "clearing banks."
        ),
        arabic=(
            "\u200fوافق مجلس إدارة شركة الإمارات للخدمات اللوجستية والموانئ ش.م.ع (\u200eDFM: ELPP\u200f) على "
            "توزيـــع أرباح نقدية مرحلية بقيمة ٣٨٥٫٠ مليون درهم إماراتي عن النصف الأول من عام ٢٠٢٦، "
            "بواقع ٠٫١٤ درهم لكل سهم عادي أو ما يعادل ١٤٫٠٪ من رأس المال المدفوع. وسوف يحصل "
            "المساهمون المقيدون في سجل الإيداع لدى سوق دبي المالي بتاريخ الاستحقاق ٢٤ سبتمبر ٢٠٢٦ "
            "على التحويلات الإلكترونية المباشرة خلال ١٥ يوم عمل عبر بنوك المقاصة المعتمدة لديهم."
        ),
    ),
    PairedDocument(
        doc_id="fin_03",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="EGX30 Manufacturing Export & FX Margin Update",
        title_ar="تحديث صادرات التصنيع وهوامش العملة الأجنبية (البورصة المصرية)",
        region="Egypt (EGX30)",
        english=(
            "Nile Home Appliances Manufacturing S.A.E. (EGX: NHAM) reported nine-month export "
            "revenues of USD 142.4 million alongside domestic sales of EGP 9,840 million. Export "
            "proceeds covered 118% of imported component letters of credit, reducing net foreign "
            "exchange exposure. EBITDA reached EGP 2,615 million at a 17.6% margin, while net debt "
            "to EBITDA improved from 1.85x to 1.32x following disciplined working-capital collection."
        ),
        arabic=(
            "\u200fأفصحت شركة النيل لتصنيع الأجهزة المنزلية ش.م.م (\u200eEGX: NHAM\u200f) عن تسجيل إيرادات "
            "تصديـــر خلال تسعة أشهر بقيمة ١٤٢٫٤ مليون دولار أمريكي، إلى جانب مبيعات محلية بقيمة "
            "٩٬٨٤٠ مليون جنيه مصري. وقد غطت حصيلة الصادرات ١١٨٪ من اعتمادات استيراد المكونات، مما "
            "خفض صافي التعرض لمخاطر الصرف الأجنبي. وبلغت الأرباح قبل الفوائد والضرائب والإهلاك "
            "٢٬٦١٥ مليون جنيه بهامش ١٧٫٦٪، بينما تحسّن صافي الدين إلى الأرباح التشغيلية من ١٫٨٥ مرة "
            "إلى ١٫٣٢ مرة بفضل انضباط تحصيل رأس المال العامل."
        ),
    ),
    PairedDocument(
        doc_id="fin_04",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Senior Unsecured Sukuk Issuance Filing (Saudi CMA)",
        title_ar="إفصاح إصدار صكوك أولوية غير مضمونة (هيئة السوق المالية)",
        region="Saudi Arabia (TASI)",
        english=(
            "Gulf Energy Infrastructure Co. completed the private placement of SAR 2,000 million "
            "in 5-year senior unsecured Murabaha-Wakala Sukuk maturing on 18 November 2031. The "
            "offering was 3.4x oversubscribed by institutional investors across Riyadh, Abu Dhabi, "
            "and London, pricing at a fixed periodic distribution rate of 5.35% per annum. Net "
            "proceeds will refinance short-term revolving facilities and fund 420 MW of grid-scale "
            "battery storage projects."
        ),
        arabic=(
            "\u200fأتمت شركة الخليج للبنية التحتية للطاقة الطرح الخاص لإصدار صكـــوك أولوية غير مضمونة "
            "بصيغة المرابحة والوكالة بقيمة ٢٬٠٠٠ مليون ريال سعودي لأجل ٥ سنوات تستحق في ١٨ نوفمبر "
            "٢٠٣١. وتجاوزت تغطية الطرح ٣٫٤ مرة من قِبل المستثمرين المؤسسيين في الرياض وأبوظبي ولندن، "
            "وبعائد دوري ثابت قدره ٥٫٣٥٪ سنوياً. وستُستخدم صافي المتحصلات في إعادة تمويل التسهيلات "
            "الائتمانية قصيرة الأجل وتمويل مشاريع تخزين الطاقة بالبطاريات بقدرة ٤٢٠ ميجاواط."
        ),
    ),
    PairedDocument(
        doc_id="fin_05",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Quarterly Zakat & Deferred Tax Provision Note",
        title_ar="إيضاح مخصص الزكاة وضريبة الدخل المؤجلة الربع سنوي",
        region="Saudi Arabia (TASI)",
        english=(
            "During the nine-month period ended 30 September 2026, the Group recognized Zakat "
            "expense of SAR 34.2 million and foreign subsidiary income tax of SAR 11.7 million in "
            "accordance with ZATCA regulations and IAS 12. The Group has finalized all Zakat "
            "assessments with ZATCA up to fiscal year 2023 with no material disputed liabilities "
            "remaining on the consolidated statement of financial position."
        ),
        arabic=(
            "\u200fخلال فترة التسعة أشهر المنتهية في ٣٠ سبتمبر ٢٠٢٦، أثبتت المجموعة مصروف الزكـــاة بمبلغ "
            "٣٤٫٢ مليون ريال سعودي وضريبة دخل الشركات التابعة الأجنبية بمبلغ ١١٫٧ مليون ريال وفقاً "
            "للوائح هيئة الزكاة والضريبة والجمارك ومعيار المحاسبة الدولي رقم ١٢. وقد أنهت المجموعة "
            "جميع الربوط الزكوية النهائية مع الهيئة حتى السنة المالية ٢٠٢٣ دون وجود التزامات جوهرية "
            "متنازع عليها في قائمة المركز المالي الموحدة."
        ),
    ),
    PairedDocument(
        doc_id="fin_06",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Qatar Exchange Banking Asset Quality & NPL Disclosure",
        title_ar="إفصاح جودة الأصول والقروض المتعثرة لبنك مدرج (بورصة قطر)",
        region="Qatar (QSE)",
        english=(
            "Doha Commercial & Corporate Bank Q.P.S.C. reported total assets of QAR 194.5 billion "
            "as of 30 June 2026, up 6.4% year-on-year. The non-performing loan (NPL) ratio stood "
            "at 2.15% with a Stage 3 expected credit loss coverage ratio of 104.8%. Common Equity "
            "Tier 1 (CET1) capital adequacy remained strong at 14.9%, comfortably exceeding Qatar "
            "Central Bank minimum regulatory buffers."
        ),
        arabic=(
            "\u200fأعلن بنك الدوحة التجاري والشركات ش.م.ع.ق عن بلوغ إجمالي الأصول ١٩٤٫٥ مليار ريال "
            "قطري كما في ٣٠ يونيو ٢٠٢٦، بزيادة سنوية قدرها ٦٫٤٪. واستقرت نسبة القروض المتعثـــرة "
            "عند ٢٫١٥٪ مع نسبة تغطية لمخصصات خسائر الائتمان المتوقعة للمرحلة الثالثة بلغت ١٠٤٫٨٪. "
            "كما حافظ معدل كفاية رأس المال الأساسي للشريحة الأولى (\u200eCET1\u200f) على متانته عند ١٤٫٩٪، "
            "متجاوزاً بشكل مريح الحد الأدنى للمتطلبات الرقابية لمصرف قطر المركزي."
        ),
    ),
    PairedDocument(
        doc_id="fin_07",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Capital Expenditure & Factory Automation Guidance (ADX)",
        title_ar="توجيهات الإنفاق الرأسمالي وأتمتة المصانع (سوق أبوظبي)",
        region="UAE (ADX)",
        english=(
            "Management revised full-year 2026 capital expenditure guidance to AED 610 million, "
            "reflecting accelerated investment in automated cold-chain warehousing in Khalifa "
            "Industrial Zone (KEZAD) and predictive maintenance sensors across 14 packaging lines. "
            "The automation program is projected to lower per-unit conversion cost by 8.5% and "
            "deliver an unlevered internal rate of return exceeding 19.0% over seven years."
        ),
        arabic=(
            "\u200fعدّلت الإدارة توجيهات الإنفاق الرأسمالي لكامل عام ٢٠٢٦ لتبلغ ٦١٠ مليون درهم إماراتي، "
            "بما يعكس تسريع الاستثمار في مستودعات سلسلة التبريد المؤتمتة في منطقة خليفة الصناعية "
            "(\u200eKEZAD\u200f) ومستشعرات الصيانة التنبؤية عبر ١٤ خط تعبئة وتغليف. ومن المتوقع أن يخفض "
            "برنامج الأتمتة تكلفة التحويل للوحدة بنسبة ٨٫٥٪ وأن يحقق معدل عائد داخلي غير ممول "
            "بالدين يتجاوز ١٩٫٠٪ على مدى سبع سنوات."
        ),
    ),
    PairedDocument(
        doc_id="fin_08",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Material Related-Party Commercial Lease Disclosure",
        title_ar="إفصاح جوهري عن عقد إيجار تجاري مع طرف ذي علاقة",
        region="Saudi Arabia (TASI)",
        english=(
            "Pursuant to Article 71 of the Saudi Companies Law, the Company discloses a 3-year "
            "warehouse lease renewal with Al-Majd Real Estate Development LLC, an entity in which "
            "a non-executive board member holds an indirect 28% stake. Annual rent is fixed at "
            "SAR 12.4 million based on two independent Taqeem-certified valuations, with no "
            "preferential terms granted and full ratification scheduled for the upcoming Ordinary "
            "General Assembly."
        ),
        arabic=(
            "\u200fعملاً بأحكام المادة ٧١ من نظام الشركات السعودي، تُفصح الشركة عن تجديد عقد إيجار "
            "مستودع لمدة ٣ سنوات مع شركة المجد للتطوير العقاري المحدودة، وهي جهة يملك فيها عضو "
            "مجلس إدارة غير تنفيذي حصة غير مباشرة بنسبة ٢٨٪. وقد حُدّد الإيجار السنوي بمبلغ ١٢٫٤ "
            "مليون ريال سعودي استناداً إلى تقييمين مستقلين معتمدين من الهيئة السعودية للمقيمين "
            "المعتمدين، دون أي شروط تفضيلية، على أن يُعرض العقد للترخيص في الجمعية العامة العادية المقبلة."
        ),
    ),
    PairedDocument(
        doc_id="fin_09",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Operating Segment Revenue & Margin Breakdown",
        title_ar="تفصيل إيرادات وهوامش القطاعات التشغيلية",
        region="Egypt (EGX30)",
        english=(
            "Across operating segments in Q2 2026, Enterprise Cloud & Managed Services contributed "
            "46.2% of consolidated revenue (EGP 1,155 million) with an operating margin of 29.4%. "
            "Digital Payments & Merchant Acquiring generated 35.8% of revenue (EGP 895 million) "
            "at a 24.1% margin, while Legacy Hardware Integration declined to 18.0% of total sales "
            "as clients migrated toward recurring SaaS subscriptions."
        ),
        arabic=(
            "\u200fعلى مستوى القطاعات التشغيلية في الربع الثاني من عام ٢٠٢٦، ساهم قطاع الحوسبة السحابية "
            "والخدمات المُدارة للمؤسسات بنسبة ٤٦٫٢٪ من الإيرادات الموحدة (١٬١٥٥ مليون جنيه مصري) "
            "بهامش تشغيلي قدره ٢٩٫٤٪. وحقق قطاع المدفوعات الرقمية وقبول التجار ٣٥٫٨٪ من الإيرادات "
            "(٨٩٥ مليون جنيه) بهامش ٢٤٫١٪، بينما تراجعت مساهمة تكامل الأجهزة التقليدية إلى ١٨٫٠٪ "
            "من إجمالي المبيعات مع تحوّل العملاء نحو اشتراكات البرمجيات السحابية المتكررة."
        ),
    ),
    PairedDocument(
        doc_id="fin_10",
        vertical="financial_disclosures",
        vertical_label_en=VERTICAL_METADATA["financial_disclosures"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["financial_disclosures"]["label_ar"],
        title_en="Syndicated Credit Facility Covenant Compliance Certificate",
        title_ar="شهادة الالتزام بالتعهدات المالية لتسهيل ائتماني مشترك",
        region="UAE (DFM)",
        english=(
            "As of 30 September 2026, the Borrower remained in full compliance with all financial "
            "covenants under the USD 450 million Syndicated Murabaha Facility Agreement. Reported "
            "Interest Coverage Ratio stood at 7.4x against the minimum threshold of 3.5x, and "
            "Total Leverage Ratio was 1.65x versus the maximum permitted ceiling of 3.25x. Cash "
            "and undrawn committed liquidity lines totaled USD 188.5 million."
        ),
        arabic=(
            "\u200fكما في ٣٠ سبتمبر ٢٠٢٦، ظل المقترض ملتزماً بالكامل بجميع التعهدات المالية المنصوص "
            "عليها في اتفاقية تسهيل المرابحة المشترك بقيمة ٤٥٠ مليون دولار أمريكي. وبلغت نسبة "
            "تغطية الفوائد المُسجلة ٧٫٤ مرة مقابل الحد الأدنى المطلوب البالغ ٣٫٥ مرة، فيما بلغت "
            "نسبة الرافعة المالية الإجمالية ١٫٦٥ مرة مقابل السقف الأقصى المسموح به البالغ ٣٫٢٥ مرة. "
            "وبلغ إجمالي النقد وخطوط السيولة الملتزم بها غير المسحوبة ١٨٨٫٥ مليون دولار أمريكي."
        ),
    ),
    # =========================================================================
    # 2. REGULATORY COMPLIANCE (10 paired docs: reg_01 .. reg_10)
    # =========================================================================
    PairedDocument(
        doc_id="reg_01",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Saudi SDAIA PDPL Personal Data Breach Notification Clause",
        title_ar="بند الإبلاغ عن تسرب البيانات الشخصية وفق نظام سدايا",
        region="Saudi Arabia (SDAIA PDPL)",
        english=(
            "Under Article 20 of the Saudi Personal Data Protection Law (PDPL) and its Implementing "
            "Regulations issued by SDAIA, the Data Controller must notify the Competent Authority "
            "within 72 hours of becoming aware of any personal data breach that may cause material "
            "harm to data subjects. The notification must describe the categories of affected "
            "records, estimated headcount, root cause analysis, and immediate containment measures."
        ),
        arabic=(
            "\u200fبموجب المادة ٢٠ من نظام حماية البيانات الشخصية السعودي ولائحته التنفيذية الصادرة عن "
            "الهيئة السعودية للبيانات والذكاء الاصطناعي (سدايا)، يَلْتَزِمُ المُتَحَكِّمُ بإشعار الجهة "
            "المختصة خلال ٧٢ ساعة من علمه بأي تسرّب للبيانات الشخصية قد يُلحق ضرراً جسيماً بأصحاب "
            "البيانات. ويجب أن يتضمن الإشعار وصفاً لفئات السجلات المتأثرة، والعدد التقديري للمتضررين، "
            "وتحليل السبب الجذري، وإجراءات الاحتواء الفورية المتخذة."
        ),
    ),
    PairedDocument(
        doc_id="reg_02",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="UAE DIFC Data Protection Regulation 10 — Autonomous AI Systems",
        title_ar="لائحة حماية البيانات رقم ١٠ لمركز دبي المالي — الأنظمة الذكية المستقلة",
        region="UAE (DIFC Reg 10)",
        english=(
            "Pursuant to DIFC Data Protection Regulation 10 governing Autonomous and Semi-Autonomous "
            "Systems, any deployer operating high-risk generative AI or automated decision engines "
            "must appoint an Autonomous Systems Officer, publish a plain-language algorithmic "
            "transparency notice, maintain human-in-the-loop override controls, and conduct annual "
            "bias and drift audits logged for inspection by the DIFC Commissioner."
        ),
        arabic=(
            "\u200fاستناداً إلى لائحة حماية البيانات رقم ١٠ الصادرة عن مركز دبي المالي العالمي بشأن "
            "الأنظمة المستقلة وشبه المستقلة، يَتَعَيَّنُ على كل جهة مُشَغِّلَة لأنظمة ذكاء اصطناعي "
            "توليدي عالية المخاطر أو محركات قرار آلي تعيين مسؤول للأنظمة المستقلة، ونشر إشعار "
            "شفافية خوارزمية بلغة واضحة، وتوفير ضوابط تدخل بشري لإلغاء القرار، وإجراء تدقيق سنوي "
            "للتحيز والانحراف يُحفظ للفحص من قِبل مفوض المركز."
        ),
    ),
    PairedDocument(
        doc_id="reg_03",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Cross-Border Personal Data Transfer Safeguards (PDPL & GDPR)",
        title_ar="ضوابط نقل البيانات الشخصية خارج الحدود الجغرافية",
        region="GCC & EU Cross-Border",
        english=(
            "Cross-border transfer of personal data outside the Kingdom to jurisdictions lacking "
            "an adequacy decision is strictly prohibited unless executed under approved Standard "
            "Contractual Clauses (SCCs), Binding Common Rules, or explicit documented risk "
            "assessments. Controllers must ensure that transferred datasets are minimized strictly "
            "to the stated processing purpose and encrypted in transit using TLS 1.3 and AES-256."
        ),
        arabic=(
            "\u200fيُحْظَرُ حَظْراً تاماً نقل البيانات الشخصية خارج حدود المملكة إلى دول لا تتمتع بقرار "
            "كفاية مستوى الحماية، إلا بموجب البنود التعاقدية القياسية المعتمدة، أو القواعد المشتركة "
            "المُلزمة، أو تقييم مخاطر موثق ومعتمد. ويجب على المُتَحَكِّمين ضمان تقليص البيانات المنقولة "
            "إلى الحد الأدنى اللازم لغرض المعالجة المعلن وتشفيرها أثناء النقل باستخدام معايير "
            "\u200eTLS 1.3\u200f و\u200eAES-256\u200f."
        ),
    ),
    PairedDocument(
        doc_id="reg_04",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Qatar Personal Data Privacy Protection Law (Law No. 13 of 2016)",
        title_ar="التزامات قانون حماية خصوصية البيانات الشخصية القطري رقم ١٣ لسنة ٢٠١٦",
        region="Qatar (QDPPL)",
        english=(
            "In accordance with Qatar Law No. 13 of 2016 on Protecting Personal Data Privacy, "
            "processing of special-nature personal data — including health records, biometric "
            "identifiers, and financial credit profiles — requires prior written permission from "
            "the National Cyber Governance and Assurance Affairs (NCGAA) alongside verifiable "
            "explicit consent from the individual data subject."
        ),
        arabic=(
            "\u200fوفقاً لأحكام القانون القطري رقم ١٣ لسنة ٢٠١٦ بشأن حماية خصوصية البيانات الشخصية، "
            "تتطلب معالجة البيانات الشخصية ذات الطبيعة الخاصة — بما في ذلك السجلات الصحية، "
            "والمُعرّفات البيومترية، والملفات الائتمانية المالية — الحصول على تصريح كتابي مسبق من "
            "الجهة المختصة بحوكمة الأمن السيبراني، إلى جانب موافقة صريحة وقابلة للإثبات من الفرد "
            "صاحب البيانات."
        ),
    ),
    PairedDocument(
        doc_id="reg_05",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Egypt Personal Data Protection Law No. 151 of 2020 — DPO & Registry",
        title_ar="قانون حماية البيانات الشخصية المصري رقم ١٥١ لسنة ٢٠٢٠ — مسؤول الحماية",
        region="Egypt (Law 151/2020)",
        english=(
            "Under Egypt Law No. 151 of 2020, every corporate Data Controller and Data Processor "
            "must designate a qualified Data Protection Officer (DPO) registered with the Personal "
            "Data Protection Center. The DPO is responsible for maintaining the electronic register "
            "of processing operations, handling data subject access and erasure requests within "
            "six working days, and overseeing periodic compliance audits."
        ),
        arabic=(
            "\u200fبمقتضى القانون المصري رقم ١٥١ لسنة ٢٠٢٠ لحماية البيانات الشخصية، يَلْتَزِمُ كل مُتَحَكِّمٍ "
            "ومُعَالِجٍ للبيانات في الشركات بتعيين مسؤول مؤهل لحماية البيانات الشخصية مُقَيَّد لدى مركز "
            "حماية البيانات الشخصية. ويتولى المسؤول إدارة السجل الإلكتروني لعمليات المعالجة، والرد "
            "على طلبات أصحاب البيانات بالاطلاع أو المحو خلال ستة أيام عمل، والإشراف على عمليات "
            "التدقيق الدورية للامتثال."
        ),
    ),
    PairedDocument(
        doc_id="reg_06",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Saudi NCA Essential Cybersecurity Controls (ECC-2) — Cloud Residency",
        title_ar="الضوابط الأساسية للأمن السيبراني (NCA ECC-2) — استضافة السحابة",
        region="Saudi Arabia (NCA)",
        english=(
            "Per the National Cybersecurity Authority Cloud Cybersecurity Controls (CCC-2), all "
            "critical infrastructure workloads, sovereign customer databases, and enterprise LLM "
            "inference logs classified as Restricted or Confidential must reside exclusively in "
            "data centers physically located within the Kingdom of Saudi Arabia, with customer-"
            "managed encryption keys (CMEK) stored inside FIPS 140-3 Level 3 HSM modules."
        ),
        arabic=(
            "\u200fوفقاً لضوابط الأمن السيبراني للحوسبة السحابية الصادرة عن الهيئة الوطنية للأمن "
            "السيبراني (\u200eNCA CCC-2\u200f)، يجب استضافة جميع أعباء البنية التحتية الحساسة وقواعد بيانات "
            "العملاء وسجلات استدلال النماذج اللغوية المُصنّفة كـ«مقيّد» أو «سري» حصرياً داخل مراكز "
            "بيانات تقع جغرافياً داخل المملكة العربية السعودية، مع حفظ مفاتيح التشفير المدارة من "
            "العميل داخل وحدات أمان عتادية متوافقة مع معيار \u200eFIPS 140-3\u200f."
        ),
    ),
    PairedDocument(
        doc_id="reg_07",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="SAMA Financial Sector AI Model Risk & Explainability Audit",
        title_ar="تدقيق مخاطر نماذج الذكاء الاصطناعي والشفافية للقطاع المالي (ساما)",
        region="Saudi Arabia (SAMA)",
        english=(
            "Licensed financial institutions deploying credit scoring, anti-money-laundering (AML) "
            "alert triage, or conversational banking agents must maintain an independent Model "
            "Validation inventory. Every production prompt template, fine-tuned adapter weight, "
            "and retrieval threshold requires formal change-board approval, hallucination stress-"
            "testing, and immutable audit logging retained for a minimum of five years."
        ),
        arabic=(
            "\u200fيجب على المؤسسات المالية المرخصة التي تُشغّل نماذج التقييم الائتماني، أو فرز تنبيهات "
            "مكافحة غسل الأموال، أو وكلاء المحادثة المصرفية الاحتفاظ بسجل مستقل للتحقق من صحة "
            "النماذج. ويتطلب كل قالب توجيه إنتاجي، أو أوزان تدريب مخصصة، أو عتبة استرجاع موافقة "
            "رسمية من لجنة التغيير، واختبارات إجهاد للهلوسة، وسجلات تدقيق غير قابلة للتعديل تُحفظ "
            "لمدة لا تقل عن خمس سنوات."
        ),
    ),
    PairedDocument(
        doc_id="reg_08",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Data Subject Rights — Access, Rectification & Erasure Workflow",
        title_ar="إجراءات حقوق أصحاب البيانات — الوصول والتصحيح والمحو",
        region="GCC / GDPR Aligned",
        english=(
            "Data subjects hold the statutory right to request confirmation of processing, obtain "
            "a machine-readable copy of their personal records, correct inaccurate fields, or "
            "demand permanent deletion once statutory retention obligations expire. Controllers "
            "must fulfill verified requests free of charge within 30 calendar days, extendable "
            "once by an additional 30 days for demonstrably complex multi-system archives."
        ),
        arabic=(
            "\u200fيتمتع أصحاب البيانات بالحق النظامي في طلب تأكيد معالجة بياناتهم، والحصول على نسخة "
            "مقروءة آلياً من سجلاتهم الشخصية، وتصحيح الحقول غير الدقيقة، أو المطالبة بالمحو الدائم "
            "فور انتهاء مدد الاحتفاظ النظامية. ويَلْتَزِمُ المُتَحَكِّمُ بتنفيذ الطلبات الموثّقة مجاناً خلال "
            "٣٠ يوماً تقويمياً، قابلة للتمديد لمرة واحدة لمدة ٣٠ يوماً إضافية في الحالات المعقدة "
            "التي تشمل أرشيفات متعددة الأنظمة."
        ),
    ),
    PairedDocument(
        doc_id="reg_09",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Data Processing Agreement (DPA) — Sub-Processor & PII Redaction",
        title_ar="اتفاقية معالجة البيانات — المعالجون الفرعيون وإخفاء الهوية",
        region="UAE (ADGM)",
        english=(
            "The Processor shall not engage any third-party LLM inference sub-processor without "
            "prior written authorization from the Controller and contractual zero-data-retention "
            "(ZDR) commitments prohibiting model training on client prompts. Prior to external API "
            "transmission, automated middleware must redact national ID numbers, IBANs, phone "
            "numbers, and medical identifiers using deterministic tokenization."
        ),
        arabic=(
            "\u200fلا يَجُوزُ لِلمُعَالِجِ التعاقد مع أي مُعَالِجٍ فرعي لاستدلال النماذج اللغوية دون تفويض كتابي "
            "مسبق من المُتَحَكِّمِ والتزام تعاقدي بعدم الاحتفاظ بالبيانات (\u200eZDR\u200f) يحظر استخدام أوامر "
            "العملاء في تدريب النماذج. وقبل أي إرسال عبر واجهة برمجية خارجية، يجب على الطبقة "
            "الوسيطة إخفاء أرقام الهوية الوطنية، وأرقام الآيبان، والهواتف، والمعرفات الطبية تلقائياً "
            "باستخدام ترميز حتمي."
        ),
    ),
    PairedDocument(
        doc_id="reg_10",
        vertical="regulatory_compliance",
        vertical_label_en=VERTICAL_METADATA["regulatory_compliance"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["regulatory_compliance"]["label_ar"],
        title_en="Automated Profiling & Explicit Consent Audit Record",
        title_ar="سجل التدقيق للتصنيف الآلي والموافقة الصريحة",
        region="Bahrain & GCC PDPL",
        english=(
            "Where an enterprise deploys automated scoring that produces legal or similarly "
            "significant effects — such as insurance underwriting, hiring shortlisting, or "
            "dynamic credit limits — the organization must store timestamped consent artifacts, "
            "offer a clear opt-out path to human review, and document Data Protection Impact "
            "Assessments (DPIAs) before production rollout."
        ),
        arabic=(
            "\u200fعندما تُطَبِّقُ المؤسسة تصنيفاً آلياً يترتب عليه آثار قانونية أو آثار جوهرية مماثلة — "
            "مثل اكتتاب التأمين، أو الفرز المبدئي للتوظيف، أو تحديد الحدود الائتمانية الديناميكية — "
            "يجب عليها حفظ سجلات الموافقة الموثّقة بالطابع الزمني، وإتاحة مسار واضح لطلب المراجعة "
            "البشرية، وتوثيق تقييم أثر حماية البيانات (\u200eDPIA\u200f) قبل الإطلاق التشغيلي."
        ),
    ),
    # =========================================================================
    # 3. COMMERCIAL CONTRACTS (10 paired docs: con_01 .. con_10)
    # =========================================================================
    PairedDocument(
        doc_id="con_01",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Master Services Agreement (MSA) — Scope & Change Orders",
        title_ar="اتفاقية الخدمات الإطارية — نطاق العمل وأوامر التغيير",
        region="Saudi Arabia / GCC",
        english=(
            "Article 4 — Scope of Services and Change Control: The Service Provider shall execute "
            "all deliverables specified in each signed Statement of Work (SOW) in strict accordance "
            "with industry-standard engineering practices. No material modification to scope, "
            "milestone schedules, or fees shall be binding unless memorialized in a written Change "
            "Order signed by authorized representatives of both Parties."
        ),
        arabic=(
            "المـــادة ٤ — نطـــاق الخدمـــات وضبط التغييـــر:   يَلْتَزِمُ مُقَدِّمُ الخِدْمَةِ بتنفيذ جميع "
            "المُخرجات المُحدَّدة في كل بيان عمل مُوقَّع وفقاً لأعلى المعايير الهندسية المعتمدة في "
            "الصناعة.   ولا يُعْتَبَرُ أي تعديل جوهري على النطاق أو الجداول الزمنية للمراحل أو الأتعاب "
            "مُلزِماً لأيٍّ من الطـــرفين ما لم يُوثَّق في أمر تغيير كتابي مُوقَّع من الممثلين المُفوَّضين "
            "لكلا الطـــرفين."
        ),
    ),
    PairedDocument(
        doc_id="con_02",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Enterprise SLA Uptime Commitment & Service Credit Schedule",
        title_ar="اتفاقية مستوى الخدمة (SLA) وجدول خصومات الإتاحة",
        region="UAE / GCC",
        english=(
            "Article 7 — Service Level Availability and Credits: Provider guarantees 99.95% "
            "monthly production uptime excluding scheduled maintenance windows announced at least "
            "72 hours in advance. If monthly availability falls between 99.50% and 99.94%, Client "
            "shall receive a 10% monthly fee credit; below 99.50%, Client shall receive a 25% "
            "credit, and three consecutive breach months entitle Client to terminate without penalty."
        ),
        arabic=(
            "المـــادة ٧ — التـــزام الإتاحة وخصومـــات مستوى الخدمة:   يَضْمَنُ مُقَدِّمُ الخِدْمَةِ إتاحة "
            "تشغيلية شهرية بنسبة ٩٩٫٩٥٪ باستثناء نوافذ الصيانة المجدولة المُعلَن عنها قبل ٧٢ ساعة "
            "على الأقل.   وإذا انخفضت الإتاحة الشهرية بين ٩٩٫٥٠٪ و٩٩٫٩٤٪، يَسْتَحِقُّ العميـــل رصيد خصم "
            "بنسبة ١٠٪ من الرسوم الشهرية؛ وإذا هبطت دون ٩٩٫٥٠٪ يَسْتَحِقُّ خصماً بنسبة ٢٥٪، كما يُخوِّل "
            "الإخلال لثلاثة أشهر متتالية العميـــل إنهاء العقد دون أي غرامة."
        ),
    ),
    PairedDocument(
        doc_id="con_03",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Mutual Non-Disclosure Agreement (NDA) — Confidentiality Term",
        title_ar="اتفاقية عدم الإفصاح المتبادلة — التزامات السرية ومدتها",
        region="MENA Cross-Border",
        english=(
            "Article 3 — Confidentiality Obligations: Each Receiving Party shall protect the "
            "Disclosing Party's trade secrets, pricing matrices, source code, and customer lists "
            "with at least the same degree of care used for its own proprietary assets, and never "
            "less than reasonable care. Confidentiality duties survive termination for five (5) "
            "years, and indefinitely with respect to legally protected trade secrets."
        ),
        arabic=(
            "المـــادة ٣ — التـــزامات الســـرية:   يَلْتَزِمُ كل طـــرفٍ مُسْتَلِمٍ بحماية الأسرار التجارية "
            "ومصفوفات التسعير والشفرة المصدرية وقوائم العملاء الخاصة بالطـــرف المُفْصِحِ بدرجة عناية "
            "لا تقل عن العناية التي يبذلها لحماية أصوله الخاصة، وبما لا يقل بأي حال عن العناية "
            "المعقولة.   وتستمر التزامات السرية ساريةً لمدة خمس (٥) سنوات بعد إنهاء الاتفاقية، وبصفة "
            "دائمة فيما يتعلق بالأسرار التجارية المحمية قانوناً."
        ),
    ),
    PairedDocument(
        doc_id="con_04",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Procurement Supply Contract — Liquidated Damages for Late Delivery",
        title_ar="عقد التوريد والمشتريات — غرامات التأخير التعويضية",
        region="Saudi Arabia / Egypt",
        english=(
            "Article 11 — Delivery Delay Penalties: Time is of the essence for all purchase order "
            "deliveries to Buyer's central warehouse. For every full week of unexcused delay "
            "beyond the confirmed delivery date, Supplier shall pay liquidated damages equal to "
            "1.5% of the delayed shipment value, capped at 10% of the total Purchase Order value, "
            "deductible directly from any pending or subsequent invoice."
        ),
        arabic=(
            "المـــادة ١١ — غرامـــات التأخيـــر في التوريـــد:   يُعْتَبَرُ الوقت عنصراً جوهرياً في جميع "
            "عمليات التوريد إلى المستودع المركزي للمشتـــري.   وعن كل أسبوع كامل من التأخير غير المبرر "
            "بعد تاريخ التسليم المؤكد، يَدْفَعُ المُوَرِّدُ تعويضاً اتفاقياً يعادل ١٫٥٪ من قيمة الشحنة "
            "المتأخرة، بحد أقصى ١٠٪ من إجمالي قيمة أمر الشراء، ويحق للمشتـــري خصمها مباشرة من أي "
            "فاتورة قائمة أو لاحقة."
        ),
    ),
    PairedDocument(
        doc_id="con_05",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Intellectual Property Ownership & Source Code Escrow Clause",
        title_ar="بند ملكية الملكية الفكرية وإيداع الشفرة المصدرية",
        region="UAE (DIFC)",
        english=(
            "Article 9 — Intellectual Property Rights: Upon full settlement of applicable milestone "
            "invoices, all custom-developed software, workflows, and documentation created "
            "exclusively for Client shall vest solely in Client. Vendor retains ownership of "
            "pre-existing core libraries and grants Client a perpetual, royalty-free enterprise "
            "license, backed by quarterly source-code escrow deposits."
        ),
        arabic=(
            "المـــادة ٩ — حقـــوق الملكيـــة الفكريـــة:   بمجرد السداد الكامل لفواتير المراحل المستحقة، "
            "تؤول ملكية جميع البرمجيات المخصصة وسير العمل والوثائق المُطوَّرة حصرياً لصالح العميـــل "
            "إلى العميـــل وحده.   ويحتفظ المُوَرِّدُ بملكية المكتبات الأساسية السابقة للتعاقد، ويمنح العميـــل "
            "ترخيصاً مؤسسياً دائماً وخالياً من الرسوم، مدعوماً بإيداع ربع سنوي للشفرة المصدرية لدى "
            "أمين إيداع معتمد."
        ),
    ),
    PairedDocument(
        doc_id="con_06",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Limitation of Liability & Indemnification Carve-Outs",
        title_ar="تحديد المسؤولية التعاقدية والاستثناءات التعويضية",
        region="Saudi Arabia / GCC",
        english=(
            "Article 14 — Limitation of Liability: Except for gross negligence, willful misconduct, "
            "breach of confidentiality, data-protection statutory fines, or third-party IP "
            "infringement indemnification, each Party's aggregate cumulative liability under this "
            "Agreement shall not exceed 100% of total fees paid or payable during the twelve (12) "
            "months immediately preceding the event giving rise to the claim."
        ),
        arabic=(
            "المـــادة ١٤ — تحديـــد المسؤوليـــة:   باستثناء حالات الإهمال الجسيم، أو سوء السلوك المتعمد، "
            "أو الإخلال بالسرية، أو الغرامات النظامية لحماية البيانات، أو تعويض انتهاك حقوق الملكية "
            "الفكرية للغير، لا تتجاوز المسؤولية التراكمية الإجمالية لكل طـــرف بموجب هذه الاتفاقية "
            "نسبة ١٠٠٪ من إجمالي الأتعاب المدفوعة أو المستحقة خلال الاثني عشر (١٢) شهراً السابقة "
            "مباشرةً للواقعة المنشئة للمطالبة."
        ),
    ),
    PairedDocument(
        doc_id="con_07",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Force Majeure Notification & Suspension Mechanics",
        title_ar="بند القوة القاهرة وإجراءات الإخطار والتعليق",
        region="Egypt / GCC",
        english=(
            "Article 16 — Force Majeure: Neither Party shall be liable for delay or non-performance "
            "caused by events beyond reasonable control, including natural disasters, sovereign "
            "embargoes, or nationwide grid outages, provided the affected Party notifies the other "
            "in writing within five (5) business days and executes commercially reasonable "
            "mitigation. If disruption exceeds 60 days, either Party may terminate without liability."
        ),
        arabic=(
            "المـــادة ١٦ — القـــوة القاهـــرة:   لا يَسْأَلُ أيُّ طـــرف عن التأخير أو عدم التنفيذ الناشئ "
            "عن أحداث خارجة عن السيطرة المعقولة، بما في ذلك الكوارث الطبيعية أو الحظر السيادي أو "
            "انقطاع الشبكات الوطنية، شريطة إخطار الطـــرف المتأثر للطرف الآخر كتابياً خلال خمسة (٥) "
            "أيام عمل وبذل جهود تخفيف معقولة تجارياً.   وإذا استمر التعطل لأكثر من ٦٠ يوماً، جاز لأي "
            "طـــرف إنهاء العقد دون مسؤولية."
        ),
    ),
    PairedDocument(
        doc_id="con_08",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Dispute Resolution & SCCA Institutional Arbitration Clause",
        title_ar="بند تسوية المنازعات والتحكيم المؤسسي (المركز السعودي للتحكيم)",
        region="Saudi Arabia (SCCA)",
        english=(
            "Article 19 — Governing Law and Arbitration: This Agreement is governed by the laws "
            "of the Kingdom of Saudi Arabia. Any dispute unresolved through senior executive "
            "negotiation within 30 days shall be finally settled by arbitration administered by "
            "the Saudi Center for Commercial Arbitration (SCCA) in Riyadh before a panel of three "
            "arbitrators conducting proceedings in English and Arabic."
        ),
        arabic=(
            "المـــادة ١٩ — القانـــون الواجب التطبيـــق والتحكيـــم:   تَخْضَعُ هذه الاتفاقية وتُفَسَّرُ وفقاً "
            "لأنظمة المملكة العربية السعودية.   وأي نزاع يتعذر حله ودياً عبر مفاوضات الإدارة العليا "
            "خلال ٣٠ يوماً يُفصل فيه نهائياً عن طريق التحكيم الذي يديره المركز السعودي للتحكيم "
            "التجاري (\u200eSCCA\u200f) في مدينة الرياض أمام هيئة مكونة من ثلاثة محكمين باللغتين "
            "العربية والإنجليزية."
        ),
    ),
    PairedDocument(
        doc_id="con_09",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Invoicing, VAT Compliance & Net-45 Payment Terms",
        title_ar="شروط الفوترة والامتثال لضريبة القيمة المضافة والسداد خلال ٤٥ يوماً",
        region="Saudi Arabia (ZATCA)",
        english=(
            "Article 6 — Fees, VAT and Payment: All undisputed invoices compliant with ZATCA "
            "Phase-2 e-invoicing specifications (XML/QR cryptographic stamp) shall be settled "
            "via bank transfer within forty-five (45) calendar days of verified receipt. Quoted "
            "prices exclude applicable Value Added Tax (15% in KSA), which shall be itemized "
            "separately on each tax invoice."
        ),
        arabic=(
            "المـــادة ٦ — الأتعـــاب والضريبـــة والســـداد:   تُسَدَّدُ جميع الفواتير غير المتنازع عليها "
            "والمتوافقة مع متطلبات المرحلة الثانية للفوترة الإلكترونية لهيئة الزكاة والضريبة والجمارك "
            "(الختم التشفيري ورمز \u200eQR\u200f) عبر التحويل البنكي خلال خمسة وأربعين (٤٥) يوماً تقويمياً "
            "من تاريخ الاستلام المعتمد.   والأسعار المذكورة غير شاملة لضريبة القيمة المضافة (١٥٪) التي "
            "تُدرج كبند مستقل في كل فاتورة ضريبية."
        ),
    ),
    PairedDocument(
        doc_id="con_10",
        vertical="commercial_contracts",
        vertical_label_en=VERTICAL_METADATA["commercial_contracts"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["commercial_contracts"]["label_ar"],
        title_en="Termination for Cause & Mandatory Exit Transition Assistance",
        title_ar="الإنهاء لسبب جوهري والتزامات الدعم الانتقالي عند الخروج",
        region="Qatar / UAE",
        english=(
            "Article 18 — Termination and Transition Assistance: Either Party may terminate upon "
            "written notice if a material breach remains uncured for 30 days after formal notice. "
            "Upon expiration or termination for any reason, Provider shall deliver up to 90 days "
            "of orderly Transition Assistance, exporting all Client databases in open Parquet/JSON "
            "formats and certifying complete cryptographic erasure thereafter."
        ),
        arabic=(
            "المـــادة ١٨ — الإنهـــاء والدعم الانتقالـــي:   يَجُوزُ لأي طـــرف إنهاء العقد بموجب إخطار "
            "كتابي إذا استمر إخلال جوهري دون تصحيح لمدة ٣٠ يوماً من الإشعار الرسمي.   وعند انتهاء "
            "العقد أو إنهائه لأي سبب، يَلْتَزِمُ مُقَدِّمُ الخِدْمَةِ بتقديم دعم انتقالي منظم لمدة تصل إلى "
            "٩٠ يوماً، وتصدير جميع قواعد بيانات العميـــل بصيغ مفتوحة (\u200eParquet/JSON\u200f) ثم إصدار "
            "شهادة محو تشفيري كامل."
        ),
    ),
    # =========================================================================
    # 4. CUSTOMER SUPPORT WHATSAPP / CRM (10 paired docs: sup_01 .. sup_10)
    # =========================================================================
    PairedDocument(
        doc_id="sup_01",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Delayed Express E-Commerce Order — Riyadh WhatsApp Ticket",
        title_ar="تأخر شحنة تجارة إلكترونية سريعة — تذكرة واتساب الرياض",
        region="Saudi Arabia (Riyadh)",
        english=(
            "Hello support team, my express order #RYD-884921 paid via Mada (SAR 1,245) was "
            "scheduled for delivery yesterday between 4 PM and 8 PM in Al-Olaya, Riyadh, but the "
            "tracking status has been stuck at 'Out for Delivery' for 26 hours and the courier "
            "never called. Please confirm the exact delivery slot today or cancel and refund my "
            "card immediately."
        ),
        arabic=(
            "\u200eالسلام عليكم فريق الدعم، لو سمحتوااا طلبي السريع رقم \u200e#RYD-884921\u200f المدفوع "
            "عبر مدى (١٬٢٤٥ ريال) كان موعد توصيله أمس بين الساعة ٤ عصراً و٨ مساءً في حي العليا "
            "بالرياض، بس حالة التتبع معلّقة على «خرج للتوصيل» من ٢٦ ساعة والمندوب ما اتصل أبداً!! "
            "تأخـير غير مقبول الصراحة، فضلاً أكدوا لي موعد التوصيل الدقيق اليوم ضـروري أو ألغوا "
            "الطلب ورجّعوا المبلغ لبطاقتي فوراً؟؟"
        ),
    ),
    PairedDocument(
        doc_id="sup_02",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Enterprise Fiber Internet Outage — Cairo CRM Escalation",
        title_ar="انقطاع خط إنترنت فايبر للشركات — تصعيد دعم القاهرة",
        region="Egypt (Cairo)",
        english=(
            "Urgent ticket for business fiber circuit #CAI-FIB-4410 in New Cairo Fifth Settlement. "
            "Our dedicated 500 Mbps symmetrical link dropped completely at 09:15 AM with a solid "
            "red LOS indicator on the optical router, halting 45 call-center agents. We already "
            "rebooted the ONT twice. Please dispatch a field fiber splicing engineer under our "
            "4-hour gold SLA immediately."
        ),
        arabic=(
            "\u200fبلاغ عاجل جـداً بخصوص خط الفايبر التجاري رقم \u200e#CAI-FIB-4410\u200f في التجمع الخامس "
            "بالقاهرة الجديدة. الخط المخصص بسرعة ٥٠٠ ميجا وقع بالكامل الساعة ٩:١٥ صباحاً ولمبة "
            "\u200eLOS\u200f منوّرة أحمر ثابت على الراوتر الضوئي، وده وقّف شغل ٤٥ موظف في مركز الاتصال!! "
            "عملنا إعادة تشغيل لجهاز \u200eONT\u200f مرتين ومفيش نتيجة. لو سمحتوااا ابعتوا مهندس لحام "
            "فايبر ميداني فوراً وفق اتفاقية مستوى الخدمة الذهبية خلال ٤ ساعات."
        ),
    ),
    PairedDocument(
        doc_id="sup_03",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Corporate Debit Card Automated Fraud Freeze — Dubai Banking",
        title_ar="تجميد مؤقت لبطاقة الشركات المصرفية — دعم بنكي دبي",
        region="UAE (Dubai)",
        english=(
            "Good afternoon, my corporate Visa card ending in 7742 was automatically declined "
            "while paying an AED 18,400 AWS cloud invoice in Dubai Internet City, and I received "
            "an SMS stating 'Temporary Security Hold'. I confirm this transaction is authorized "
            "by our finance team. Please lift the block and whitelist Amazon Web Services so our "
            "production billing retry succeeds."
        ),
        arabic=(
            "\u200fمساء الخير، بطاقة فيزا الشركات المنتهية بالرقم ٧٧٤٢ انرفضت تلقائياً أثناء سداد "
            "فاتورة سحابة \u200eAWS\u200f بقيمة ١٨٬٤٠٠ درهم إماراتي في مدينة دبي للإنترنت، ووصلتني "
            "رسالة نصية تفيد بـ«إيقاف أمني مؤقت». أؤكد لكم إن العملية مصـرّح بها من الإدارة المالية "
            "عندنا. أرجو فك الحظر ضـروري وإضافة \u200eAmazon Web Services\u200f للقائمة الآمنة عشان "
            "محاولة إعادة الخصم تنجح بدون توقف السيرفرات."
        ),
    ),
    PairedDocument(
        doc_id="sup_04",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Delayed Business-Class Baggage Claim — Doha Airline Support",
        title_ar="بلاغ تأخر أمتعة درجة الأعمال — خدمة عملاء الطيران الدوحة",
        region="Qatar (Doha)",
        english=(
            "Hi team, I arrived in Doha (DOH) on flight QR-402 from Jeddah with PIR baggage "
            "reference DOHQR99182, and my checked suitcase containing conference presentation "
            "equipment did not arrive on the carousel. I am staying at West Bay Hotel room 1408. "
            "Please advise which inbound flight carries my bag and approve the QAR 900 essential "
            "purchase reimbursement."
        ),
        arabic=(
            "\u200fمرحباً فريق الخدمة، وصلت مطار الدوحة (\u200eDOH\u200f) على الرحلة \u200eQR-402\u200f القادمة من جدة "
            "ورقم بلاغ الأمتعة المفقودة هو \u200eDOHQR99182\u200f، وحقيبتي المشحونة اللي فيها معدات عرض "
            "المؤتمر ما وصلت على السير!! أنا مقيم حالياً في فندق الخليج الغربي غرفة ١٤٠٨. "
            "أرجو إفادتي بأي رحلة قادمة راح توصل الحقيبة والموافقة على تعويض المشتريات الضرورية "
            "بقيمة ٩٠٠ ريال قطري."
        ),
    ),
    PairedDocument(
        doc_id="sup_05",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Enterprise SaaS SSO / SAML Certificate Expiry Incident",
        title_ar="توقف تسجيل الدخول الموحد SSO بسبب انتهاء شهادة SAML",
        region="Saudi Arabia (Jeddah)",
        english=(
            "Priority 1 escalation from Jeddah Regional Logistics (Tenant ID: JRL-204). Since "
            "08:00 AM AST, all 320 warehouse and finance users receive 'SAML Assertion Invalid — "
            "IdP Certificate Mismatch' when signing into the ERP portal via Microsoft Entra ID. "
            "We uploaded the renewed X.509 certificate in the admin console; please flush your "
            "SSO metadata cache immediately."
        ),
        arabic=(
            "\u200fتصعيد أولوية أولى من شركة جدة للخدمات اللوجستية الإقليمية (معرّف المستأجر: "
            "\u200eJRL-204\u200f). من الساعة ٨:٠٠ صباحاً بتوقيت السعودية وجميع المستخدمين البالغ عددهم "
            "٣٢٠ موظفاً في المستودعات والمالية تظهر لهم رسالة «\u200eSAML Assertion Invalid\u200f» عند "
            "الدخول لبوابة \u200eERP\u200f عبر \u200eMicrosoft Entra ID\u200f. رفعنا شهادة \u200eX.509\u200f "
            "المُجدّدة في لوحة التحكم؛ نرجو تحديث ذاكرة التخزين المؤقت لـ\u200eSSO\u200f فوراً ضـروري."
        ),
    ),
    PairedDocument(
        doc_id="sup_06",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Home Appliance Warranty Compressor Repair — Alexandria Support",
        title_ar="بلاغ صيانة ضاغط تكييف داخل الضمان — خدمة عملاء الإسكندرية",
        region="Egypt (Alexandria)",
        english=(
            "Hello, I purchased a 2.25 HP inverter split air conditioner (Serial: INV-2025-90831) "
            "eight months ago under the 5-year official warranty. Since yesterday evening the "
            "outdoor unit trips the circuit breaker and displays error code E4. I live in Smouha, "
            "Alexandria. Please book a certified technician visit for tomorrow morning and confirm "
            "replacement parts are covered free under warranty."
        ),
        arabic=(
            "\u200fأهلاً بحضرتك، اشتريت تكييف سبليت إنفرتر ٢٫٢٥ حصان (رقم السيريال: \u200eINV-2025-90831\u200f) "
            "من ٨ شهور ومعاه ضمان رسمي ٥ سنين. من إمبارح بالليل الوحدة الخارجية بتفصل القاطع "
            "الكهربائي وبيظهر على الشاشة كود عطل \u200eE4\u200f. أنا ساكن في سموحة بالإسكندرية. لو سمحت "
            "احجز لي زيارة فني معتمد بكرة الصبح وأكّد لي إن قطع الغيار مغطاة مجاناً داخل الضمان؟؟"
        ),
    ),
    PairedDocument(
        doc_id="sup_07",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="B2B Wholesale Invoice Discrepancy & Credit Note Request",
        title_ar="فارق في فاتورة جملة للشركات وطلب إشعار دائن",
        region="Saudi Arabia (Dammam)",
        english=(
            "Dear Accounts Receivable team, invoice #INV-2026-55319 billed us SAR 48,900 for "
            "600 cartons of industrial lubricant, whereas our signed delivery note #DN-7721 shows "
            "only 540 cartons received due to 60 damaged units returned on the truck. Please "
            "issue a ZATCA-compliant Credit Note for SAR 4,890 plus 15% VAT so we can release "
            "the remaining payment this week."
        ),
        arabic=(
            "\u200fالسادة فريق حسابات العملاء، الفاتورة رقم \u200e#INV-2026-55319\u200f صدرت بمبلغ ٤٨٬٩٠٠ "
            "ريال سعودي مقابل ٦٠٠ كرتون زيت صناعي، بينما إذن الاستلام الموقّع رقم \u200e#DN-7721\u200f "
            "يثبت استلام ٥٤٠ كرتون فقط بسبب إرجاع ٦٠ وحدة تالفة على نفس الشاحنة. نرجو إصدار إشعار "
            "دائن متوافق مع هيئة الزكاة والضريبة بمبلغ ٤٬٨٩٠ ريال مضافاً إليه ١٥٪ ضريبة قيمة مضافة "
            "حتى نتمكن من صرف باقي المستحق هذا الأسبوع."
        ),
    ),
    PairedDocument(
        doc_id="sup_08",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Medical Insurance Reimbursement Status Inquiry — Abu Dhabi",
        title_ar="استفسار عن حالة استرداد مطالبة تأمين طبي — أبوظبي",
        region="UAE (Abu Dhabi)",
        english=(
            "Hello, I submitted an out-of-network physiotherapy reimbursement claim (#CLM-AD-30291) "
            "worth AED 2,450 via your mobile app 14 working days ago along with the specialist "
            "referral letter, stamped receipts, and IBAN proof. The portal still shows 'Under "
            "Medical Review'. Could you share the expected settlement date or let me know if any "
            "supporting document is missing?"
        ),
        arabic=(
            "\u200fالسلام عليكم، رفعت مطالبة استرداد علاج طبيعي خارج الشبكة برقم \u200e#CLM-AD-30291\u200f "
            "بقيمة ٢٬٤٥٠ درهم إماراتي عبر تطبيق الجوال من ١٤ يوم عمل مرفقاً معها تحويل الاستشاري "
            "والفواتير المختومة وإثبات الآيبان. البوابة لا زالت تعرض الحالة «قيد المراجعة الطبية». "
            "ممكن تفيدوني بتاريخ الصرف المتوقع أو إذا فيه أي مستند إضافي ناقص لو سمحتوا؟؟"
        ),
    ),
    PairedDocument(
        doc_id="sup_09",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Commercial Smart-Meter Electricity Bill Spike Dispute",
        title_ar="اعتراض على ارتفاع مفاجئ في فاتورة عداد الكهرباء الذكي التجاري",
        region="Kuwait / GCC",
        english=(
            "Hi customer care, our bakery branch commercial meter (#MTR-882014) jumped from a "
            "normal monthly usage of 6,200 kWh to 19,850 kWh on the August invoice without any "
            "new ovens or change in operating hours. We suspect a CT ratio configuration glitch "
            "after your technician replaced the smart meter on 2 August. Please open a meter "
            "calibration inspection and pause auto-disconnection."
        ),
        arabic=(
            "\u200fمرحباً خدمة المشتركين، العداد التجاري لفرع المخبز رقم \u200e#MTR-882014\u200f قفز استهلاكه "
            "من المعدل الشهري الطبيعي ٦٬٢٠٠ كيلوواط/ساعة إلى ١٩٬٨٥٠ كيلوواط/ساعة في فاتورة أغسطس "
            "بدون إضافة أي أفران جديدة أو تغيير ساعات العمل!! نشتبه في خطأ برمجة معامل التحويل "
            "بعد ما استبدل الفني العداد الذكي بتاريخ ٢ أغسطس. نرجو فتح طلب فحص ومعايرة العداد "
            "وإيقاف الفصل الآلي مؤقتاً."
        ),
    ),
    PairedDocument(
        doc_id="sup_10",
        vertical="customer_support_whatsapp",
        vertical_label_en=VERTICAL_METADATA["customer_support_whatsapp"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["customer_support_whatsapp"]["label_ar"],
        title_en="Cross-Border Freight Customs Hold — Jeddah Islamic Port",
        title_ar="توقف شحنة تجارية في التخليص الجمركي — ميناء جدة الإسلامي",
        region="Saudi Arabia (Jeddah)",
        english=(
            "Urgent follow-up on air-sea freight waybill #AWB-612-7780441 containing 18 pallets "
            "of industrial PLC sensors destined for our Rabigh plant. Your portal says 'Awaiting "
            "SABER Shipment Certificate (SCoC)', however our customs broker uploaded Certificate "
            "#SBR-2026-44109 yesterday at 11:30 AM. Please verify Fasah submission right away to "
            "avoid port demurrage charges."
        ),
        arabic=(
            "\u200fمتابعة عاجلة جداً لبوليصة الشحن رقم \u200e#AWB-612-7780441\u200f التي تضم ١٨ طبلية "
            "مستشعرات تحكم صناعية متجهة لمصنعنا في رابغ. بوابة التتبع تعرض «بانتظار شهادة إرسالية "
            "سابر»، رغم أن المخلّص الجمركي رفع الشهادة رقم \u200e#SBR-2026-44109\u200f أمس الساعة "
            "١١:٣٠ صباحاً. يرجى التحقق من الربط مع منصة فُسَح فوراً لتفادي غرامات الأرضيات بالميناء."
        ),
    ),
    # =========================================================================
    # 5. HEALTHCARE CLAIMS (10 paired docs: hlt_01 .. hlt_10)
    # =========================================================================
    PairedDocument(
        doc_id="hlt_01",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="NPHIES Lumbar Spine MRI Pre-Authorization Request",
        title_ar="طلب موافقة مسبقة لأشعة الرنين المغناطيسي للفقرات القطنية (نفيس)",
        region="Saudi Arabia (NPHIES)",
        english=(
            "NPHIES Pre-Authorization #PA-2026-88412: 47-year-old male presenting with 8 weeks of "
            "progressive lumbar radiculopathy (ICD-10: M51.16) radiating to the left calf, positive "
            "straight-leg raise at 35 degrees, and failed 6-week conservative NSAID and physical "
            "therapy regimen. Requesting non-contrast Lumbar Spine MRI (CPT: 72148) to evaluate "
            "L4-L5 disc herniation and nerve-root compression."
        ),
        arabic=(
            "\u200fطلب موافقة مسبقة عبر منصة نفيس رقم \u200e#PA-2026-88412\u200f: مريض ذكر يبلغ من العمر ٤٧ "
            "عاماً يشكو منذ ٨ أسابيع من اعتلال جذور الأعصاب القطنية (\u200eICD-10: M51.16\u200f) ممتد إلى "
            "الساق اليسرى، مع إيجابية اختبار رفع الساق المستقيمة عند ٣٥ درجة، وعدم الاستجابة للعلاج "
            "التحفظي بمضادات الالتهاب والعلاج الطبيعي لمدة ٦ أسابيع. نطلب الموافقة على تصوير بالرنين "
            "المغناطيسي للعمود الفقري القطني بدون صبغة (\u200eCPT: 72148\u200f) لتقييم انزلاق القرص "
            "\u200eL4-L5\u200f وضغط الجذر العصبي."
        ),
    ),
    PairedDocument(
        doc_id="hlt_02",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Inpatient Cardiology NSTEMI Discharge Summary (DHA eClaimLink)",
        title_ar="ملخص خروج مريض قلبية بعد قسطرة شريانية (هيئة صحة دبي)",
        region="UAE (DHA)",
        english=(
            "Discharge Summary (DHA Encounter #ENC-44901): 61-year-old female admitted for "
            "Non-ST-Elevation Myocardial Infarction (ICD-10: I21.4) with peak high-sensitivity "
            "Troponin-I of 1,420 ng/L. Underwent successful percutaneous coronary intervention "
            "(CPT: 92928) with one drug-eluting stent placed in the proximal LAD artery. Discharged "
            "stable after 3 inpatient days on dual antiplatelet therapy, high-intensity statin, "
            "and cardiology clinic follow-up in 14 days."
        ),
        arabic=(
            "\u200fملخص الخروج السريري (رقم الزيارة \u200e#ENC-44901\u200f): مريضة أنثى عمرها ٦١ عاماً أُدْخِلَت "
            "بسبب احتشاء عضلة القلب غير المصحوب بارتفاع قطعة \u200eST\u200f (\u200eICD-10: I21.4\u200f) مع وصول "
            "تروبونين القلب عالي الحساسية إلى ١٬٤٢٠ نانوغرام/لتر. خضعت لتدخل تاجي عن طريق الجلد "
            "بنجاح (\u200eCPT: 92928\u200f) مع تركيب دعامة دوائية في الشريان الأمامي النازل القريب. خرجت "
            "بحالة مستقرة بعد ٣ أيام تنويم على علاج مزدوج مضاد للصفائح وستاتين عالي الكثافة وموعد "
            "متابعة في عيادة القلب بعد ١٤ يوماً."
        ),
    ),
    PairedDocument(
        doc_id="hlt_03",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Biologic Specialty Pharmacy Prior Authorization — Rheumatoid Arthritis",
        title_ar="موافقة مسبقة لعلاج بيولوجي متخصص — التهاب المفاصل الروماتويدي",
        region="Saudi Arabia (NPHIES)",
        english=(
            "Specialty Pharmacy Prior-Auth: 39-year-old female with seropositive Rheumatoid "
            "Arthritis (ICD-10: M05.79), DAS28 score 5.6, Anti-CCP 240 U/mL, and documented "
            "inadequate response after 4 months of Methotrexate 20 mg weekly plus Sulfasalazine. "
            "QuantiFERON-TB Gold and Hepatitis B/C screening panels are negative. Requesting "
            "6-month approval for Adalimumab 40 mg subcutaneous pen every 14 days."
        ),
        arabic=(
            "\u200fطلب موافقة مسبقة لصرف دواء بيولوجي متخصص: مريضة تبلغ ٣٩ عاماً مصابة بالتهاب "
            "المفاصل الروماتويدي إيجابي المصل (\u200eICD-10: M05.79\u200f)، بدرجة نشاط \u200eDAS28\u200f تبلغ "
            "٥٫٦ ونتيجة \u200eAnti-CCP\u200f قدرها ٢٤٠ وحدة/مل، مع عدم استجابة كافية موثّقة بعد ٤ أشهر "
            "من الميثوتريكسات ٢٠ ملغ أسبوعياً مع السلفاسالازين. فحوصات الدرن والتهاب الكبد الوبائي "
            "\u200eB/C\u200f سلبية. نطلب اعتماد أداليموماب ٤٠ ملغ حقن تحت الجلد كل ١٤ يوماً لمدة ٦ أشهر."
        ),
    ),
    PairedDocument(
        doc_id="hlt_04",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Chronic Type-2 Diabetes & Hypertension 90-Day Pharmacy Refill",
        title_ar="تجديد صرف أدوية السكري من النوع الثاني والضغط لمدة ٩٠ يوماً",
        region="UAE (Shafafiya)",
        english=(
            "Chronic Disease Refill Claim: 54-year-old male diagnosed with Type 2 Diabetes "
            "Mellitus with diabetic nephropathy (ICD-10: E11.21) and essential hypertension "
            "(I10). Latest HbA1c improved from 8.4% to 7.1%, eGFR 68 mL/min, urine ACR 82 mg/g, "
            "BP 128/78 mmHg. Requesting 90-day supply of Empagliflozin 10 mg daily, Metformin XR "
            "1,000 mg twice daily, and Perindopril 5 mg daily."
        ),
        arabic=(
            "\u200fمطالبة صرف أدوية الأمراض المزمنة: مريض ذكر عمره ٥٤ عاماً مُشخّص بداء السكري من "
            "النوع الثاني مع اعتلال الكلى السكري (\u200eICD-10: E11.21\u200f) وارتفاع ضغط الدم الأساسي "
            "(\u200eI10\u200f). تحسّن السكر التراكمي \u200eHbA1c\u200f من ٨٫٤٪ إلى ٧٫١٪، ومعدل الترشيح الكلوي "
            "٦٨ مل/دقيقة، والضغط ١٢٨/٧٨ ملم زئبق. نطلب صرف كمية ٩٠ يوماً من إمباغليفلوزين ١٠ ملغ "
            "يومياً، وميتفورمين ممتد المفعول ١٬٠٠٠ ملغ مرتين يومياً، وبيريندوبريل ٥ ملغ يومياً."
        ),
    ),
    PairedDocument(
        doc_id="hlt_05",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Emergency Department Acute Appendicitis Triage & Surgical Claim",
        title_ar="تقييم طوارئ التهاب الزائدة الدودية الحاد ومطالبة الجراحة",
        region="Egypt (UHIS)",
        english=(
            "Emergency Surgical Claim: 29-year-old male triaged at ER with 18-hour right lower "
            "quadrant abdominal pain, fever 38.6 C, WBC 15,800/uL, and CT abdomen confirming acute "
            "unperforated appendicitis (ICD-10: K35.80) with 11 mm wall thickening. Performed "
            "emergent laparoscopic appendectomy (CPT: 44970) with 24-hour postoperative recovery "
            "and uncomplicated discharge."
        ),
        arabic=(
            "\u200fمطالبة جراحة طارئة: مريض ذكر عمره ٢٩ عاماً حضر للطوارئ بألم حاد في الربع السفلي "
            "الأيمن من البطن منذ ١٨ ساعة، مع حرارة ٣٨٫٦ درجة مئوية وارتفاع كريات الدم البيضاء إلى "
            "١٥٬٨٠٠ خلية/ميكرولتر، وأكّدت الأشعة المقطعية التهاب الزائدة الدودية الحاد غير المنثقب "
            "(\u200eICD-10: K35.80\u200f) بسماكة جدار ١١ ملم. أُجْرِيَت عملية استئصال الزائدة بالمنظار "
            "(\u200eCPT: 44970\u200f) بنجاح مع متابعة ٢٤ ساعة وخروج دون مضاعفات."
        ),
    ),
    PairedDocument(
        doc_id="hlt_06",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Orthopedic Knee Arthroscopy DRG Coding & Utilization Review",
        title_ar="مراجعة الترميز الطبي لمنظار مفصل الركبة (DRG)",
        region="Saudi Arabia (NPHIES)",
        english=(
            "DRG Utilization Review: 34-year-old male athlete with MRI-confirmed medial meniscus "
            "bucket-handle tear (ICD-10: S83.211A) causing mechanical knee locking and joint "
            "effusion. Approved for day-surgery arthroscopic partial meniscectomy (CPT: 29881) "
            "under spinal anesthesia. Estimated bundled DRG tariff is SAR 14,850 including "
            "operating room, implants check, and initial crutch mobilization."
        ),
        arabic=(
            "\u200fمراجعة الاستحقاق والترميز (\u200eDRG\u200f): مريض رياضي عمره ٣٤ عاماً يعاني من تمزق مقبض "
            "الدلو في الغضروف الهلالي الإنسي المؤكّد بالرنين المغناطيسي (\u200eICD-10: S83.211A\u200f) مع "
            "انغلاق ميكانيكي للركبة وارتشاح مفصلي. تمت الموافقة على إجراء جراحة اليوم الواحد لمنظار "
            "الركبة وتهذيب الغضروف (\u200eCPT: 29881\u200f) تحت التخدير النصفي بتعرفة حزمة تقديرية "
            "١٤٬٨٥٠ ريال سعودي شاملة غرفة العمليات والتأهيل الأولي."
        ),
    ),
    PairedDocument(
        doc_id="hlt_07",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Comprehensive Diagnostic Laboratory & Thyroid Panel Authorization",
        title_ar="طلب اعتماد تحاليل مخبرية شاملة وفحوصات الغدة الدرقية",
        region="Qatar / GCC",
        english=(
            "Outpatient Lab Authorization: 42-year-old female presenting with persistent fatigue, "
            "cold intolerance, and 5 kg unexplained weight gain over 4 months (ICD-10: E03.9, "
            "R53.83). Ordering TSH (CPT: 84443), Free T4 (84439), CBC with differential (85025), "
            "Serum Ferritin (82728), and 25-OH Vitamin D (82306) to confirm primary hypothyroidism "
            "and exclude iron-deficiency anemia."
        ),
        arabic=(
            "\u200fطلب اعتماد تحاليل العيادات الخارجية: مريضة عمرها ٤٢ عاماً تراجع بسبب إعياء مستمر "
            "وعدم تحمل البرد وزيادة غير مبررة في الوزن بمقدار ٥ كجم خلال ٤ أشهر (\u200eICD-10: E03.9, "
            "R53.83\u200f). نطلب فحوصات \u200eTSH\u200f (\u200eCPT: 84443\u200f)، و\u200eFree T4\u200f (٨٤٤٣٩)، "
            "وصورة الدم الكاملة (٨٥٠٢٥)، ومخزون الحديد الفيريتين (٨٢٧٢٨)، وفيتامين د (٨٢٣٠٦) لتأكيد "
            "قصور الغدة الدرقية الأولي واستبعاد فقر الدم."
        ),
    ),
    PairedDocument(
        doc_id="hlt_08",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Post-Operative ACL Reconstruction Physiotherapy Extension",
        title_ar="تمديد جلسات العلاج الطبيعي بعد ترميم الرباط الصليبي الأمامي",
        region="UAE (DHA)",
        english=(
            "Rehabilitation Extension Request: 28-year-old male 6 weeks post right anterior "
            "cruciate ligament (ACL) reconstruction (ICD-10: Z96.651). Active knee flexion "
            "progressed from 75 to 115 degrees; quadriceps girth deficit remains 2.0 cm compared "
            "to contralateral limb. Requesting 12 additional supervised physiotherapy sessions "
            "(CPT: 97110, 97140) over 4 weeks to achieve full range of motion and gait symmetry."
        ),
        arabic=(
            "\u200fطلب تمديد جلسات التأهيل: مريض ذكر عمره ٢٨ عاماً بعد ٦ أسابيع من عملية ترميم الرباط "
            "الصليبي الأمامي للركبة اليمنى (\u200eICD-10: Z96.651\u200f). تحسّن ثني الركبة الفعّال من ٧٥ إلى "
            "١١٥ درجة، ولا يزال هناك فارق ٢٫٠ سم في محيط العضلة الرباعية مقارنة بالطرف السليم. نطلب "
            "الموافقة على ١٢ جلسة علاج طبيعي إضافية بإشراف أخصائي (\u200eCPT: 97110, 97140\u200f) خلال "
            "٤ أسابيع لاستعادة المدى الحركي الكامل وتوازن المشي."
        ),
    ),
    PairedDocument(
        doc_id="hlt_09",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="High-Risk Obstetric Delivery & Maternal Stabilization Claim",
        title_ar="مطالبة ولادة قيصرية عالية الخطورة واستقرار الحالة الأمومية",
        region="Saudi Arabia (NPHIES)",
        english=(
            "Maternity Inpatient Claim: 33-year-old gravida 2 para 1 at 38 weeks gestation "
            "admitted with preeclampsia without severe features (ICD-10: O14.03) and prior "
            "low-transverse uterine scar. Performed elective repeat Cesarean delivery (CPT: 59514) "
            "with healthy singleton delivery (Apgar 9/10). Mother monitored for 48 hours on "
            "labetalol with normalized blood pressure 122/76 mmHg at discharge."
        ),
        arabic=(
            "\u200fمطالبة تنويم ولادة: مريضة عمرها ٣٣ عاماً في الأسبوع ٣٨ من الحمل أُدْخِلَت بسبب مقدمات "
            "تسمم الحمل دون علامات شديدة (\u200eICD-10: O14.03\u200f) مع وجود ندبة قيصرية سابقة. أُجْرِيَت "
            "ولادة قيصرية متكررة مخططة (\u200eCPT: 59514\u200f) بنجاح بحالة ممتازة للمولود (مقياس أبغار "
            "٩/١٠). تمت متابعة الأم لمدة ٤٨ ساعة على عقار لابيتالول مع انتظام ضغط الدم عند ١٢٢/٧٦ "
            "ملم زئبق عند الخروج."
        ),
    ),
    PairedDocument(
        doc_id="hlt_10",
        vertical="healthcare_claims",
        vertical_label_en=VERTICAL_METADATA["healthcare_claims"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["healthcare_claims"]["label_ar"],
        title_en="Medical Necessity Claim Denial Appeal — CT Coronary Angiography",
        title_ar="تظلّم طعن في رفض مطالبة طبية — أشعة مقطعية للشرايين التاجية",
        region="UAE / Saudi Arabia",
        english=(
            "Appeal for Denied Claim #CLM-99402 (Denial Code: MN-04 Medical Necessity): Payor "
            "rejected CT Coronary Angiography (CPT: 75574) citing missing stress ECG. However, "
            "patient has baseline Left Bundle Branch Block (ICD-10: I44.7) which renders exercise "
            "ECG non-diagnostic per ESC/ACC guidelines, plus intermediate chest-pain pretest "
            "probability (42%). Please overturn denial and approve SAR 3,150 reimbursement."
        ),
        arabic=(
            "\u200fاعتراض طبي على رفض المطالبة رقم \u200e#CLM-99402\u200f (رمز الرفض: \u200eMN-04\u200f الضرورة "
            "الطبية): رفضت شركة التأمين الأشعة المقطعية للشرايين التاجية (\u200eCPT: 75574\u200f) بحجة "
            "عدم إجراء تخطيط قلب بالمجهود. إلا أن المريض لديه إحصار الحزمة اليسرى الأساسي "
            "(\u200eICD-10: I44.7\u200f) مما يجعل اختبار المجهود غير تشخيصي وفق إرشادات \u200eESC/ACC\u200f، "
            "مع احتمالية متوسطة لألم الصدر (٤٢٪). نرجو إعادة النظر واعتماد سداد مبلغ ٣٬١٥٠ ريال."
        ),
    ),
    # =========================================================================
    # 6. ERP RAG CHUNKS & REACT JSON PAYLOADS (10 paired docs: erp_01 .. erp_10)
    # =========================================================================
    PairedDocument(
        doc_id="erp_01",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="SAP S/4HANA Three-Way Invoice Matching & ZATCA VAT Chunk",
        title_ar="مطابقة فواتير SAP الثلاثية وضريبة القيمة المضافة (زاتكا)",
        region="Saudi Arabia (SAP/ZATCA)",
        english=(
            "ERP Policy Chunk — Three-Way Invoice Matching (SAP MM): Every supplier invoice "
            "exceeding SAR 25,000 must pass automated 3-way validation matching Purchase Order "
            "price, Warehouse Goods Receipt quantity, and ZATCA Phase-2 tax invoice XML hash. "
            "Price variances above 2.0% or quantity shortages trigger an automatic payment block "
            "(Code R) routed to Procurement Finance for exception sign-off."
        ),
        arabic=(
            "\u200fمقطع سياسة \u200eERP\u200f — المطابقة الثلاثية للفواتير (\u200eSAP MM\u200f):   يجب أن تجتاز كل "
            "فاتورة مورد تتجاوز قيمتها ٢٥٬٠٠٠ ريال سعودي التحقق الثلاثي الآلي بمطابقة سعر أمر "
            "الشراء، وكمية سند استلام المستودع، وبصمة ملف \u200eXML\u200f لفاتورة المرحلة الثانية من "
            "هيئة الزكاة والضريبة. وأي فروقات سعرية تتجاوز ٢٫٠٪ أو نقص في الكمية تُفعّل حظر سداد "
            "تلقائي (الرمز \u200eR\u200f) يُحال لمالية المشتريات للاعتماد الاستثنائي."
        ),
        json_payload_en={
            "invoice_id": "ZAT-2026-88410",
            "issue_date": "2026-11-12",
            "due_date": "2026-12-27",
            "vendor_name": "Al-Riyadh Industrial Automation Co.",
            "vat_number": "310482910400003",
            "po_number": "PO-450091822",
            "cost_center": "CC-MFG-04",
            "currency": "SAR",
            "subtotal": 120000.00,
            "vat_rate": "15%",
            "vat_amount": 18000.00,
            "total_amount": 138000.00,
            "approval_status": "PENDING_3WAY_MATCH",
            "line_items": [
                {"sku": "PLC-S7-1500", "qty": 12, "unit_price": 7500.0, "line_total": 90000.0},
                {"sku": "HMI-TP1200", "qty": 10, "unit_price": 3000.0, "line_total": 30000.0},
            ],
        },
        json_payload_ar={
            "رقم_الفاتورة": "ZAT-٢٠٢٦-٨٨٤١٠",
            "تاريخ_الإصدار": "٢٠٢٦-١١-١٢",
            "تاريخ_الاستحقاق": "٢٠٢٦-١٢-٢٧",
            "اسم_المورد": "شركة الريـــاض للأتمتة الصناعية",
            "الرقم_الضريبي": "٣١٠٤٨٢٩١٠٤٠٠٠٠٣",
            "رقم_أمر_الشراء": "PO-٤٥٠٠٩١٨٢٢",
            "مركز_التكلفة": "CC-MFG-04",
            "العملة": "ريال سعودي",
            "المبلغ_قبل_الضريبة": "١٢٠٬٠٠٠٫٠٠",
            "نسبة_الضريبة": "١٥٪",
            "ضريبة_القيمة_المضافة": "١٨٬٠٠٠٫٠٠",
            "المبلغ_الإجمالي": "١٣٨٬٠٠٠٫٠٠",
            "حالة_الاعتماد": "بانتظار_المطابقة_الثلاثية",
            "بنود_الفاتورة": [
                {"رمز_الصنف": "PLC-S7-1500", "الكمية": "١٢", "سعر_الوحدة": "٧٬٥٠٠٫٠", "الإجمالي_الفرعي": "٩٠٬٠٠٠٫٠"},
                {"رمز_الصنف": "HMI-TP1200", "الكمية": "١٠", "سعر_الوحدة": "٣٬٠٠٠٫٠", "الإجمالي_الفرعي": "٣٠٬٠٠٠٫٠"},
            ],
        },
    ),
    PairedDocument(
        doc_id="erp_02",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="HR Annual Leave & Saudi End-of-Service Indemnity Policy Chunk",
        title_ar="سياسة الإجازة السنوية ومكافأة نهاية الخدمة (نظام العمل السعودي)",
        region="Saudi Arabia (HR Policy)",
        english=(
            "HR Knowledge Base — Annual Leave and End-of-Service Gratuity: Full-time employees "
            "accrue 21 paid calendar days of annual leave per year, increasing to 30 calendar days "
            "after five consecutive years of service under Article 109 of Saudi Labor Law. End-of-"
            "service award accrues at half a month's wage per year for the first 5 years and a "
            "full month's wage for each subsequent year."
        ),
        arabic=(
            "\u200fقاعدة معرفة الموارد البشرية — الإجازة السنوية ومكافأة نهاية الخدمة:   يَسْتَحِقُّ الموظف "
            "بدوام كامل إجازة سنوية مدفوعة الأجر مدتها ٢١ يوماً تقويمياً عن كل سنة، وتُزاد إلى ٣٠ "
            "يوماً بعد إتمام خمس سنوات خدمة متصلة وفق المادة ١٠٩ من نظام العمل السعودي. وتُحتسب "
            "مكافأة نهاية الخدمة بأجر نصف شهر عن كل سنة من السنوات الخمس الأولى، وأجر شهر كامل عن "
            "كل سنة تالية."
        ),
        json_payload_en={
            "employee_id": "EMP-10482",
            "employee_name": "Tariq Al-Qahtani",
            "department": "Supply Chain Analytics",
            "job_title": "Senior Demand Planner",
            "hire_date": "2020-03-01",
            "leave_type": "Annual Leave",
            "start_date": "2026-12-20",
            "end_date": "2027-01-03",
            "days": 15,
            "leave_balance": 28,
            "eos_gratuity": 92500.0,
            "approval_status": "APPROVED",
        },
        json_payload_ar={
            "رقم_الموظف": "EMP-١٠٤٨٢",
            "اسم_الموظف": "طارق القحطاني",
            "الإدارة": "تحليلات سلسلة الإمداد",
            "المسمى_الوظيفي": "أخصائي أول تخطيط الطلب",
            "تاريخ_التعيين": "٢٠٢٠-٠٣-٠١",
            "نوع_الإجازة": "إجازة سنوية",
            "تاريخ_البداية": "٢٠٢٦-١٢-٢٠",
            "تاريخ_النهاية": "٢٠٢٧-٠١-٠٣",
            "عدد_الأيام": "١٥",
            "رصيد_الإجازات": "٢٨",
            "مكافأة_نهاية_الخدمة": "٩٢٬٥٠٠٫٠",
            "حالة_الاعتماد": "مُعْتَمَد",
        },
    ),
    PairedDocument(
        doc_id="erp_03",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="ReAct Agent Purchase Order Approval Tool Trace",
        title_ar="تتبع استدعاء أداة اعتماد أوامر الشراء لوكيل ReAct",
        region="UAE (Oracle Fusion)",
        english=(
            "ReAct Agent Runbook — Autonomous Purchase Order Approval: Before approving any "
            "capital purchase order between AED 50,000 and AED 250,000, the procurement agent "
            "must invoke `check_budget_availability` and `verify_vendor_kyc`. If cost-center "
            "utilization exceeds 90% or the vendor's trade license expires within 30 days, the "
            "agent must escalate to the Finance Director rather than auto-approving."
        ),
        arabic=(
            "\u200fدليل وكيل \u200eReAct\u200f — الاعتماد الآلي لأوامر الشراء:   قبل اعتماد أي أمر شراء "
            "رأسمالي تتراوح قيمته بين ٥٠٬٠٠٠ و٢٥٠٬٠٠٠ درهم إماراتي، يجب على وكيل المشتريات استدعاء "
            "أداتي التحقق من توفر الميزانية والتحقق من أهلية المورد. وإذا تجاوز استهلاك مركز "
            "التكلفة ٩٠٪ أو قاربت الرخصة التجارية للمورد على الانتهاء خلال ٣٠ يوماً، وجب التصعيد "
            "للمدير المالي بدلاً من الاعتماد الآلي."
        ),
        json_payload_en={
            "session_id": "agt-9921-dubai",
            "tool_name": "approve_purchase_order",
            "tool_args": {
                "po_number": "PO-DXB-77412",
                "cost_center": "CC-IT-CLOUD",
                "total_amount": 142500.0,
                "currency": "AED",
            },
            "tool_result": {
                "status_code": 200,
                "approval_status": "ESCALATED_TO_FINANCE",
                "reason": "Cost center utilization at 92.4% exceeds 90% auto-approval threshold",
                "next_action": "notify_finance_director",
            },
        },
        json_payload_ar={
            "معرف_الجلسة": "agt-٩٩٢١-dubai",
            "اسم_الأداة": "اعتماد_أمر_الشراء",
            "معاملات_الاستدعاء": {
                "رقم_أمر_الشراء": "PO-DXB-٧٧٤١٢",
                "مركز_التكلفة": "CC-IT-CLOUD",
                "المبلغ_الإجمالي": "١٤٢٬٥٠٠٫٠",
                "العملة": "درهم إماراتي",
            },
            "نتيجة_التنفيذ": {
                "رمز_الاستجابة": "٢٠٠",
                "حالة_الاعتماد": "مُصَعَّد_للإدارة_المالية",
                "السبب": "نسبة استهلاك مركز التكلفة ٩٢٫٤٪ تتجاوز سقف الاعتماد الآلي ٩٠٪",
                "الخطوة_التالية": "إشعار_المدير_المالي",
            },
        },
    ),
    PairedDocument(
        doc_id="erp_04",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="Multi-Warehouse SKU Stock Transfer & Safety Stock Chunk",
        title_ar="تحويل مخزون الأصناف بين المستودعات وحد الأمان",
        region="Saudi Arabia (WMS/SAP)",
        english=(
            "Warehouse Inventory Replenishment Rule: Whenever fast-moving SKU inventory at the "
            "Jeddah regional hub drops below its dynamic 14-day safety stock threshold while the "
            "Riyadh central depot holds more than 45 days of cover, the ERP planner automatically "
            "creates an inter-branch stock transport order (STO) scheduled for the next overnight "
            "line-haul dispatch."
        ),
        arabic=(
            "\u200fقاعدة إعادة تزويد المستودعات:   كلما انخفض رصيد أي صنف سريع الدوران في مركز "
            "التوزيع الإقليمي بجدة دون حد مخزون الأمان الديناميكي البالغ ١٤ يوماً بينما يحتفظ "
            "المستودع المركزي بالرياض بتغطية تزيد على ٤٥ يوماً، يُنشئ مخطط \u200eERP\u200f تلقائياً أمر "
            "نقل مخزون بين الفروع (\u200eSTO\u200f) مجدولاً على أقرب رحلة شحن ليلية."
        ),
        json_payload_en={
            "transfer_id": "STO-2026-4419",
            "source_wh": "WH-RYD-CENTRAL",
            "target_wh": "WH-JED-WEST",
            "timestamp": "2026-11-18T21:30:00+03:00",
            "status": "RELEASED_FOR_PICKING",
            "line_items": [
                {"sku": "AC-INV-24K", "qty": 85, "available_qty": 410, "reorder_point": 120},
                {"sku": "REF-NF-520L", "qty": 40, "available_qty": 265, "reorder_point": 60},
            ],
            "notes": "Overnight temperature-monitored trailer #TR-19 assigned",
        },
        json_payload_ar={
            "رقم_أمر_التحويل": "STO-٢٠٢٦-٤٤١٩",
            "المستودع_المصدر": "مستودع_الرياض_المركزي",
            "المستودع_الوجهة": "مستودع_جدة_الغربي",
            "التاريخ_والوقت": "٢٠٢٦-١١-١٨ الساعة ٢١:٣٠",
            "الحالة": "مُحَرَّر_للتجهيز_والالتقاط",
            "بنود_الفاتورة": [
                {"رمز_الصنف": "AC-INV-24K", "الكمية": "٨٥", "الرصيد_المتاح": "٤١٠", "حد_إعادة_الطلب": "١٢٠"},
                {"رمز_الصنف": "REF-NF-520L", "الكمية": "٤٠", "الرصيد_المتاح": "٢٦٥", "حد_إعادة_الطلب": "٦٠"},
            ],
            "الملاحظات": "تم تخصيص شاحنة النقل الليلي المراقبة حرارياً رقم TR-١٩",
        },
    ),
    PairedDocument(
        doc_id="erp_05",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="WPS Monthly Payroll Batch Validation & GOSI Deduction Chunk",
        title_ar="التحقق من دفعة الرواتب الشهرية (نظام حماية الأجور والتأمينات)",
        region="Saudi Arabia (WPS/GOSI)",
        english=(
            "Payroll Compliance Runbook — Wage Protection System (WPS): Prior to transmitting "
            "the monthly SIF salary file to partner banks on the 25th of each month, the payroll "
            "validator verifies that net salary equals basic plus housing and transport allowances "
            "minus GOSI social insurance (9.75% for Saudi nationals) and approved loan deductions, "
            "with zero negative net pay anomalies."
        ),
        arabic=(
            "\u200fدليل امتثال الرواتب — نظام حماية الأجور (\u200eWPS\u200f):   قبل إرسال ملف الرواتب الشهري "
            "(\u200eSIF\u200f) إلى البنوك الشريكة يوم ٢٥ من كل شهر، يتحقق نظام التدقيق من تساوي صافي "
            "الراتب مع الأساسي وبدلي السكن والنقل مخصوماً منه اشتراك التأمينات الاجتماعية (٩٫٧٥٪ "
            "للسعوديين) واستقطاعات السلف المعتمدة، دون أي حالات شاذة لراتب صافٍ سالب."
        ),
        json_payload_en={
            "wps_batch": "WPS-2026-11-KSA",
            "employee_id": "EMP-20914",
            "employee_name": "Noura Al-Harbi",
            "department": "Enterprise AI Engineering",
            "currency": "SAR",
            "base_salary": 18000.0,
            "housing_allowance": 4500.0,
            "transport_allowance": 1500.0,
            "deductions": 2193.75,
            "net_salary": 21806.25,
            "payment_status": "VALIDATED_READY",
        },
        json_payload_ar={
            "نظام_حماية_الأجور": "WPS-٢٠٢٦-١١-KSA",
            "رقم_الموظف": "EMP-٢٠٩١٤",
            "اسم_الموظف": "نورة الحربي",
            "الإدارة": "هندسة الذكاء الاصطناعي للمؤسسات",
            "العملة": "ريال سعودي",
            "الراتب_الأساسي": "١٨٬٠٠٠٫٠",
            "بدل_السكن": "٤٬٥٠٠٫٠",
            "بدل_النقل": "١٬٥٠٠٫٠",
            "الاستقطاعات": "٢٬١٩٣٫٧٥",
            "صافي_الراتب": "٢١٬٨٠٦٫٢٥",
            "حالة_السداد": "مُدَقَّق_وجاهز_للصرف",
        },
    ),
    PairedDocument(
        doc_id="erp_06",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="Fixed-Asset Depreciation Schedule & IFRS IAS 16 Chunk",
        title_ar="جدول إهلاك الأصول الثابتة وفق معيار المحاسبة الدولي ١٦",
        region="Egypt (Oracle ERP)",
        english=(
            "Fixed Assets Accounting Policy (IAS 16): Industrial injection-molding machinery and "
            "automated robotic assembly cells are capitalized at landed cost including installation "
            "and depreciated on a straight-line basis over 10 years (10% annual rate). Quarterly "
            "impairment reviews compare carrying book value against recoverable value in use."
        ),
        arabic=(
            "\u200fسياسة محاسبة الأصول الثابتة (معيار \u200eIAS 16\u200f):   تُرسمل ماكينات الحقن الصناعي "
            "وخلايا التجميع الروبوتية الآلية بتكلفة الوصول شاملة التركيب، وتُهلك بطريقة القسط "
            "الثابت على مدى ١٠ سنوات (معدل إهلاك سنوي ١٠٪). وتُجرى مراجعات ربع سنوية لاضمحلال "
            "القيمة لمقارنة القيمة الدفترية بالقيمة القابلة للاسترداد من الاستخدام."
        ),
        json_payload_en={
            "asset_id": "FA-EGY-8821",
            "asset_class": "Robotic Assembly Line",
            "branch": "10th of Ramadan Plant 3",
            "cost_center": "CC-PROD-03",
            "currency": "EGP",
            "book_value": 18450000.0,
            "accum_depr": 6150000.0,
            "useful_life_yrs": 10,
            "status": "ACTIVE_IN_SERVICE",
        },
        json_payload_ar={
            "رقم_الأصل": "FA-EGY-٨٨٢١",
            "فئة_الأصل": "خط تجميع روبوتي آلي",
            "الفرع": "مصنع العاشر من رمضان ٣",
            "مركز_التكلفة": "CC-PROD-03",
            "العملة": "جنيه مصري",
            "القيمة_الدفترية": "١٨٬٤٥٠٬٠٠٠٫٠",
            "الإهلاك_المتراكم": "٦٬١٥٠٬٠٠٠٫٠",
            "العمر_الإنتاجي_بالسنوات": "١٠",
            "الحالة": "نشط_في_الخدمة",
        },
    ),
    PairedDocument(
        doc_id="erp_07",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="Vendor Onboarding KYC, Commercial Registry & Zakat Check",
        title_ar="التحقق من أهلية الموردين والسجل التجاري وشهادة الزكاة",
        region="Saudi Arabia (Procurement)",
        english=(
            "Vendor Master Data Governance: New domestic suppliers cannot be activated in SAP "
            "Ariba without verified Commercial Registration (CR), active ZATCA VAT and Zakat "
            "certificates, and a bank-stamped IBAN confirmation matching the legal entity name. "
            "High-risk vendors exceeding SAR 500,000 annual spend undergo enhanced beneficial "
            "ownership screening."
        ),
        arabic=(
            "\u200fحوكمة البيانات الرئيسية للموردين:   لا يَجُوزُ تفعيل أي مورد محلي جديد في نظام "
            "\u200eSAP Ariba\u200f قبل التحقق من السجل التجاري الساري، وشهادتي ضريبة القيمة المضافة "
            "والزكاة، وإثبات الآيبان المختوم من البنك والمطابق للاسم القانوني للمنشأة. ويخضع "
            "الموردون مرتفعو المخاطر الذين يتجاوز إنفاقهم السنوي ٥٠٠٬٠٠٠ ريال لفحص معزّز للمالك المستفيد."
        ),
        json_payload_en={
            "vendor_id": "VND-KSA-6012",
            "vendor_name": "Najd Precision Packaging Ltd.",
            "cr_number": "1010648291",
            "vat_number": "300918273600003",
            "zakat_cert": "ZKT-2026-99104",
            "iban": "SA4420000001234567890123",
            "risk_tier": "LOW",
            "kyc_status": "VERIFIED",
        },
        json_payload_ar={
            "رقم_المورد": "VND-KSA-٦٠١٢",
            "اسم_المورد": "شركة نجـــد للتغليف الدقيق المحدودة",
            "السجل_التجاري": "١٠١٠٦٤٨٢٩١",
            "الرقم_الضريبي": "٣٠٠٩١٨٢٧٣٦٠٠٠٠٣",
            "شهادة_الزكاة": "ZKT-٢٠٢٦-٩٩١٠٤",
            "الحساب_البنكي_آيبان": "SA4420000001234567890123",
            "تصنيف_المخاطر": "منخفض",
            "حالة_التحقق": "مُوَثَّق_ومُعْتَمَد",
        },
    ),
    PairedDocument(
        doc_id="erp_08",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="IT ServiceNow P1 ERP Database Incident Escalation Payload",
        title_ar="تصعيد حادث أولوية أولى لقاعدة بيانات ERP عبر ServiceNow",
        region="UAE / GCC (ITSM)",
        english=(
            "ITSM Runbook — P1 ERP Outage Escalation: When SAP HANA primary database memory "
            "utilization exceeds 92% for 5 consecutive minutes or invoice-posting latency crosses "
            "8,000 ms, the AIOps agent creates a P1 ServiceNow incident, pages the on-call Basis "
            "engineer within 15 minutes, and freezes non-critical batch reporting jobs."
        ),
        arabic=(
            "\u200fدليل عمليات تقنية المعلومات — تصعيد أعطال \u200eERP\u200f من الأولوية الأولى:   عندما يتجاوز "
            "استهلاك ذاكرة قاعدة بيانات \u200eSAP HANA\u200f الأساسية ٩٢٪ لمدة ٥ دقائق متواصلة أو يتخطى "
            "زمن ترحيل الفواتير ٨٬٠٠٠ مللي ثانية، يُنشئ وكيل \u200eAIOps\u200f تذكرة \u200eP1\u200f في "
            "\u200eServiceNow\u200f ويستدعي مهندس \u200eBasis\u200f المناوب خلال ١٥ دقيقة مع تجميد تقارير الدفعات غير الحرجة."
        ),
        json_payload_en={
            "ticket_id": "INC0094821",
            "priority": "P1_CRITICAL",
            "status": "IN_PROGRESS",
            "channel": "AIOps_Prometheus_Webhook",
            "assigned_team": "SAP_Basis_OnCall",
            "sla_hours": 1,
            "timestamp": "2026-11-22T10:14:00+04:00",
            "summary": "SAP HANA primary node memory at 94.6%; batch reports paused",
            "next_action": "execute_memory_reclaim_and_failover_check",
        },
        json_payload_ar={
            "رقم_التذكرة": "INC٠٠٩٤٨٢١",
            "الأولوية": "أولوية_أولى_حرجة",
            "الحالة": "قيد_المعالجة",
            "القناة": "تنبيه_مراقبة_آلي",
            "الفريق_المسؤول": "فريق_مناوبة_SAP_Basis",
            "مستوى_الخدمة_بالساعات": "١",
            "التاريخ_والوقت": "٢٠٢٦-١١-٢٢ الساعة ١٠:١٤",
            "ملخص_المشكلة": "وصول ذاكرة عقدة SAP HANA الأساسية إلى ٩٤٫٦٪ وتم تعليق تقارير الدفعات",
            "الخطوة_التالية": "تحرير_الذاكرة_وفحص_جاهزية_العقدة_البديلة",
        },
    ),
    PairedDocument(
        doc_id="erp_09",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="B2B Credit Limit Override & Collections Agent Policy",
        title_ar="سياسة تجاوز الحد الائتماني لعملاء الجملة وتحصيل الذمم",
        region="Egypt / Saudi Arabia",
        english=(
            "Credit Control Policy: Automated distributor orders exceeding the approved credit "
            "limit by up to 10% may be released automatically only if Days Sales Outstanding "
            "(DSO) is under 45 days and zero invoices are past due by more than 15 days. Larger "
            "overrides require Regional Credit Committee approval with an updated bank guarantee."
        ),
        arabic=(
            "\u200fسياسة الرقابة الائتمانية:   يُسمح بالإفراج التلقائي عن طلبات الموزعين التي تتجاوز "
            "الحد الائتماني المعتمد بنسبة تصل إلى ١٠٪ فقط إذا كان متوسط فترة التحصيل (\u200eDSO\u200f) أقل "
            "من ٤٥ يوماً وعدم وجود أي فاتورة متأخرة لأكثر من ١٥ يوماً. وتتطلب التجاوزات الأكبر "
            "موافقة لجنة الائتمان الإقليمية مع خطاب ضمان بنكي مُحدَّث."
        ),
        json_payload_en={
            "tool_name": "evaluate_distributor_credit",
            "customer_id": "CUST-DIST-3318",
            "customer_name": "Delta Electronics Distribution Co.",
            "branch": "Cairo Wholesale",
            "currency": "EGP",
            "total_amount": 3450000.0,
            "payment_method": "NET_45_CREDIT",
            "approval_status": "REQUIRES_COMMITTEE_REVIEW",
            "approver": "Regional_Credit_Committee",
            "reason": "Order exceeds approved credit ceiling by 14.2%",
        },
        json_payload_ar={
            "اسم_الأداة": "تقييم_الائتمان_للموزع",
            "رقم_العميل": "CUST-DIST-٣٣١٨",
            "اسم_العميل": "شركة الدلتا لتوزيع الإلكترونيات",
            "الفرع": "مبيعات الجملة — القاهرة",
            "العملة": "جنيه مصري",
            "المبلغ_الإجمالي": "٣٬٤٥٠٬٠٠٠٫٠",
            "طريقة_الدفع": "آجل_٤٥_يوماً",
            "حالة_الاعتماد": "يتطلب_مراجعة_لجنة_الائتمان",
            "المعتمد": "لجنة_الائتمان_الإقليمية",
            "السبب": "الطلب يتجاوز السقف الائتماني المعتمد بنسبة ١٤٫٢٪",
        },
    ),
    PairedDocument(
        doc_id="erp_10",
        vertical="erp_rag_chunks",
        vertical_label_en=VERTICAL_METADATA["erp_rag_chunks"]["label_en"],
        vertical_label_ar=VERTICAL_METADATA["erp_rag_chunks"]["label_ar"],
        title_en="ZATCA Phase-2 B2B E-Invoice Credit Note Generation Payload",
        title_ar="بيانات إصدار إشعار دائن إلكتروني متوافق مع زاتكا المرحلة الثانية",
        region="Saudi Arabia (ZATCA)",
        english=(
            "E-Invoicing Integration Guide (ZATCA Phase-2): Every B2B tax credit note referencing "
            "an already cleared invoice must carry the original invoice UUID, sequential Invoice "
            "Counter Value (ICV), Previous Invoice Hash (PIH), and explicit VAT return reason "
            "code before synchronous clearance through the Fatoora production API."
        ),
        arabic=(
            "\u200fدليل التكامل للفوترة الإلكترونية (المرحلة الثانية — زاتكا):   يجب أن يحمل كل إشعار "
            "دائن ضريبي بين المنشآت (\u200eB2B\u200f) يشير إلى فاتورة مُعتمدة سابقاً المعرّف الفريد للفاتورة "
            "الأصلية، وقيمة عدّاد الفواتير التسلسلي (\u200eICV\u200f)، وبصمة الفاتورة السابقة (\u200ePIH\u200f)، "
            "ورمز سبب الإشعار الضريبي قبل الاعتماد الفوري عبر واجهة منصة فاتورة."
        ),
        json_payload_en={
            "invoice_id": "CN-2026-00491",
            "issue_date": "2026-11-25",
            "customer_name": "Al-Sharqiah Retail Group",
            "vat_number": "311204958100003",
            "currency": "SAR",
            "subtotal": 4890.0,
            "vat_rate": "15%",
            "vat_amount": 733.5,
            "total_amount": 5623.5,
            "reason": "Damaged transit cartons returned per delivery note DN-7721",
            "status": "CLEARED_BY_FATOORA",
            "attachments": ["DN-7721.pdf", "ZATCA-XML-00491.xml"],
        },
        json_payload_ar={
            "رقم_الفاتورة": "CN-٢٠٢٦-٠٠٤٩١",
            "تاريخ_الإصدار": "٢٠٢٦-١١-٢٥",
            "اسم_العميل": "مجموعة الشرقيـــة للتجزئة",
            "الرقم_الضريبي": "٣١١٢٠٤٩٥٨١٠٠٠٠٣",
            "العملة": "ريال سعودي",
            "المبلغ_قبل_الضريبة": "٤٬٨٩٠٫٠",
            "نسبة_الضريبة": "١٥٪",
            "ضريبة_القيمة_المضافة": "٧٣٣٫٥",
            "المبلغ_الإجمالي": "٥٬٦٢٣٫٥",
            "السبب": "إرجاع كراتين تالفة أثناء الشحن وفق إذن الاستلام DN-٧٧٢١",
            "الحالة": "مُعْتَمَد_من_منصة_فاتورة",
            "المرفقات": ["DN-7721.pdf", "ZATCA-XML-00491.xml"],
        },
    ),
)


def get_corpus_by_vertical() -> Dict[str, List[PairedDocument]]:
    """Group all 60 paired documents by vertical key in canonical order."""
    grouped: Dict[str, List[PairedDocument]] = {k: [] for k in VERTICAL_METADATA}
    for doc in PAIRED_CORPUS:
        grouped[doc.vertical].append(doc)
    return grouped


def get_json_payload_pairs() -> List[PairedDocument]:
    """Return all paired documents that carry structured EN/AR JSON tool payloads."""
    return [
        doc
        for doc in PAIRED_CORPUS
        if doc.json_payload_en is not None and doc.json_payload_ar is not None
    ]
