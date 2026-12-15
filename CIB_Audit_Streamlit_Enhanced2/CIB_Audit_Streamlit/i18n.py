"""UI strings (English / Arabic) and display helpers for the CIB audit app."""

STATUSES = [
    'Not assessed',
    'Pending evidence',
    'Completed — evidence verified',
    'Unresolved — gap confirmed',
    'Not applicable — justified',
]
STATUS_ICON = ['⚪', '🟡', '🟢', '🔴', '⚫']
STATUS_COLOR = ['#94A3B8', '#D97706', '#15803D', '#B91C1C', '#475569']
STATUS_SHORT = {
    'en': ['Not assessed', 'Pending evidence', 'Met', 'Not met', 'N/A'],
    'ar': ['لم يُقيَّم', 'بانتظار الدليل', 'مستوفى', 'غير مستوفى', 'لا ينطبق'],
}
STATUS_LONG = {
    'en': STATUSES,
    'ar': ['لم يُقيَّم', 'بانتظار الدليل', 'مكتمل — تم التحقق من الدليل', 'غير محلول — فجوة مؤكدة', 'لا ينطبق — مبرَّر'],
}

LEVELS = ['High', 'Medium', 'Low']
SEV_COLOR = {'High': '#B91C1C', 'Medium': '#C2410C', 'Low': '#1D4ED8'}
URGENCIES = ['Immediate', '1–2 Weeks', '1–3 Months', '3–6 Months']
URG_RANK = {u: i for i, u in enumerate(URGENCIES)}
URG_COLOR = {'Immediate': '#7F1D1D', '1–2 Weeks': '#B91C1C', '1–3 Months': '#B45309', '3–6 Months': '#0F766E'}

DOMAIN_AR = {
    'Access Control & Identity Management': 'التحكم في الوصول وإدارة الهوية',
    'Network & Infrastructure Security': 'أمن الشبكات والبنية التحتية',
    'Asset & Vulnerability Management': 'إدارة الأصول والثغرات',
    'Incident Response & Business Continuity': 'الاستجابة للحوادث واستمرارية الأعمال',
    'Data Protection & Encryption': 'حماية البيانات والتشفير',
    'Vendor & Supply Chain Risk': 'مخاطر الموردين وسلسلة التوريد',
}
DOMAIN_SHORT = {
    'Access Control & Identity Management': 'Access & Identity',
    'Network & Infrastructure Security': 'Network & Infra',
    'Asset & Vulnerability Management': 'Assets & Vulns',
    'Incident Response & Business Continuity': 'Incident & BCP',
    'Data Protection & Encryption': 'Data Protection',
    'Vendor & Supply Chain Risk': 'Vendors & Supply',
}
DOMAIN_ICON = {
    'Access Control & Identity Management': '🔑',
    'Network & Infrastructure Security': '🌐',
    'Asset & Vulnerability Management': '🧰',
    'Incident Response & Business Continuity': '🚨',
    'Data Protection & Encryption': '🔒',
     'Vendor & Supply Chain Risk': '🤝',
}

LEVEL_AR = {'High': 'عالية', 'Medium': 'متوسطة', 'Low': 'منخفضة'}
URG_AR = {'Immediate': 'فوري', '1–2 Weeks': 'خلال 1–2 أسبوع', '1–3 Months': 'خلال 1–3 أشهر', '3–6 Months': 'خلال 3–6 أشهر'}

