ASSIGNMENTS = [
    {
        "id": "word_business_memo",
        "module_id": "word",
        "title": "Word Business Memo",
        "instructions": "Create a one-page professional memo with a title, date, recipient, subject line, body paragraphs, bullet list, and page number.",
        "rubric": "Formatting: 25 points\nProfessional tone: 25 points\nCompleteness: 25 points\nGrammar and clarity: 25 points",
        "points": 100
    },
    {
        "id": "word_report_toc",
        "module_id": "word",
        "title": "Word Report With Table of Contents",
        "instructions": "Create a short report with Heading 1 and Heading 2 styles, page numbers, a table, and an automatic table of contents.",
        "rubric": "Use of styles: 25 points\nTOC accuracy: 25 points\nLayout quality: 25 points\nFinal polish: 25 points",
        "points": 100
    },
    {
        "id": "excel_budget_tracker",
        "module_id": "excel",
        "title": "Excel Budget Tracker",
        "instructions": "Build a monthly budget with income, expenses, formulas, totals, remaining balance, and a chart.",
        "rubric": "Formula accuracy: 35 points\nOrganization: 25 points\nChart quality: 20 points\nProfessional formatting: 20 points",
        "points": 100
    },
    {
        "id": "excel_pivottable_report",
        "module_id": "excel",
        "title": "Excel PivotTable Report",
        "instructions": "Create a dataset table, PivotTable summary, PivotChart, and short written insight.",
        "rubric": "Dataset structure: 20 points\nPivotTable accuracy: 30 points\nChart quality: 25 points\nInsight statement: 25 points",
        "points": 100
    },
    {
        "id": "ppt_training_deck",
        "module_id": "powerpoint",
        "title": "PowerPoint Training Deck",
        "instructions": "Create a 5-slide training deck with clear slide titles, consistent design, visuals, and speaker notes.",
        "rubric": "Slide clarity: 30 points\nDesign consistency: 25 points\nSpeaker notes: 20 points\nProfessional delivery: 25 points",
        "points": 100
    },
    {
        "id": "outlook_meeting_packet",
        "module_id": "outlook",
        "title": "Outlook Meeting Packet",
        "instructions": "Draft a professional meeting invitation, agenda email, reminder email, and follow-up email.",
        "rubric": "Subject lines: 20 points\nProfessional tone: 30 points\nComplete details: 30 points\nAction steps: 20 points",
        "points": 100
    },
    {
        "id": "teams_collaboration_plan",
        "module_id": "teams",
        "title": "Teams Collaboration Plan",
        "instructions": "Design a team workspace with channels, meeting norms, file-sharing rules, and communication expectations.",
        "rubric": "Channel structure: 25 points\nMeeting plan: 25 points\nFile plan: 25 points\nProfessional norms: 25 points",
        "points": 100
    },
    {
        "id": "onedrive_file_system",
        "module_id": "onedrive",
        "title": "OneDrive File Organization System",
        "instructions": "Create a folder structure and file naming plan for a school, business, or nonprofit project.",
        "rubric": "Folder logic: 30 points\nNaming system: 30 points\nPermission plan: 25 points\nClarity: 15 points",
        "points": 100
    },
    {
        "id": "access_student_database",
        "module_id": "access",
        "title": "Access Student Database Design",
        "instructions": "Design database tables, fields, primary keys, relationships, one form, one query, and one report.",
        "rubric": "Table design: 30 points\nRelationships: 25 points\nQuery and report: 25 points\nClarity: 20 points",
        "points": 100
    },
    {
        "id": "workplace_capstone_packet",
        "module_id": "workplace",
        "title": "Full Workplace Capstone Packet",
        "instructions": "Submit a complete workplace packet using Word, Excel, PowerPoint, Outlook, Teams, and OneDrive planning.",
        "rubric": "Multi-app integration: 35 points\nAccuracy: 25 points\nProfessional polish: 25 points\nReflection: 15 points",
        "points": 100
    },
]


GLOSSARY = {
    "Ribbon": "The command area at the top of Microsoft Office apps.",
    "Workbook": "An Excel file that contains one or more worksheets.",
    "Worksheet": "A single spreadsheet tab inside an Excel workbook.",
    "Cell": "A box in Excel where data or formulas are entered.",
    "Formula": "An Excel expression that calculates a result.",
    "Function": "A built-in Excel formula, such as SUM or AVERAGE.",
    "PivotTable": "An Excel tool that summarizes large datasets.",
    "XLOOKUP": "An Excel function used to find matching information in a table.",
    "Track Changes": "A Word feature that shows edits made to a document.",
    "Mail Merge": "A Word feature used to create personalized letters, labels, or emails.",
    "Slide Master": "A PowerPoint tool that controls consistent slide layouts.",
    "Speaker Notes": "Private notes used by a presenter during a PowerPoint presentation.",
    "BCC": "Blind carbon copy. It hides recipient addresses from other recipients.",
    "Rule": "An Outlook automation that sorts or handles messages.",
    "Channel": "A Teams space organized around a topic, project, or group.",
    "OneDrive Sync": "A feature that keeps cloud files connected to a device.",
    "Version History": "A tool that restores or reviews earlier versions of a file.",
    "Primary Key": "A unique identifier for records in an Access table.",
    "Query": "An Access object used to find, filter, or change data.",
    "Report": "An Access object used to format and print database summaries."
}


TEMPLATES = [
    {
        "name": "Business Memo Template",
        "file": "business_memo_template.txt",
        "content": "TO:\nFROM:\nDATE:\nSUBJECT:\n\nPurpose:\n\nKey Points:\n- \n- \n- \n\nNext Steps:\n"
    },
    {
        "name": "Meeting Agenda Template",
        "file": "meeting_agenda_template.txt",
        "content": "Meeting Title:\nDate:\nTime:\nLocation/Link:\nAttendees:\n\nAgenda:\n1.\n2.\n3.\n\nAction Items:\n"
    },
    {
        "name": "Excel Budget Template",
        "file": "excel_budget_template.csv",
        "content": "Category,Planned Amount,Actual Amount,Difference\nIncome,0,0,=B2-C2\nRent,0,0,=B3-C3\nFood,0,0,=B4-C4\nTransportation,0,0,=B5-C5\nSavings,0,0,=B6-C6\n"
    },
    {
        "name": "PowerPoint Outline Template",
        "file": "powerpoint_outline_template.txt",
        "content": "Slide 1: Title\nSlide 2: Purpose\nSlide 3: Main Point 1\nSlide 4: Main Point 2\nSlide 5: Recommendation or Closing\n"
    },
    {
        "name": "Professional Email Template",
        "file": "professional_email_template.txt",
        "content": "Subject:\n\nHello [Name],\n\nI am writing to [purpose].\n\n[Main details]\n\nThe next step is [action].\n\nThank you,\n[Your Name]\n"
    },
    {
        "name": "OneDrive Folder Plan Template",
        "file": "onedrive_folder_plan_template.txt",
        "content": "Main Folder:\n\n01_Admin\n02_Word_Documents\n03_Excel_Spreadsheets\n04_PowerPoint_Presentations\n05_Submitted_Final_Files\n06_Archive\n\nNaming Rule:\nProjectName_FileType_Version_Date\n"
    }
]


FINAL_EXAM_SIZE = 100
PASSING_SCORE = 80