T = {
    'en': {
        'app_title': 'CIB Cybersecurity Audit',
        'app_sub': 'BINF 711 · Simulated assessment of retail digital banking and its supporting IT · NIST CSF 2.0 + PCI DSS v4.0.1',
        'nav_dash': '📊 Dashboard', 'nav_audit': '📋 Audit workspace', 'nav_plan': '🚨 Action plan',
        'nav_refs': '📚 Standards', 'nav_about': 'ℹ️ About',
        'sidebar_ws': 'Assessment', 'a_title': 'Assessment title', 'a_date': 'Assessment date', 'a_lang': 'Language / اللغة',
        'save_restore': 'Save & restore', 'export_json': '⬇️ Export audit JSON', 'restore_json': 'Restore a previous JSON export',
        'import_btn': 'Import saved assessment', 'imported': 'Assessment imported.', 'reset': 'Reset assessment',
        'reset_help': 'Clears every answer, finding and ticked step in this browser session.', 'reset_btn': 'Clear everything',
        'reset_done': 'Assessment cleared.', 'unsaved': '{n} unsaved change(s) — export JSON before closing.', 'saved_ok': 'All changes exported.',
        'sim_warn': 'Academic simulation. Do not enter real bank data, passwords or confidential evidence.',
        'persist_note': 'Data lives in this browser session only. Export the JSON regularly; import it to continue later.',
        'kpi_items': 'Checklist items', 'kpi_assessed': 'Assessed', 'kpi_met': 'Verified met', 'kpi_gaps': 'Confirmed gaps',
        'kpi_pending': 'Pending evidence', 'kpi_remaining': 'Remaining', 'kpi_high': 'High-severity gaps',
        'dash_progress': 'Progress by domain', 'dash_status_mix': 'Status mix', 'dash_top': 'Top priorities right now',
        'dash_empty': 'No gaps confirmed yet. Start in the Audit workspace and mark outcomes as you interview the client.',
        'dash_domain_tbl': 'Domain overview', 'col_domain': 'Domain', 'col_items': 'Items', 'col_done': 'Assessed %',
        'col_gaps': 'Gaps', 'col_pending': 'Pending',
        'f_search': 'Search ID, title, standard…', 'f_domain': 'Domain', 'f_status': 'Status', 'f_all': 'All', 'f_hide': 'Hide completed',
        'list_count': 'Showing {a} of {b} items', 'completed_shelf': '✅ Completed items ({n})', 'reopen': 'Reopen',
        'no_items': 'No items match the current filters.', 'pick_item': 'Pick an item from the list.',
        'item_of': 'Item {i} of {n}', 'prev': '← Previous', 'next': 'Next →',
        'audit_q': 'Audit question', 'standard_ctrl': 'Standard & Control', 'framework': 'Framework',
        'nist_func': 'CSF Function', 'nist_cat': 'CSF Category', 'nist_outcome': 'Official outcome statement',
        'pci_req': 'PCI DSS principal requirement', 'nist_trunc': 'Statement shortened with “…” — the full text is in the NIST PDF.',
        'pci_note': 'The first link opens a public PCI SSC document (SAQ D, v4.0) that reproduces the requirement text — press Ctrl+F and search the requirement number. v4.0.1 may differ slightly; the library link has the current standard (free registration).',
        'open_std': 'Open official standard', 'explain': '💡 Explain & prepare for TA questions', 'concept': 'Concept',
        'lecture': 'Lecture link', 'ta_q': 'Likely TA question', 'ta_a': 'Suggested answer',
        'risk': 'Proposed risk', 'urgency': 'Proposed urgency', 'why': 'Why it matters (justification)',
        'escalation': 'Escalation rule (original wording)', 'verify': 'A · Verification steps during the interview',
        'remediate': 'B · Remediation actions (only if a gap is confirmed)', 'steps_done': '{a}/{b} verification steps ticked',
        'outcome': 'Interview outcome', 'outcome_hint': 'Was the requirement met? Deselect to reset to “Not assessed”.',
        'answer': 'Client answer / interview notes', 'evidence': 'Evidence reviewed or still needed',
        'finding': 'Confirmed gap — what exactly is not satisfied?', 'sev_actual': 'Actual severity',
        'sev_use': 'Use proposed', 'actions_sel': 'Actions to include in the report', 'owner': 'Action owner (role / team)',
        'target': 'Agreed remediation window', 'target_use': 'Use proposed urgency', 'na_why': 'Why is this control not applicable?',
        'warn_na': 'Record a scope-based reason before relying on “Not applicable”.',
        'warn_ev': 'Marked as met without recorded evidence — add a note on what was verified.',
        'toast_done': '{id} marked as met — moved to the completed shelf.', 'toast_gap': '{id} recorded as a gap — added to the action plan.',
        'plan_title': 'Prioritized unresolved action items', 'plan_sub': 'Ordered by urgency (agreed window, else proposed), then severity. Only confirmed gaps appear here.',
        'plan_empty': 'No confirmed gaps yet. This does not mean CIB is compliant — it means nothing has been confirmed so far.',
        'col_id': 'ID', 'col_control': 'Control', 'col_standard': 'Standard', 'col_sev': 'Severity', 'col_urg': 'Urgency',
        'col_owner': 'Owner', 'col_finding': 'Finding', 'col_actions': 'Actions', 'col_rank': '#',
        'unassigned': 'Unassigned', 'pending_pending': '⏳ Pending verification ({n})', 'na_list': '⚫ Not applicable ({n})',
        'dl_csv': '⬇️ CSV', 'dl_md': '⬇️ Markdown', 'dl_html': '⬇️ Printable report (HTML)',
        'dl_html_hint': 'Open the HTML file and use Print → Save as PDF for a client-ready PDF.',
        'refs_title': 'Standards register', 'refs_sub': 'Every checklist item maps to a specific control. Use this table when the client asks “which section is this based on?”.',
        'refs_links': 'Official sources', 'refs_rules': 'Project rules (BINF 711 §2.4 template)',
        'about_title': 'About this tool',
    },
    'ar': {
        'app_title': 'قائمة تدقيق الأمن السيبراني — CIB',
        'app_sub': 'BINF 711 · تقييم محاكى للخدمات المصرفية الرقمية للأفراد والتقنية الداعمة · NIST CSF 2.0 و PCI DSS v4.0.1',
        'nav_dash': '📊 لوحة المتابعة', 'nav_audit': '📋 مساحة التدقيق', 'nav_plan': '🚨 خطة الإجراءات',
        'nav_refs': '📚 المعايير', 'nav_about': 'ℹ️ حول الأداة',
        'sidebar_ws': 'التقييم', 'a_title': 'عنوان التقييم', 'a_date': 'تاريخ التقييم', 'a_lang': 'Language / اللغة',
        'save_restore': 'الحفظ والاستعادة', 'export_json': '⬇️ تصدير التقييم (JSON)', 'restore_json': 'استعادة ملف JSON سابق',
        'import_btn': 'استيراد التقييم المحفوظ', 'imported': 'تم استيراد التقييم.', 'reset': 'إعادة ضبط التقييم',
        'reset_help': 'يمسح كل الإجابات والنتائج والخطوات المحددة في هذه الجلسة.', 'reset_btn': 'مسح كل شيء',
        'reset_done': 'تم مسح التقييم.', 'unsaved': '{n} تغيير غير محفوظ — صدّر ملف JSON قبل الإغلاق.', 'saved_ok': 'تم تصدير كل التغييرات.',
        'sim_warn': 'محاكاة أكاديمية. لا تُدخل بيانات بنكية حقيقية أو كلمات مرور أو أدلة سرية.',
        'persist_note': 'البيانات محفوظة في جلسة المتصفح فقط. صدّر ملف JSON بانتظام واستورده لاحقًا للمتابعة.',
        'kpi_items': 'بنود القائمة', 'kpi_assessed': 'تم تقييمه', 'kpi_met': 'مستوفى ومؤكد', 'kpi_gaps': 'فجوات مؤكدة',
        'kpi_pending': 'بانتظار الدليل', 'kpi_remaining': 'المتبقي', 'kpi_high': 'فجوات عالية الخطورة',
        'dash_progress': 'التقدم حسب المجال', 'dash_status_mix': 'توزيع الحالات', 'dash_top': 'أهم الأولويات الآن',
        'dash_empty': 'لم تُؤكَّد أي فجوات بعد. ابدأ من مساحة التدقيق وسجّل النتائج أثناء مقابلة العميل.',
        'dash_domain_tbl': 'نظرة عامة على المجالات', 'col_domain': 'المجال', 'col_items': 'البنود', 'col_done': 'نسبة التقييم %',
        'col_gaps': 'الفجوات', 'col_pending': 'معلّق',
        'f_search': 'ابحث بالرمز أو العنوان أو المعيار…', 'f_domain': 'المجال', 'f_status': 'الحالة', 'f_all': 'الكل', 'f_hide': 'إخفاء المكتمل',
        'list_count': 'عرض {a} من {b} بندًا', 'completed_shelf': '✅ البنود المكتملة ({n})', 'reopen': 'إعادة فتح',
        'no_items': 'لا توجد بنود تطابق عوامل التصفية الحالية.', 'pick_item': 'اختر بندًا من القائمة.',
        'item_of': 'البند {i} من {n}', 'prev': 'السابق ←', 'next': '→ التالي',
        'audit_q': 'سؤال التدقيق', 'standard_ctrl': 'المعيار والضابط', 'framework': 'الإطار',
        'nist_func': 'وظيفة CSF', 'nist_cat': 'فئة CSF', 'nist_outcome': 'نص النتيجة الرسمي (بالإنجليزية)',
        'pci_req': 'المتطلب الرئيسي في PCI DSS', 'nist_trunc': 'النص مختصر بعلامة «…» — النص الكامل في ملف NIST.',
        'pci_note': 'الرابط الأول يفتح وثيقة عامة من مجلس PCI (SAQ D، الإصدار 4.0) تعرض نص المتطلب — اضغط Ctrl+F وابحث برقم المتطلب. قد يختلف الإصدار 4.0.1 قليلًا؛ رابط المكتبة يحوي المعيار الحالي (تسجيل مجاني).',
        'open_std': 'فتح المعيار الرسمي', 'explain': '💡 شرح البند والتحضير لأسئلة المعيد', 'concept': 'المفهوم',
        'lecture': 'ربط المحاضرة', 'ta_q': 'سؤال محتمل من المعيد', 'ta_a': 'إجابة مقترحة',
        'risk': 'الخطورة المقترحة', 'urgency': 'الاستعجال المقترح', 'why': 'لماذا يهم؟ (التبرير)',
        'escalation': 'قاعدة التصعيد (النص الأصلي بالإنجليزية)', 'verify': 'أ · خطوات التحقق أثناء المقابلة',
        'remediate': 'ب · إجراءات المعالجة (فقط عند تأكيد الفجوة)', 'steps_done': 'تم تحديد {a}/{b} من خطوات التحقق',
        'outcome': 'نتيجة المقابلة', 'outcome_hint': 'اختر النتيجة. ألغِ التحديد للعودة إلى «لم يُقيَّم».',
        'answer': 'إجابة العميل / ملاحظات المقابلة', 'evidence': 'الأدلة التي روجعت أو المطلوبة',
        'finding': 'الفجوة المؤكدة — ما الذي لم يُستوفَ بالضبط؟', 'sev_actual': 'الخطورة الفعلية',
        'sev_use': 'استخدم المقترحة', 'actions_sel': 'الإجراءات المضمَّنة في التقرير', 'owner': 'مسؤول الإجراء (دور / فريق)',
        'target': 'مهلة المعالجة المتفق عليها', 'target_use': 'استخدم الاستعجال المقترح', 'na_why': 'لماذا لا ينطبق هذا الضابط؟',
        'warn_na': 'سجّل مبررًا مبنيًا على النطاق قبل الاعتماد على «لا ينطبق».',
        'warn_ev': 'سُجّل كمستوفى دون دليل — أضف ملاحظة بما تم التحقق منه.',
        'toast_done': 'تم تسجيل {id} كمستوفى — نُقل إلى البنود المكتملة.', 'toast_gap': 'سُجّل {id} كفجوة — أُضيف إلى خطة الإجراءات.',
        'plan_title': 'بنود الإجراءات غير المحلولة مرتبةً بالأولوية', 'plan_sub': 'مرتبة بالاستعجال (المهلة المتفق عليها وإلا المقترحة) ثم الخطورة. تظهر هنا الفجوات المؤكدة فقط.',
        'plan_empty': 'لا فجوات مؤكدة بعد. هذا لا يعني أن البنك ممتثل — بل أنه لم يتأكد شيء حتى الآن.',
        'col_id': 'الرمز', 'col_control': 'الضابط', 'col_standard': 'المعيار', 'col_sev': 'الخطورة', 'col_urg': 'الاستعجال',
        'col_owner': 'المسؤول', 'col_finding': 'النتيجة', 'col_actions': 'الإجراءات', 'col_rank': '#',
        'unassigned': 'غير مسند', 'pending_pending': '⏳ بانتظار التحقق ({n})', 'na_list': '⚫ لا ينطبق ({n})',
        'dl_csv': '⬇️ CSV', 'dl_md': '⬇️ Markdown', 'dl_html': '⬇️ تقرير للطباعة (HTML)',
        'dl_html_hint': 'افتح ملف HTML ثم اختر طباعة ← حفظ كـ PDF للحصول على تقرير جاهز للعميل.',
        'refs_title': 'سجل المعايير', 'refs_sub': 'كل بند في القائمة مرتبط بضابط محدد. استخدم هذا الجدول عند سؤال العميل: «على أي قسم يستند هذا البند؟».',
        'refs_links': 'المصادر الرسمية', 'refs_rules': 'قواعد المشروع (قالب BINF 711 البند 2.4)',
        'about_title': 'حول هذه الأداة',
    },
}


def tr(lang, key, **kw):
    s = T.get(lang, T['en']).get(key) or T['en'].get(key, key)
    return s.format(**kw) if kw else s


def domain_label(lang, d):
    return DOMAIN_AR.get(d, d) if lang == 'ar' else d


def level_label(lang, lv):
    return LEVEL_AR.get(lv, lv) if lang == 'ar' else lv


def urg_label(lang, u):
    return URG_AR.get(u, u) if lang == 'ar' else u
