# ============================================================
#  ADVANCED AI MOCK TEST APP — FINAL VERSION
#  File: D:\Gov_exam_Test\testing\Advance_AI\app.py
#  Run:  cd D:\Gov_exam_Test\testing\Advance_AI
#        .\venv\Scripts\activate
#        python app.py
#  Open: http://127.0.0.1:5000
# ============================================================
# This is sargam 

from flask import Flask, request, jsonify, session, redirect, url_for
from markupsafe import Markup
import requests, json, random, time, uuid, re, math
from threading import Thread, Lock

app = Flask(__name__)
app.secret_key = "mock-test-secret-key-2025"

# ============================================================
#  CONFIG
# ============================================================
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"
OLLAMA_TIMEOUT = 90
MIN_TO_START = 2
MAX_RETRY = 3
LOCK = Lock()

# ============================================================
#  EXAMS DATABASE — REAL PATTERNS
# ============================================================
EXAMS = {
    # ——— ENGINEERING ———
    "JEE Main": {
        "category": "Engineering",
        "total_questions": 90,
        "duration": 180,
        "positive": 4, "negative": -1,
        "subjects": [
            {"name": "Physics", "count": 30, "priority": 2,
             "topics": ["Mechanics & Kinematics", "Thermodynamics & Heat", "Electrostatics & Current Electricity",
                        "Magnetism & EMI", "Optics & Wave Optics", "Modern Physics & Nuclear", "Waves & Oscillations",
                        "Gravitation", "Fluid Mechanics", "Semiconductors"],
             "forbidden": "Do NOT generate Reasoning, Number Series, English Grammar, GK, or any non-Physics question"},
            {"name": "Chemistry", "count": 30, "priority": 2,
             "topics": ["Organic Chemistry Reactions", "Periodic Table & Chemical Bonding", "Thermochemistry & Equilibrium",
                        "Electrochemistry", "Coordination Compounds", "Polymers & Biomolecules", "p-Block & d-Block Elements",
                        "Solutions & Colligative Properties", "Chemical Kinetics", "Surface Chemistry"],
             "forbidden": "Do NOT generate Reasoning, English, GK, or any non-Chemistry question"},
            {"name": "Mathematics", "count": 30, "priority": 1,
             "topics": ["Calculus (Limits, Derivatives, Integrals)", "Algebra (Quadratic, Complex Numbers, Matrices)",
                        "Coordinate Geometry (Circles, Conics, Lines)", "Trigonometry", "Probability & Statistics",
                        "Vectors & 3D Geometry", "Sequences & Series", "Differential Equations", "Permutation & Combination",
                        "Sets & Relations"],
             "forbidden": "Do NOT generate Reasoning, Number Series puzzles, English, GK, or any non-Mathematics question"}
        ]
    },
    "JEE Advanced": {
        "category": "Engineering",
        "total_questions": 54,
        "duration": 180,
        "positive": 4, "negative": -1,
        "subjects": [
            {"name": "Physics", "count": 18, "priority": 2,
             "topics": ["Advanced Mechanics", "Electromagnetic Induction", "Thermodynamics", "Optics", "Modern Physics",
                        "Rotational Dynamics", "Wave Motion", "Electrostatics"],
             "forbidden": "Only JEE Advanced level Physics. No Reasoning, No English, No GK"},
            {"name": "Chemistry", "count": 18, "priority": 2,
             "topics": ["Organic Reaction Mechanisms", "Inorganic Chemistry", "Physical Chemistry Numericals",
                        "Qualitative Analysis", "Coordination Chemistry", "Electrochemistry"],
             "forbidden": "Only JEE Advanced level Chemistry. No Reasoning, No English, No GK"},
            {"name": "Mathematics", "count": 18, "priority": 1,
             "topics": ["Advanced Calculus", "Linear Algebra & Matrices", "Complex Numbers", "Probability",
                        "Differential Equations", "Conic Sections", "Vector Algebra"],
             "forbidden": "Only JEE Advanced level Mathematics. No Reasoning, No English, No GK"}
        ]
    },
    "GATE CS/IT": {
        "category": "Engineering",
        "total_questions": 65,
        "duration": 180,
        "positive": 2, "negative": -0.67,
        "subjects": [
            {"name": "Engineering Mathematics", "count": 13, "priority": 1,
             "topics": ["Linear Algebra", "Probability & Statistics", "Calculus", "Discrete Mathematics", "Graph Theory"],
             "forbidden": "Only GATE CS level Math. No GK, No English"},
            {"name": "Data Structures & Algorithms", "count": 12, "priority": 1,
             "topics": ["Arrays & Linked Lists", "Trees & BST", "Graph Algorithms", "Sorting & Searching",
                        "Dynamic Programming", "Hashing", "Time Complexity Analysis"],
             "forbidden": "Only DSA for GATE CS. No GK, No English"},
            {"name": "Operating Systems", "count": 10, "priority": 2,
             "topics": ["Process Scheduling", "Deadlock", "Memory Management", "Virtual Memory", "File Systems", "Threads"],
             "forbidden": "Only OS for GATE CS"},
            {"name": "DBMS", "count": 10, "priority": 2,
             "topics": ["SQL Queries", "Normalization", "Transactions & Concurrency", "ER Model", "Relational Algebra"],
             "forbidden": "Only DBMS for GATE CS"},
            {"name": "Computer Networks", "count": 10, "priority": 3,
             "topics": ["TCP/IP & OSI Model", "Subnetting", "Routing Algorithms", "HTTP/DNS/DHCP", "Flow & Error Control"],
             "forbidden": "Only CN for GATE CS"},
            {"name": "Theory of Computation", "count": 10, "priority": 3,
             "topics": ["Finite Automata (DFA/NFA)", "Context Free Grammar", "Turing Machine", "Regular Expressions",
                        "Decidability"],
             "forbidden": "Only TOC for GATE CS"}
        ]
    },

    # ——— MEDICAL ———
    "NEET UG": {
        "category": "Medical",
        "total_questions": 180,
        "duration": 200,
        "positive": 4, "negative": -1,
        "subjects": [
            {"name": "Physics", "count": 45, "priority": 2,
             "topics": ["Mechanics", "Thermodynamics", "Electrodynamics", "Optics", "Modern Physics",
                        "Magnetic Effects of Current", "Electromagnetic Waves", "Semiconductors", "Waves & Sound",
                        "Gravitation"],
             "forbidden": "NEET Physics from Class 11/12 NCERT only. No Reasoning, No English"},
            {"name": "Chemistry", "count": 45, "priority": 2,
             "topics": ["Organic Chemistry", "Inorganic Chemistry", "Physical Chemistry", "Biomolecules",
                        "Environmental Chemistry", "Coordination Compounds", "Chemical Bonding", "Electrochemistry"],
             "forbidden": "NEET Chemistry from Class 11/12 NCERT only. No Reasoning, No English"},
            {"name": "Botany", "count": 45, "priority": 1,
             "topics": ["Plant Morphology & Anatomy", "Cell Biology", "Genetics & Evolution", "Plant Physiology",
                        "Ecology & Environment", "Plant Kingdom Classification", "Reproduction in Plants",
                        "Biotechnology Principles"],
             "forbidden": "NEET Botany only. No Reasoning, No Physics, No Chemistry mixing"},
            {"name": "Zoology", "count": 45, "priority": 1,
             "topics": ["Human Physiology", "Animal Kingdom Classification", "Reproduction & Development",
                        "Genetics & Molecular Biology", "Evolution", "Human Health & Disease", "Animal Husbandry",
                        "Microbes in Human Welfare"],
             "forbidden": "NEET Zoology only. No Reasoning, No Physics, No Chemistry mixing"}
        ]
    },

    # ——— SSC ———
    "SSC CGL Tier-1": {
        "category": "SSC",
        "total_questions": 100,
        "duration": 60,
        "positive": 2, "negative": -0.5,
        "subjects": [
            {"name": "General Awareness", "count": 25, "priority": 3,
             "topics": ["Indian History", "Indian Polity", "Geography", "Economics", "General Science",
                        "Current Affairs", "Awards & Honours", "Important Dates"],
             "forbidden": "Only SSC CGL level GK. No advanced science, No English grammar here"},
            {"name": "General Intelligence & Reasoning", "count": 25, "priority": 1,
             "topics": ["Analogy", "Classification", "Series (Number/Alphabet/Figure)", "Coding-Decoding",
                        "Blood Relations", "Direction Sense", "Syllogism", "Mirror/Water Image",
                        "Paper Folding & Cutting", "Venn Diagram"],
             "forbidden": "Only SSC CGL Reasoning. No Mathematics calculation, No English"},
            {"name": "Quantitative Aptitude", "count": 25, "priority": 1,
             "topics": ["Percentage", "Profit & Loss", "SI & CI", "Ratio & Proportion", "Time & Work",
                        "Time Speed Distance", "Average", "Number System", "Geometry & Mensuration",
                        "Trigonometry", "Data Interpretation", "Algebra"],
             "forbidden": "Only SSC CGL Math. No Reasoning puzzles, No English"},
            {"name": "English Comprehension", "count": 25, "priority": 2,
             "topics": ["Synonyms & Antonyms", "One Word Substitution", "Idioms & Phrases", "Spelling Correction",
                        "Sentence Improvement", "Active-Passive Voice", "Direct-Indirect Speech",
                        "Fill in the Blanks", "Cloze Test", "Error Spotting"],
             "forbidden": "Only SSC CGL English. No Hindi, No Math, No Reasoning"}
        ]
    },
    "SSC CHSL Tier-1": {
        "category": "SSC",
        "total_questions": 100,
        "duration": 60,
        "positive": 2, "negative": -0.5,
        "subjects": [
            {"name": "General Awareness", "count": 25, "priority": 3,
             "topics": ["Indian History", "Polity", "Geography", "Science", "Current Affairs", "Economics"],
             "forbidden": "Only SSC CHSL GK"},
            {"name": "General Intelligence", "count": 25, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Blood Relations",
                        "Syllogism", "Mirror Image", "Paper Cutting", "Venn Diagram", "Dice"],
             "forbidden": "Only SSC CHSL Reasoning"},
            {"name": "Quantitative Aptitude", "count": 25, "priority": 1,
             "topics": ["Number System", "Percentage", "Ratio", "Average", "SI/CI", "Profit Loss",
                        "Time Work", "Geometry", "Trigonometry", "Statistics", "Mensuration"],
             "forbidden": "Only SSC CHSL Math"},
            {"name": "English Language", "count": 25, "priority": 2,
             "topics": ["Synonyms", "Antonyms", "Fill in Blanks", "Error Detection", "Sentence Improvement",
                        "Idioms", "One Word Substitution", "Spelling", "Cloze Test"],
             "forbidden": "Only SSC CHSL English"}
        ]
    },
    "SSC GD Constable": {
        "category": "SSC",
        "total_questions": 80,
        "duration": 60,
        "positive": 2, "negative": -0.5,
        "subjects": [
            {"name": "General Intelligence & Reasoning", "count": 20, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Direction",
                        "Blood Relation", "Syllogism", "Mirror Image", "Counting Figures"],
             "forbidden": "Only SSC GD level Reasoning"},
            {"name": "General Knowledge & Awareness", "count": 20, "priority": 3,
             "topics": ["Indian History", "Geography", "Polity", "Economics", "General Science",
                        "Current Affairs", "Sports", "Important Days"],
             "forbidden": "Only SSC GD level GK"},
            {"name": "Elementary Mathematics", "count": 20, "priority": 1,
             "topics": ["Number System", "Percentage", "Ratio & Proportion", "Average", "Profit & Loss",
                        "Time & Work", "Time Speed Distance", "SI & CI", "Mensuration", "Geometry Basics"],
             "forbidden": "Only basic level Math for SSC GD"},
            {"name": "English / Hindi Language", "count": 20, "priority": 2,
             "topics": ["Fill in the Blanks", "Error Detection", "Synonyms/Antonyms", "Sentence Correction",
                        "One Word Substitution", "Idioms"],
             "forbidden": "Only SSC GD level Language"}
        ]
    },
    "SSC MTS": {
        "category": "SSC",
        "total_questions": 75,
        "duration": 90,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "Numerical Aptitude", "count": 25, "priority": 1,
             "topics": ["Number System", "Whole Numbers", "Decimals", "Fractions", "Percentage",
                        "Ratio & Proportion", "Average", "Profit Loss", "SI", "Time Work Distance"],
             "forbidden": "Only SSC MTS basic Math"},
            {"name": "General Intelligence & Reasoning", "count": 25, "priority": 1,
             "topics": ["Analogy", "Similarities", "Classification", "Spatial Visualization",
                        "Coding-Decoding", "Pattern Completion", "Series", "Embedded Figures"],
             "forbidden": "Only SSC MTS level Reasoning"},
            {"name": "General Awareness", "count": 25, "priority": 3,
             "topics": ["Current Affairs", "Indian History", "Geography", "Culture", "General Polity",
                        "Constitution", "Science", "Sports", "Important Dates"],
             "forbidden": "Only SSC MTS level GK"}
        ]
    },

    # ——— BANKING ———
    "IBPS PO Prelims": {
        "category": "Banking",
        "total_questions": 100,
        "duration": 60,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "English Language", "count": 30, "priority": 2,
             "topics": ["Reading Comprehension", "Cloze Test", "Error Spotting", "Fill in Blanks",
                        "Sentence Rearrangement", "Para Jumbles"],
             "forbidden": "Only Banking level English"},
            {"name": "Quantitative Aptitude", "count": 35, "priority": 1,
             "topics": ["Simplification", "Number Series", "Data Interpretation", "Percentage",
                        "Ratio & Proportion", "SI & CI", "Time & Work", "Profit Loss",
                        "Average", "Quadratic Equations"],
             "forbidden": "Only Banking level Math"},
            {"name": "Reasoning Ability", "count": 35, "priority": 1,
             "topics": ["Seating Arrangement (Linear/Circular)", "Puzzles", "Syllogism", "Inequality",
                        "Coding-Decoding", "Blood Relations", "Direction Sense", "Order & Ranking"],
             "forbidden": "Only Banking level Reasoning"}
        ]
    },
    "SBI PO Prelims": {
        "category": "Banking",
        "total_questions": 100,
        "duration": 60,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "English Language", "count": 30, "priority": 2,
             "topics": ["Reading Comprehension", "Cloze Test", "Error Spotting", "Para Jumbles",
                        "Fill in Blanks", "Sentence Correction"],
             "forbidden": "Only SBI PO English"},
            {"name": "Quantitative Aptitude", "count": 35, "priority": 1,
             "topics": ["Data Interpretation", "Number Series", "Quadratic Equations", "Simplification",
                        "Percentage", "Profit Loss", "SI CI", "Time Work", "Average", "Ratio"],
             "forbidden": "Only SBI PO Math"},
            {"name": "Reasoning Ability", "count": 35, "priority": 1,
             "topics": ["Puzzles & Seating Arrangement", "Syllogism", "Inequality", "Coding-Decoding",
                        "Blood Relation", "Direction", "Order Ranking"],
             "forbidden": "Only SBI PO Reasoning"}
        ]
    },
    "IBPS Clerk Prelims": {
        "category": "Banking",
        "total_questions": 100,
        "duration": 60,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "English Language", "count": 30, "priority": 2,
             "topics": ["Reading Comprehension", "Cloze Test", "Fill in Blanks", "Error Spotting",
                        "Phrase Replacement"],
             "forbidden": "Only IBPS Clerk English"},
            {"name": "Numerical Ability", "count": 35, "priority": 1,
             "topics": ["Number Series", "Simplification", "Percentage", "Average", "Ratio",
                        "Time Work Distance", "SI CI", "Profit Loss", "Data Interpretation"],
             "forbidden": "Only IBPS Clerk Math"},
            {"name": "Reasoning Ability", "count": 35, "priority": 1,
             "topics": ["Puzzles", "Seating Arrangement", "Syllogism", "Inequality", "Coding-Decoding",
                        "Alphabetical Series", "Blood Relation", "Direction"],
             "forbidden": "Only IBPS Clerk Reasoning"}
        ]
    },

    # ——— CIVIL SERVICES ———
    "UPSC CSE Prelims GS-1": {
        "category": "Civil Services",
        "total_questions": 100,
        "duration": 120,
        "positive": 2, "negative": -0.67,
        "subjects": [
            {"name": "Indian History & Culture", "count": 18, "priority": 2,
             "topics": ["Ancient India", "Medieval India", "Modern India & Freedom Struggle", "Art & Culture",
                        "Indian Heritage"],
             "forbidden": "Only UPSC level History. No Science, No Math"},
            {"name": "Indian Polity & Governance", "count": 17, "priority": 2,
             "topics": ["Constitution", "Fundamental Rights & Duties", "Parliament & State Legislatures",
                        "Judiciary", "Panchayati Raj", "Constitutional Bodies", "Amendments"],
             "forbidden": "Only UPSC level Polity"},
            {"name": "Geography", "count": 17, "priority": 3,
             "topics": ["Physical Geography", "Indian Geography", "World Geography", "Climatology",
                        "Oceanography", "Mapping"],
             "forbidden": "Only UPSC level Geography"},
            {"name": "Indian Economy", "count": 16, "priority": 3,
             "topics": ["Planning & Budget", "Banking & Finance", "Taxation", "Agriculture", "Industry",
                        "International Trade", "Economic Reforms", "Poverty & Unemployment"],
             "forbidden": "Only UPSC level Economy"},
            {"name": "Environment & Ecology", "count": 16, "priority": 3,
             "topics": ["Biodiversity", "Climate Change", "Environmental Laws", "Protected Areas",
                        "Pollution", "Sustainable Development", "International Agreements"],
             "forbidden": "Only UPSC level Environment"},
            {"name": "General Science & Technology", "count": 16, "priority": 3,
             "topics": ["Physics Basics", "Chemistry Basics", "Biology Basics", "Space & Defence Technology",
                        "IT & Computers", "Health & Medicine", "Biotechnology"],
             "forbidden": "Only UPSC level Science & Tech"}
        ]
    },
    "UPSC CSAT (Paper 2)": {
        "category": "Civil Services",
        "total_questions": 80,
        "duration": 120,
        "positive": 2.5, "negative": -0.83,
        "subjects": [
            {"name": "Comprehension", "count": 20, "priority": 2,
             "topics": ["Passage Based Questions", "Inference Based", "Author's Tone", "Main Idea",
                        "Vocabulary in Context"],
             "forbidden": "Only CSAT Comprehension"},
            {"name": "Logical Reasoning & Analytical Ability", "count": 20, "priority": 1,
             "topics": ["Logical Deduction", "Statement-Assumption", "Statement-Conclusion",
                        "Cause & Effect", "Strength of Arguments", "Course of Action"],
             "forbidden": "Only CSAT Reasoning"},
            {"name": "Basic Numeracy", "count": 20, "priority": 1,
             "topics": ["Number System", "Percentage", "Ratio", "Average", "Time Work Distance",
                        "Profit Loss", "SI CI", "Algebra Basics"],
             "forbidden": "Only CSAT Numeracy. Class 10 level"},
            {"name": "Data Interpretation", "count": 20, "priority": 1,
             "topics": ["Bar Graph", "Pie Chart", "Line Graph", "Table Based", "Mixed DI"],
             "forbidden": "Only CSAT DI"}
        ]
    },

    # ——— DEFENCE ———
    "NDA": {
        "category": "Defence",
        "total_questions": 150,
        "duration": 150,
        "positive": 2.5, "negative": -0.83,
        "subjects": [
            {"name": "Mathematics", "count": 60, "priority": 1,
             "topics": ["Algebra", "Trigonometry", "Calculus", "Matrices & Determinants", "Analytical Geometry",
                        "Statistics & Probability", "Vectors"],
             "forbidden": "Only NDA level Math. No GK, No English"},
            {"name": "English", "count": 30, "priority": 2,
             "topics": ["Grammar", "Vocabulary", "Comprehension", "Sentence Correction", "Synonyms/Antonyms",
                        "Idioms & Phrases", "Fill in Blanks"],
             "forbidden": "Only NDA English. No Math, No GK"},
            {"name": "General Knowledge", "count": 60, "priority": 3,
             "topics": ["Physics", "Chemistry", "Biology", "Indian History", "Geography", "Current Events",
                        "Defence & Military Knowledge"],
             "forbidden": "Only NDA GAT GK. No English Grammar, No Math"}
        ]
    },
    "CDS": {
        "category": "Defence",
        "total_questions": 120,
        "duration": 120,
        "positive": 1, "negative": -0.33,
        "subjects": [
            {"name": "English", "count": 40, "priority": 2,
             "topics": ["Spotting Errors", "Sentence Arrangement", "Synonyms/Antonyms", "Comprehension",
                        "Fill in Blanks", "Idioms", "Ordering of Sentences"],
             "forbidden": "Only CDS English"},
            {"name": "General Knowledge", "count": 40, "priority": 3,
             "topics": ["History", "Geography", "Polity", "Economics", "Physics", "Chemistry", "Biology",
                        "Current Affairs", "Defence"],
             "forbidden": "Only CDS GK"},
            {"name": "Elementary Mathematics", "count": 40, "priority": 1,
             "topics": ["Number System", "HCF & LCM", "Percentage", "SI & CI", "Profit Loss", "Ratio",
                        "Time Work Distance", "Algebra", "Geometry", "Trigonometry", "Mensuration", "Statistics"],
             "forbidden": "Only CDS Math"}
        ]
    },
    "AFCAT": {
        "category": "Defence",
        "total_questions": 100,
        "duration": 120,
        "positive": 3, "negative": -1,
        "subjects": [
            {"name": "Verbal Ability in English", "count": 30, "priority": 2,
             "topics": ["Comprehension", "Error Detection", "Sentence Completion", "Synonyms/Antonyms",
                        "Idioms", "Analogies"],
             "forbidden": "Only AFCAT English"},
            {"name": "Numerical Ability", "count": 20, "priority": 1,
             "topics": ["Decimal & Fraction", "Ratio & Proportion", "Percentage", "Average", "SI & CI",
                        "Profit Loss", "Time Work Distance"],
             "forbidden": "Only AFCAT Math"},
            {"name": "Reasoning & Military Aptitude", "count": 25, "priority": 1,
             "topics": ["Verbal Reasoning", "Non-Verbal Reasoning", "Spatial Ability", "Analogy",
                        "Series", "Coding-Decoding", "Venn Diagram"],
             "forbidden": "Only AFCAT Reasoning"},
            {"name": "General Awareness", "count": 25, "priority": 3,
             "topics": ["History", "Geography", "Polity", "Sports", "Art & Culture", "Current Affairs",
                        "Defence Knowledge", "Awards"],
             "forbidden": "Only AFCAT GK"}
        ]
    },

    # ——— RAILWAY ———
    "RRB NTPC": {
        "category": "Railway",
        "total_questions": 100,
        "duration": 90,
        "positive": 1, "negative": -0.33,
        "subjects": [
            {"name": "General Awareness", "count": 40, "priority": 3,
             "topics": ["Indian History", "Geography", "Polity", "Economy", "Science", "Current Affairs",
                        "Sports", "Computer Basics", "Awards"],
             "forbidden": "Only RRB NTPC GK"},
            {"name": "Mathematics", "count": 30, "priority": 1,
             "topics": ["Number System", "Percentage", "Ratio", "Time Work Distance", "SI CI",
                        "Profit Loss", "Mensuration", "Algebra", "Geometry", "Trigonometry", "Statistics"],
             "forbidden": "Only RRB NTPC Math"},
            {"name": "General Intelligence & Reasoning", "count": 30, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Syllogism",
                        "Blood Relations", "Direction", "Venn Diagram", "Mathematical Operations",
                        "Statement Conclusion"],
             "forbidden": "Only RRB NTPC Reasoning"}
        ]
    },
    "RRB Group D": {
        "category": "Railway",
        "total_questions": 100,
        "duration": 90,
        "positive": 1, "negative": -0.33,
        "subjects": [
            {"name": "General Science", "count": 25, "priority": 2,
             "topics": ["Physics (Mechanics, Heat, Light, Sound)", "Chemistry (Elements, Compounds, Reactions)",
                        "Biology (Human Body, Diseases, Nutrition, Plants)"],
             "forbidden": "Only RRB Group D Science"},
            {"name": "Mathematics", "count": 25, "priority": 1,
             "topics": ["Number System", "BODMAS", "Percentage", "Ratio", "Average", "Time & Work",
                        "Time Speed Distance", "SI CI", "Geometry", "Mensuration"],
             "forbidden": "Only RRB Group D Math"},
            {"name": "General Intelligence & Reasoning", "count": 30, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Syllogism",
                        "Venn Diagram", "Blood Relation", "Direction", "Calendar", "Clock"],
             "forbidden": "Only RRB Group D Reasoning"},
            {"name": "General Awareness & Current Affairs", "count": 20, "priority": 3,
             "topics": ["Current Affairs", "Indian History", "Geography", "Polity", "Economy",
                        "Sports", "Awards", "Important Days"],
             "forbidden": "Only RRB Group D GK"}
        ]
    },

    # ——— TEACHING ———
    "CTET Paper-1 (Class 1-5)": {
        "category": "Teaching",
        "total_questions": 150,
        "duration": 150,
        "positive": 1, "negative": 0,
        "subjects": [
            {"name": "Child Development & Pedagogy", "count": 30, "priority": 2,
             "topics": ["Growth & Development", "Piaget's Theory", "Vygotsky", "Kohlberg", "Learning & Motivation",
                        "Inclusive Education", "Assessment & Evaluation", "NCF 2005", "Teaching Methodologies"],
             "forbidden": "Only CTET CDP. No Math, No Science, No Language"},
            {"name": "Language 1 (English)", "count": 30, "priority": 3,
             "topics": ["Comprehension (Prose)", "Comprehension (Poetry)", "Pedagogy of Language Development",
                        "Learning & Acquisition", "Teaching Methods"],
             "forbidden": "Only CTET Language 1. No Math, No Science"},
            {"name": "Language 2 (Hindi)", "count": 30, "priority": 3,
             "topics": ["Comprehension Passage", "Grammar (Hindi)", "Language Pedagogy",
                        "Teaching Hindi to Diverse Learners"],
             "forbidden": "Only CTET Language 2. No Math, No Science"},
            {"name": "Mathematics", "count": 30, "priority": 1,
             "topics": ["Number System", "Geometry", "Shapes & Spatial Understanding", "Measurement",
                        "Data Handling", "Patterns", "Pedagogy of Mathematics"],
             "forbidden": "Only CTET Primary Math. No Reasoning, No Science"},
            {"name": "Environmental Studies", "count": 30, "priority": 2,
             "topics": ["Family & Friends", "Food & Shelter", "Water", "Travel", "Things We Make & Do",
                        "Plants & Animals", "EVS Pedagogy", "Teaching Strategies"],
             "forbidden": "Only CTET EVS. No Math, No Language"}
        ]
    },
    "UGC NET Paper-1": {
        "category": "Teaching",
        "total_questions": 50,
        "duration": 60,
        "positive": 2, "negative": 0,
        "subjects": [
            {"name": "Teaching Aptitude", "count": 10, "priority": 2,
             "topics": ["Teaching Methods", "Classroom Management", "Evaluation Systems",
                        "Characteristics of Good Teaching", "Learner Characteristics"],
             "forbidden": "Only UGC NET Teaching Aptitude"},
            {"name": "Research Aptitude", "count": 10, "priority": 2,
             "topics": ["Research Methodology", "Types of Research", "Sampling", "Hypothesis Testing",
                        "Ethics in Research", "Thesis Writing"],
             "forbidden": "Only UGC NET Research Aptitude"},
            {"name": "Higher Education", "count": 8, "priority": 3,
             "topics": ["UGC", "NAAC", "NIRF", "NEP 2020", "Distance Education", "Open Universities",
                        "Deemed Universities"],
             "forbidden": "Only UGC NET Higher Education"},
            {"name": "ICT & People & Environment", "count": 7, "priority": 3,
             "topics": ["Computer Basics", "Internet", "E-Learning", "Digital Library",
                        "Environmental Issues", "Pollution", "Natural Disasters"],
             "forbidden": "Only UGC NET ICT & Environment"},
            {"name": "Logical Reasoning", "count": 7, "priority": 1,
             "topics": ["Deductive Reasoning", "Inductive Reasoning", "Analogy", "Classification",
                        "Venn Diagram", "Number Series", "Statement-Argument"],
             "forbidden": "Only UGC NET Logical Reasoning"},
            {"name": "Data Interpretation", "count": 8, "priority": 1,
             "topics": ["Tabular DI", "Bar Graph", "Pie Chart", "Line Graph", "Mixed DI"],
             "forbidden": "Only UGC NET DI"}
        ]
    },

    # ——— LAW & MANAGEMENT ———
    "CLAT": {
        "category": "Law",
        "total_questions": 120,
        "duration": 120,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "English Language", "count": 22, "priority": 2,
             "topics": ["Reading Comprehension", "Vocabulary", "Grammar", "Critical Reasoning Passages"],
             "forbidden": "Only CLAT English"},
            {"name": "Current Affairs & GK", "count": 28, "priority": 3,
             "topics": ["National Events", "International Events", "Legal News", "Art & Culture",
                        "Sports", "Awards", "Government Schemes"],
             "forbidden": "Only CLAT Current Affairs"},
            {"name": "Legal Reasoning", "count": 28, "priority": 1,
             "topics": ["Legal Principles & Facts", "Indian Penal Code Basics", "Constitution Basics",
                        "Legal Maxims", "Contract Law Basics", "Tort Law Basics"],
             "forbidden": "Only CLAT Legal Reasoning"},
            {"name": "Logical Reasoning", "count": 22, "priority": 1,
             "topics": ["Statement Assumption", "Statement Conclusion", "Strengthening/Weakening Arguments",
                        "Analogy", "Cause & Effect", "Critical Reasoning"],
             "forbidden": "Only CLAT Logical Reasoning"},
            {"name": "Quantitative Techniques", "count": 20, "priority": 1,
             "topics": ["Percentage", "Ratio", "Profit Loss", "Time Work", "Average", "Data Interpretation",
                        "Algebra Basics"],
             "forbidden": "Only CLAT Math"}
        ]
    },
    "CAT": {
        "category": "Management",
        "total_questions": 66,
        "duration": 120,
        "positive": 3, "negative": -1,
        "subjects": [
            {"name": "VARC (Verbal Ability & Reading Comprehension)", "count": 24, "priority": 2,
             "topics": ["Reading Comprehension Passages", "Para Jumbles", "Para Summary",
                        "Odd One Out", "Sentence Completion", "Critical Reasoning"],
             "forbidden": "Only CAT VARC. No Math, No DI"},
            {"name": "DILR (Data Interpretation & Logical Reasoning)", "count": 20, "priority": 1,
             "topics": ["Tables & Charts", "Bar Graph DI", "Caselets", "Seating Arrangement",
                        "Puzzles", "Logical Games", "Binary Logic"],
             "forbidden": "Only CAT DILR. No VARC, No Quant"},
            {"name": "Quantitative Ability", "count": 22, "priority": 1,
             "topics": ["Arithmetic (Percentage, Ratio, Time Work)", "Algebra", "Number System",
                        "Geometry & Mensuration", "Modern Math (P&C, Probability)", "Logarithms"],
             "forbidden": "Only CAT QA. No VARC, No Reasoning puzzles"}
        ]
    },

    # ——— STATE POLICE ———
    "UP Police SI": {
        "category": "State Police",
        "total_questions": 160,
        "duration": 120,
        "positive": 2.5, "negative": 0,
        "subjects": [
            {"name": "General Hindi", "count": 40, "priority": 2,
             "topics": ["हिंदी व्याकरण", "विलोम शब्द", "पर्यायवाची", "मुहावरे-लोकोक्तियाँ",
                        "वाक्य शुद्धि", "रिक्त स्थान", "अनेक शब्दों के लिए एक शब्द", "संधि-समास"],
             "forbidden": "Only UP Police SI Hindi"},
            {"name": "General Knowledge & Law", "count": 40, "priority": 3,
             "topics": ["Indian History", "Geography", "Indian Polity", "Economy", "General Science",
                        "UP Specific GK", "Indian Penal Code Basics", "CrPC Basics", "Current Affairs"],
             "forbidden": "Only UP Police SI GK & Law"},
            {"name": "Numerical & Mental Ability", "count": 40, "priority": 1,
             "topics": ["Number System", "Percentage", "Profit Loss", "Ratio", "Average",
                        "Time Work Distance", "SI CI", "Mensuration", "Statistics", "Algebra"],
             "forbidden": "Only UP Police SI Math"},
            {"name": "Mental Aptitude & Reasoning", "count": 40, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Blood Relation",
                        "Direction Sense", "Syllogism", "Venn Diagram", "Mirror Image"],
             "forbidden": "Only UP Police SI Reasoning"}
        ]
    },
    "UP Police Constable": {
        "category": "State Police",
        "total_questions": 150,
        "duration": 120,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "General Hindi", "count": 37, "priority": 2,
             "topics": ["हिंदी व्याकरण", "विलोम", "पर्यायवाची", "मुहावरे", "वाक्य शुद्धि",
                        "रिक्त स्थान पूर्ति"],
             "forbidden": "Only UP Police Constable Hindi"},
            {"name": "General Knowledge", "count": 38, "priority": 3,
             "topics": ["Indian History", "Geography", "Polity", "Science", "Current Affairs",
                        "UP Specific GK", "Sports", "Awards"],
             "forbidden": "Only UP Police Constable GK"},
            {"name": "Numerical Ability", "count": 38, "priority": 1,
             "topics": ["Number System", "Percentage", "Ratio", "Average", "Profit Loss",
                        "Time Work", "Mensuration", "Tables & Graphs"],
             "forbidden": "Only UP Police Constable Math"},
            {"name": "Mental Ability & Reasoning", "count": 37, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Direction",
                        "Blood Relation", "Syllogism", "Non-Verbal Reasoning"],
             "forbidden": "Only UP Police Constable Reasoning"}
        ]
    },

    # ——— STATE EXAMS ———
    "UPSSSC PET": {
        "category": "State Exams (UP)",
        "total_questions": 100,
        "duration": 120,
        "positive": 1, "negative": -0.25,
        "subjects": [
            {"name": "Indian History", "count": 10, "priority": 2,
             "topics": ["Ancient India (Indus Valley, Vedic Age, Maurya, Gupta)", "Medieval India (Sultanate, Mughal)",
                        "Modern India (British Rule, 1857 Revolt)"],
             "forbidden": "Only UPSSSC PET History. Class 10-12 level"},
            {"name": "Indian National Movement", "count": 5, "priority": 2,
             "topics": ["Freedom Struggle Phases", "Important Movements (NCM, CDM, QI)",
                        "Important Leaders & Their Contributions", "Important Dates & Events"],
             "forbidden": "Only UPSSSC PET National Movement"},
            {"name": "Geography", "count": 5, "priority": 3,
             "topics": ["Indian Physical Geography", "Rivers & Mountains", "Climate", "Soil Types",
                        "Natural Vegetation", "UP Geography"],
             "forbidden": "Only UPSSSC PET Geography"},
            {"name": "Indian Economy", "count": 5, "priority": 3,
             "topics": ["Indian Budget Basics", "Five Year Plans", "GDP/GNP", "Agriculture",
                        "Banking Basics", "Poverty & Unemployment", "Government Schemes"],
             "forbidden": "Only UPSSSC PET Economy"},
            {"name": "Indian Constitution & Public Administration", "count": 5, "priority": 2,
             "topics": ["Preamble", "Fundamental Rights", "DPSPs", "President/PM/Governor/CM",
                        "Parliament", "Judiciary", "Constitutional Amendments"],
             "forbidden": "Only UPSSSC PET Constitution"},
            {"name": "General Science", "count": 5, "priority": 3,
             "topics": ["Physics Basics (Force, Energy, Light, Sound)", "Chemistry Basics (Elements, Acids, Bases)",
                        "Biology Basics (Human Body, Diseases, Nutrition)"],
             "forbidden": "Only UPSSSC PET General Science. Basic level"},
            {"name": "General Hindi", "count": 15, "priority": 2,
             "topics": ["संधि", "समास", "विलोम शब्द", "पर्यायवाची शब्द", "मुहावरे और लोकोक्तियाँ",
                        "वाक्य शुद्धि", "रिक्त स्थान पूर्ति", "अनेक शब्दों के लिए एक शब्द"],
             "forbidden": "Only UPSSSC PET Hindi Grammar"},
            {"name": "Unseen Passage (Hindi)", "count": 5, "priority": 3,
             "topics": ["गद्यांश पर आधारित प्रश्न — मुख्य विचार, शीर्षक, शब्दार्थ, अनुमान"],
             "forbidden": "Only UPSSSC PET Hindi Passage Comprehension"},
            {"name": "Elementary Arithmetic", "count": 20, "priority": 1,
             "topics": ["Number System", "Percentage", "Profit & Loss", "Discount", "SI & CI",
                        "Ratio & Proportion", "Average", "Time & Work", "Time Speed Distance",
                        "Mensuration", "Tables & Graphs"],
             "forbidden": "Only UPSSSC PET basic Math. Class 10 level"},
            {"name": "General Knowledge / Current Affairs", "count": 10, "priority": 3,
             "topics": ["Current Events (National & International)", "Sports", "Awards & Honours",
                        "Important Days", "Books & Authors", "UP Specific Current Affairs"],
             "forbidden": "Only UPSSSC PET GK & Current Affairs"},
            {"name": "General Intelligence & Reasoning", "count": 5, "priority": 1,
             "topics": ["Analogy", "Classification", "Series", "Coding-Decoding", "Direction Sense",
                        "Blood Relation", "Venn Diagram"],
             "forbidden": "Only UPSSSC PET Reasoning"},
            {"name": "Data Interpretation & Graph Analysis", "count": 5, "priority": 1,
             "topics": ["Table Based DI", "Bar Graph", "Pie Chart", "Line Graph", "Simple Data Analysis"],
             "forbidden": "Only UPSSSC PET DI & Graphs"},
            {"name": "Rural Development & Panchayati Raj", "count": 5, "priority": 3,
             "topics": ["73rd & 74th Constitutional Amendment", "Three-Tier Panchayati Raj System",
                        "Gram Sabha & Gram Panchayat", "Rural Development Schemes",
                        "MGNREGA", "UP Panchayati Raj System"],
             "forbidden": "Only UPSSSC PET Rural Development & Panchayat"}
        ]
    }
}

# ============================================================
#  SUBJECT-WISE FALLBACK BANK
# ============================================================
FALLBACK_BANK = {
    "Physics": [
        {"question": "What is the SI unit of force?", "options": {"A": "Newton", "B": "Joule", "C": "Watt", "D": "Pascal"}, "correct": "A"},
        {"question": "Which law states F = ma?", "options": {"A": "First law", "B": "Second law", "C": "Third law", "D": "Law of Gravitation"}, "correct": "B"},
        {"question": "Speed of light in vacuum is approximately?", "options": {"A": "3×10⁸ m/s", "B": "3×10⁶ m/s", "C": "3×10¹⁰ m/s", "D": "3×10⁴ m/s"}, "correct": "A"},
    ],
    "Chemistry": [
        {"question": "What is the chemical formula of water?", "options": {"A": "H2O", "B": "CO2", "C": "NaCl", "D": "H2SO4"}, "correct": "A"},
        {"question": "Which gas is most abundant in Earth's atmosphere?", "options": {"A": "Oxygen", "B": "Nitrogen", "C": "Carbon Dioxide", "D": "Argon"}, "correct": "B"},
        {"question": "pH value of pure water is?", "options": {"A": "5", "B": "7", "C": "9", "D": "14"}, "correct": "B"},
    ],
    "Mathematics": [
        {"question": "What is the value of π (pi) approximately?", "options": {"A": "3.14", "B": "2.72", "C": "1.41", "D": "1.73"}, "correct": "A"},
        {"question": "If x + 5 = 12, what is x?", "options": {"A": "5", "B": "6", "C": "7", "D": "8"}, "correct": "C"},
        {"question": "Area of a circle with radius r is?", "options": {"A": "πr²", "B": "2πr", "C": "πr", "D": "2πr²"}, "correct": "A"},
    ],
    "Reasoning": [
        {"question": "If APPLE is coded as 50, then MANGO is coded as?", "options": {"A": "55", "B": "57", "C": "60", "D": "65"}, "correct": "B"},
        {"question": "Find the odd one out: 2, 5, 10, 17, 28, 37", "options": {"A": "28", "B": "37", "C": "17", "D": "10"}, "correct": "B"},
        {"question": "If A is brother of B, B is sister of C, how is A related to C?", "options": {"A": "Father", "B": "Brother", "C": "Uncle", "D": "Cannot be determined"}, "correct": "B"},
    ],
    "English": [
        {"question": "Choose the synonym of 'Abundant':", "options": {"A": "Scarce", "B": "Plentiful", "C": "Rare", "D": "Limited"}, "correct": "B"},
        {"question": "Which is the correct spelling?", "options": {"A": "Recieve", "B": "Receeve", "C": "Receive", "D": "Receve"}, "correct": "C"},
        {"question": "He ___ to school every day. (Fill in the blank)", "options": {"A": "go", "B": "goes", "C": "going", "D": "gone"}, "correct": "B"},
    ],
    "General Knowledge": [
        {"question": "Who is known as the Father of the Indian Constitution?", "options": {"A": "Mahatma Gandhi", "B": "Dr. B.R. Ambedkar", "C": "Jawaharlal Nehru", "D": "Sardar Patel"}, "correct": "B"},
        {"question": "Which is the largest planet in our Solar System?", "options": {"A": "Saturn", "B": "Jupiter", "C": "Uranus", "D": "Neptune"}, "correct": "B"},
        {"question": "What is the capital of India?", "options": {"A": "Mumbai", "B": "Kolkata", "C": "New Delhi", "D": "Chennai"}, "correct": "C"},
    ],
    "General Science": [
        {"question": "Which vitamin is produced by sunlight on skin?", "options": {"A": "Vitamin A", "B": "Vitamin B", "C": "Vitamin C", "D": "Vitamin D"}, "correct": "D"},
        {"question": "Which organ purifies blood in the human body?", "options": {"A": "Heart", "B": "Liver", "C": "Kidney", "D": "Lungs"}, "correct": "C"},
    ],
    "Botany": [
        {"question": "Photosynthesis occurs in which cell organelle?", "options": {"A": "Mitochondria", "B": "Chloroplast", "C": "Ribosome", "D": "Nucleus"}, "correct": "B"},
    ],
    "Zoology": [
        {"question": "Which is the largest organ in the human body?", "options": {"A": "Liver", "B": "Skin", "C": "Brain", "D": "Heart"}, "correct": "B"},
    ],
    "Hindi": [
        {"question": "'अभिलाषा' का पर्यायवाची शब्द क्या है?", "options": {"A": "इच्छा", "B": "निराशा", "C": "विलाप", "D": "कठिनाई"}, "correct": "A"},
        {"question": "'विनम्र' का विलोम शब्द क्या है?", "options": {"A": "सरल", "B": "उद्दण्ड", "C": "कोमल", "D": "शांत"}, "correct": "B"},
    ],
    "Legal Reasoning": [
        {"question": "Article 21 of Indian Constitution deals with?", "options": {"A": "Right to Equality", "B": "Right to Life & Liberty", "C": "Right to Freedom of Religion", "D": "Right to Education"}, "correct": "B"},
    ],
    "Current Affairs": [
        {"question": "ISRO's primary launch vehicle for heavy satellites is?", "options": {"A": "PSLV", "B": "GSLV Mk III", "C": "SLV", "D": "ASLV"}, "correct": "B"},
    ],
    "Data Interpretation": [
        {"question": "If a company's revenue was 200Cr in 2022 and 250Cr in 2023, what is the % growth?", "options": {"A": "20%", "B": "25%", "C": "30%", "D": "50%"}, "correct": "B"},
    ],
    "default": [
        {"question": "Which planet is known as the Red Planet?", "options": {"A": "Venus", "B": "Mars", "C": "Jupiter", "D": "Saturn"}, "correct": "B"},
        {"question": "Who wrote the Indian National Anthem?", "options": {"A": "Bankim Chandra", "B": "Rabindranath Tagore", "C": "Subramania Bharati", "D": "Sarojini Naidu"}, "correct": "B"},
    ]
}

# ============================================================
#  STORAGE
# ============================================================
tests_storage = {}

# ============================================================
#  HELPER: PARSE MCQ FROM OLLAMA RESPONSE
# ============================================================
def parse_mcq(raw):
    if not raw or not raw.strip():
        return None
    try:
        txt = raw.strip()
        # Remove markdown code blocks
        txt = re.sub(r'```json\s*', '', txt)
        txt = re.sub(r'```\s*', '', txt)
        # Try to find JSON object
        match = re.search(r'\{[^{}]*\}', txt, re.DOTALL)
        if match:
            txt = match.group(0)
        data = json.loads(txt)
        q = str(data.get("question", "")).strip()
        a = str(data.get("A", "")).strip()
        b = str(data.get("B", "")).strip()
        c = str(data.get("C", "")).strip()
        d = str(data.get("D", "")).strip()
        correct = str(data.get("correct", "")).strip().upper()
        if not q or not a or not b or not c or not d:
            return None
        if correct not in ("A", "B", "C", "D"):
            correct = "A"
        return {"question": q, "options": {"A": a, "B": b, "C": c, "D": d}, "correct": correct}
    except:
        return None

# ============================================================
#  HELPER: VALIDATE TRANSLATION QUALITY
# ============================================================
def validate_translation(mcq, lang):
    if lang == "hindi":
        text = mcq['question'] + ''.join(mcq['options'].values())
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        total_alpha = sum(1 for c in text if c.isalpha())
        if total_alpha == 0:
            return False
        return (hindi_chars / total_alpha) > 0.4
    elif lang == "hinglish":
        text = mcq['question'] + ''.join(mcq['options'].values())
        hindi_chars = sum(1 for c in text if '\u0900' <= c <= '\u097F')
        return hindi_chars < 5
    return True

# ============================================================
#  ASK OLLAMA — 2 STEP (English first → Translate)
# ============================================================
def ask_ollama(exam_name, subject, topic, difficulty, lang, avoid, qno, forbidden=""):
    avoid_block = ""
    if avoid:
        avoid_block = "AVOID repeating these questions:\n" + "\n".join(f"- {x[:80]}" for x in avoid[-8:]) + "\n\n"

    english_prompt = (
        f"You are an expert {exam_name} question paper setter.\n"
        f"Generate exactly 1 MCQ question.\n\n"
        f"EXAM: {exam_name}\n"
        f"SUBJECT: {subject}\n"
        f"SPECIFIC TOPIC: {topic}\n"
        f"DIFFICULTY: {difficulty}\n"
        f"QUESTION NUMBER: {qno}\n\n"
        f"{avoid_block}"
        f"CRITICAL EXAM CONSTRAINTS:\n"
        f"- This question MUST be strictly about {subject} only.\n"
        f"- {forbidden}\n"
        f"- The question must match the real {exam_name} exam pattern and difficulty.\n"
        f"- Do NOT generate questions from any other subject.\n\n"
        "STRICT RULES:\n"
        "1. Question must be crystal clear and unambiguous\n"
        "2. Exactly 4 options — all plausible, only ONE correct\n"
        "3. Match real exam difficulty\n"
        "4. No trick questions — straightforward and educational\n"
        "5. Question must be unique and different from avoided ones\n\n"
        "Reply ONLY with this JSON (no markdown, no explanation):\n"
        '{"question":"...?","A":"...","B":"...","C":"...","D":"...","correct":"A"}'
    )

    try:
        r = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL, "prompt": english_prompt, "stream": False, "format": "json",
            "options": {"temperature": 0.75, "top_p": 0.9, "num_predict": 400,
                        "seed": random.randint(1, 99999999)}
        }, timeout=OLLAMA_TIMEOUT)
        if r.status_code != 200:
            return None
        english_mcq = parse_mcq(r.json().get('response', ''))
        if not english_mcq:
            return None
        if lang == "english":
            return english_mcq
        return translate_mcq(english_mcq, lang)
    except Exception as e:
        print(f"[Ollama Error] {e}")
        return None

# ============================================================
#  TRANSLATE MCQ
# ============================================================
def translate_mcq(english_mcq, lang):
    if lang == "hindi":
        tprompt = (
            "Translate this English MCQ into pure HINDI (Devanagari script).\n"
            "RULES:\n- Simple, clear Hindi\n- All options in Hindi\n"
            "- Keep proper nouns and numbers as-is\n- Do NOT change correct answer letter\n"
            "- Keep meaning exactly same\n\n"
            f"Q: {english_mcq['question']}\n"
            f"A: {english_mcq['options']['A']}\nB: {english_mcq['options']['B']}\n"
            f"C: {english_mcq['options']['C']}\nD: {english_mcq['options']['D']}\n"
            f"CORRECT: {english_mcq['correct']}\n\n"
            "Reply ONLY JSON:\n"
            '{"question":"हिंदी...?","A":"...","B":"...","C":"...","D":"...","correct":"'
            + english_mcq['correct'] + '"}'
        )
    else:
        tprompt = (
            "Translate this MCQ into HINGLISH (Hindi words in English/Roman letters).\n"
            "Example: 'Bharat ki rajdhani kya hai?'\n"
            "RULES:\n- Natural spoken Hindi in English alphabets\n"
            "- Keep numbers and proper nouns in English\n- Same correct answer\n\n"
            f"Q: {english_mcq['question']}\n"
            f"A: {english_mcq['options']['A']}\nB: {english_mcq['options']['B']}\n"
            f"C: {english_mcq['options']['C']}\nD: {english_mcq['options']['D']}\n"
            f"CORRECT: {english_mcq['correct']}\n\n"
            "Reply ONLY JSON:\n"
            '{"question":"...?","A":"...","B":"...","C":"...","D":"...","correct":"'
            + english_mcq['correct'] + '"}'
        )
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL, "prompt": tprompt, "stream": False, "format": "json",
            "options": {"temperature": 0.3, "top_p": 0.9, "num_predict": 500}
        }, timeout=OLLAMA_TIMEOUT)
        if r.status_code == 200:
            translated = parse_mcq(r.json().get('response', ''))
            if translated:
                translated['correct'] = english_mcq['correct']
                if validate_translation(translated, lang):
                    return translated
        print(f"[Translation Failed] Falling back to English")
        return english_mcq
    except Exception as e:
        print(f"[Translation Error] {e}")
        return english_mcq

# ============================================================
#  BUILD QUESTION PLAN — EXAM SPECIFIC
# ============================================================
def build_question_plan(exam):
    plan = []
    for subj in exam['subjects']:
        for i in range(subj['count']):
            topic = subj['topics'][i % len(subj['topics'])]
            plan.append({
                "subject": subj['name'],
                "topic": topic,
                "priority": subj.get('priority', 5),
                "forbidden": subj.get('forbidden', '')
            })
    # Sort by priority (lower = generate first)
    plan.sort(key=lambda x: x['priority'])
    return plan

# ============================================================
#  GET FALLBACK BY SUBJECT
# ============================================================
def get_fallback(subject_name, used_fallbacks):
    # Try matching subject
    for key in FALLBACK_BANK:
        if key == "default":
            continue
        if key.lower() in subject_name.lower() or subject_name.lower() in key.lower():
            available = [q for q in FALLBACK_BANK[key] if q['question'] not in used_fallbacks]
            if available:
                chosen = random.choice(available)
                used_fallbacks.add(chosen['question'])
                return dict(chosen)  # Return copy

    # Broader matching
    subject_lower = subject_name.lower()
    mapping = {
        "quantitative": "Mathematics", "numerical": "Mathematics", "arithmetic": "Mathematics",
        "elementary math": "Mathematics", "math": "Mathematics",
        "general intelligence": "Reasoning", "mental": "Reasoning", "reasoning": "Reasoning",
        "logical": "Reasoning",
        "general awareness": "General Knowledge", "gk": "General Knowledge",
        "current": "Current Affairs",
        "verbal": "English", "english": "English", "comprehension": "English",
        "language": "English",
        "science": "General Science",
        "history": "General Knowledge", "polity": "General Knowledge", "geography": "General Knowledge",
        "economy": "General Knowledge", "environment": "General Science",
        "data interpretation": "Data Interpretation", "di": "Data Interpretation",
        "legal": "Legal Reasoning",
        "hindi": "Hindi",
        "botany": "Botany", "zoology": "Zoology",
        "physics": "Physics", "chemistry": "Chemistry",
        "child development": "General Knowledge", "pedagogy": "General Knowledge",
        "teaching": "General Knowledge", "research": "General Knowledge",
        "higher education": "General Knowledge", "ict": "General Knowledge",
        "rural": "General Knowledge", "panchayat": "General Knowledge",
        "os": "General Knowledge", "dbms": "General Knowledge", "network": "General Knowledge",
        "dsa": "Mathematics", "algorithm": "Mathematics", "computation": "Mathematics",
        "varc": "English", "dilr": "Reasoning",
        "military": "General Knowledge", "defence": "General Knowledge",
    }

    for keyword, bank_key in mapping.items():
        if keyword in subject_lower:
            available = [q for q in FALLBACK_BANK.get(bank_key, []) if q['question'] not in used_fallbacks]
            if available:
                chosen = random.choice(available)
                used_fallbacks.add(chosen['question'])
                return dict(chosen)

    # Last resort: default bank
    available = [q for q in FALLBACK_BANK["default"] if q['question'] not in used_fallbacks]
    if available:
        chosen = random.choice(available)
        used_fallbacks.add(chosen['question'])
        return dict(chosen)

    # Absolute last: create a simple question
    return {
        "question": f"This is a placeholder for {subject_name}. Which option is correct?",
        "options": {"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"},
        "correct": "A"
    }

# ============================================================
#  BACKGROUND GENERATOR THREAD
# ============================================================
def generate_questions_bg(test_id):
    test = tests_storage.get(test_id)
    if not test:
        return
    exam = EXAMS[test['exam_name']]
    plan = build_question_plan(exam)
    total = len(plan)
    difficulty = test['difficulty']
    lang = test['language']
    exam_name = test['exam_name']

    used_questions = set()
    used_fallbacks = set()

    for idx, item in enumerate(plan):
        if test.get('abandoned'):
            break
        qno = idx + 1
        subject = item['subject']
        topic = item['topic']
        forbidden = item.get('forbidden', '')

        mcq = None
        for attempt in range(MAX_RETRY):
            result = ask_ollama(exam_name, subject, topic, difficulty, lang,
                                list(used_questions), qno, forbidden)
            if result and result['question'] not in used_questions:
                mcq = result
                break
            time.sleep(0.5)

        if not mcq:
            mcq = get_fallback(subject, used_fallbacks)

        mcq['subject'] = subject
        mcq['topic'] = topic
        mcq['qno'] = qno
        used_questions.add(mcq['question'])

        with LOCK:
            test['questions'].append(mcq)
            test['total_expected'] = total
            pct = int((qno / total) * 100)
            print(f"[{exam_name}] Q{qno}/{total} ({pct}%) — {subject}: {topic}")

    with LOCK:
        test['generation_done'] = True
    print(f"\n✅ [{exam_name}] All {total} questions generated for test {test_id[:8]}!\n")

# ============================================================
#  CSS
# ============================================================
RAW_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Segoe UI',sans-serif;background:#f0f2f5;color:#1a1a2e;min-height:100vh}
.container{max-width:1100px;margin:0 auto;padding:20px}
.card{background:#fff;border-radius:16px;padding:30px;box-shadow:0 4px 20px rgba(0,0,0,.08);margin-bottom:24px}
h1{font-size:28px;color:#1a1a2e;text-align:center;margin-bottom:8px}
h2{font-size:22px;color:#2d3436;margin-bottom:16px}
.subtitle{text-align:center;color:#636e72;margin-bottom:30px;font-size:15px}
.exam-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px;margin-bottom:30px}
.exam-card{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);color:#fff;border-radius:14px;
    padding:20px;cursor:pointer;transition:all .3s;border:3px solid transparent;position:relative;overflow:hidden}
.exam-card:hover{transform:translateY(-4px);box-shadow:0 8px 25px rgba(102,126,234,.4)}
.exam-card.selected{border-color:#ffd32a;box-shadow:0 0 0 3px rgba(255,211,42,.5)}
.exam-card h3{font-size:18px;margin-bottom:6px}
.exam-card .meta{font-size:13px;opacity:.9}
.cat-title{font-size:16px;font-weight:700;color:#6c5ce7;margin:20px 0 10px;
    padding:8px 16px;background:#f8f9ff;border-radius:8px;border-left:4px solid #6c5ce7}
.form-group{margin-bottom:20px}
.form-group label{display:block;font-weight:600;margin-bottom:8px;color:#2d3436}
select,input[type=number]{width:100%;padding:12px 16px;border:2px solid #dfe6e9;border-radius:10px;
    font-size:15px;transition:border .3s;background:#fff}
select:focus,input:focus{border-color:#6c5ce7;outline:none}
.btn{display:inline-block;padding:14px 36px;background:linear-gradient(135deg,#6c5ce7,#a855f7);
    color:#fff;border:none;border-radius:12px;font-size:16px;font-weight:700;cursor:pointer;
    transition:all .3s;text-decoration:none;text-align:center}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(108,92,231,.4)}
.btn:disabled{opacity:.5;cursor:not-allowed;transform:none}
.btn-secondary{background:linear-gradient(135deg,#00b894,#00cec9)}
.btn-danger{background:linear-gradient(135deg,#e17055,#d63031)}
.btn-sm{padding:10px 20px;font-size:14px}
.row{display:flex;gap:16px;flex-wrap:wrap}
.row>div{flex:1;min-width:200px}

/* Test page */
.test-header{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;
    padding:16px 24px;background:linear-gradient(135deg,#2d3436,#636e72);color:#fff;border-radius:14px;margin-bottom:20px}
.timer{font-size:22px;font-weight:700;color:#ffd32a;font-family:'Courier New',monospace}
.timer.warning{color:#ff6b6b;animation:pulse 1s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
.q-status{display:flex;gap:8px;font-size:13px}
.q-status span{padding:4px 12px;border-radius:6px;font-weight:600}
.q-status .attempted{background:#00b894;color:#fff}
.q-status .unattempted{background:#fdcb6e;color:#2d3436}
.q-status .ready-count{background:#74b9ff;color:#fff}

.question-area{background:#fff;border-radius:16px;padding:30px;box-shadow:0 4px 15px rgba(0,0,0,.06);
    margin-bottom:20px;min-height:300px}
.q-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;flex-wrap:wrap;gap:8px}
.q-number{font-size:14px;font-weight:700;color:#6c5ce7;background:#f0edff;padding:6px 14px;border-radius:8px}
.q-subject{font-size:13px;color:#fff;background:#00b894;padding:4px 12px;border-radius:6px}
.q-text{font-size:18px;line-height:1.7;color:#2d3436;margin-bottom:24px;padding:16px;
    background:#f8f9ff;border-radius:10px;border-left:4px solid #6c5ce7}
.olbl{padding:14px 20px;margin-bottom:10px;border:2px solid #dfe6e9;border-radius:10px;
    cursor:pointer;transition:all .2s;font-size:16px;display:flex;align-items:center;gap:12px}
.olbl:hover{border-color:#6c5ce7;background:#f8f9ff}
.olbl.selected{border-color:#6c5ce7;background:#6c5ce7;color:#fff;font-weight:600}
.olbl .opt-letter{width:32px;height:32px;border-radius:50%;background:#dfe6e9;display:flex;
    align-items:center;justify-content:center;font-weight:700;font-size:14px;flex-shrink:0}
.olbl.selected .opt-letter{background:#fff;color:#6c5ce7}

.nav-buttons{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
.palette-area{background:#fff;border-radius:16px;padding:20px;box-shadow:0 4px 15px rgba(0,0,0,.06);margin-bottom:20px}
.palette{display:flex;flex-wrap:wrap;gap:6px;margin-top:12px}
.palette .pbtn{width:40px;height:40px;border-radius:8px;border:2px solid #dfe6e9;cursor:pointer;
    font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;
    transition:all .2s;background:#fff;color:#2d3436}
.palette .pbtn:hover{transform:scale(1.1)}
.palette .pbtn.answered{background:#00b894;color:#fff;border-color:#00b894}
.palette .pbtn.current{border-color:#6c5ce7;box-shadow:0 0 0 3px rgba(108,92,231,.3)}
.palette .pbtn.notready{background:#f0f0f0;color:#b2bec3;cursor:not-allowed}
.legend{display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;font-size:12px}
.legend span{display:flex;align-items:center;gap:4px}
.legend .dot{width:14px;height:14px;border-radius:4px;display:inline-block}

/* Result */
.score-banner{text-align:center;padding:40px;background:linear-gradient(135deg,#6c5ce7,#a855f7);
    color:#fff;border-radius:20px;margin-bottom:30px}
.score-banner .big-score{font-size:52px;font-weight:800}
.score-banner .max-score{font-size:22px;opacity:.8}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px;margin-bottom:30px}
.stat-card{background:#fff;border-radius:14px;padding:20px;text-align:center;
    box-shadow:0 3px 12px rgba(0,0,0,.06)}
.stat-card .stat-val{font-size:28px;font-weight:800;color:#6c5ce7}
.stat-card .stat-label{font-size:13px;color:#636e72;margin-top:4px}
.review-q{background:#fff;border-radius:14px;padding:20px;margin-bottom:14px;
    box-shadow:0 2px 10px rgba(0,0,0,.05);border-left:5px solid #dfe6e9}
.review-q.correct-review{border-left-color:#00b894}
.review-q.wrong-review{border-left-color:#d63031}
.review-q.skip-review{border-left-color:#fdcb6e}
.review-q .rq-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px;flex-wrap:wrap;gap:6px}
.review-q .rq-status{padding:4px 12px;border-radius:6px;font-size:12px;font-weight:700;color:#fff}
.correct-bg{background:#00b894}.wrong-bg{background:#d63031}.skip-bg{background:#fdcb6e;color:#2d3436}
.review-q .opt-row{padding:6px 12px;margin:3px 0;border-radius:6px;font-size:14px}
.review-q .opt-row.correct-opt{background:#d4edda;color:#155724;font-weight:600}
.review-q .opt-row.wrong-opt{background:#f8d7da;color:#721c24;font-weight:600}
.filter-buttons{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:20px}
.filter-buttons .fbtn{padding:8px 18px;border-radius:8px;border:2px solid #dfe6e9;cursor:pointer;
    font-size:13px;font-weight:600;transition:all .2s;background:#fff}
.filter-buttons .fbtn:hover,.filter-buttons .fbtn.active{background:#6c5ce7;color:#fff;border-color:#6c5ce7}

.loading-screen{text-align:center;padding:60px 20px}
.loading-screen h2{margin-bottom:16px}
.progress-bar{width:100%;height:20px;background:#ecf0f1;border-radius:10px;overflow:hidden;margin:20px 0}
.progress-fill{height:100%;background:linear-gradient(90deg,#6c5ce7,#a855f7);border-radius:10px;
    transition:width .5s;display:flex;align-items:center;justify-content:center;color:#fff;font-size:11px;font-weight:700}
@media(max-width:600px){.exam-grid{grid-template-columns:1fr}.nav-buttons{flex-direction:column}
    .test-header{flex-direction:column;text-align:center}.row>div{min-width:100%}}
"""

# ============================================================
#  HOME PAGE
# ============================================================
HOME_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>AI Mock Test</title><style>__CSS__</style></head><body>
<div class="container">
<div class="card"><h1>🎯 AI-Powered Mock Test</h1>
<p class="subtitle">Real Exam Pattern | AI Generated Questions | Instant Results</p></div>
<form method="POST" action="/start" id="mainForm">
<div class="card"><h2>📝 Select Exam</h2>
<input type="hidden" name="exam" id="selectedExam" required>
__EXAM_CARDS__
</div>
<div class="card"><h2>⚙️ Settings</h2>
<div class="row">
<div class="form-group"><label>Difficulty</label>
<select name="difficulty"><option value="easy">Easy (+1 / 0)</option>
<option value="medium" selected>Medium (+2 / -0.5)</option>
<option value="hard">Hard (+3 / -1)</option></select></div>
<div class="form-group"><label>Language</label>
<select name="language"><option value="english">English</option>
<option value="hindi">Hindi (हिंदी)</option>
<option value="hinglish">Hinglish</option></select></div>
</div>
<p style="margin-top:10px;color:#636e72;font-size:13px" id="examInfo">Select an exam to see details</p>
</div>
<div style="text-align:center">
<button type="submit" class="btn" id="startBtn" disabled>🚀 Start Mock Test</button></div>
</form></div>
<script>
let cards = document.querySelectorAll('.exam-card');
cards.forEach(c => {
    c.addEventListener('click', () => {
        cards.forEach(x => x.classList.remove('selected'));
        c.classList.add('selected');
        document.getElementById('selectedExam').value = c.dataset.exam;
        document.getElementById('startBtn').disabled = false;
        document.getElementById('examInfo').innerHTML =
            '✅ <b>' + c.dataset.exam + '</b> — ' + c.dataset.qs + ' Questions | ' +
            c.dataset.dur + ' min | +' + c.dataset.pos + ' / ' + c.dataset.neg + ' marks';
    });
});
</script></body></html>"""

# ============================================================
#  LOADING PAGE
# ============================================================
LOADING_HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Generating Test...</title><style>__CSS__</style>
<meta http-equiv="refresh" content="3"></head><body>
<div class="container"><div class="card loading-screen">
<h1>🧠 AI is Creating Your Test</h1>
<h2>__EXAM__ — __DIFF__ (__LANG__)</h2>
<div class="progress-bar"><div class="progress-fill" style="width:__PCT__%">__PCT__%</div></div>
<p style="font-size:18px;margin:16px 0"><b>__READY__</b> of <b>__TOTAL__</b> questions ready</p>
<p style="color:#636e72">Test will start automatically when __MIN__ questions are ready...</p>
<p style="color:#b2bec3;margin-top:20px;font-size:13px">
Remaining questions generate in background while you solve</p>
</div></div></body></html>"""

# ============================================================
#  WAIT (for ungenerated question)
# ============================================================
WAIT_HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Loading Question...</title><style>__CSS__</style>
<meta http-equiv="refresh" content="2"></head><body>
<div class="container"><div class="card loading-screen">
<h2>⏳ Question __QNO__ is being generated...</h2>
<div class="progress-bar"><div class="progress-fill" style="width:__PCT__%">__PCT__%</div></div>
<p>__READY__ of __TOTAL__ questions ready</p>
<p style="color:#636e72;margin-top:12px">This question will appear in a few seconds. Please wait...</p>
<a href="/test/__TID__?q=__PREV__" class="btn btn-sm btn-secondary" style="margin-top:16px">
← Go to Previous Question</a>
</div></div></body></html>"""

# ============================================================
#  TEST PAGE
# ============================================================
TEST_HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Mock Test — __EXAM__</title><style>__CSS__</style></head><body>
<div class="container">
<div class="test-header">
<div><b>__EXAM__</b><br><span style="font-size:13px;opacity:.8">__DIFF__ | __LANG__</span></div>
<div class="timer" id="timer">__TIMER__</div>
<div class="q-status">
<span class="attempted" id="attCount">Answered: 0</span>
<span class="unattempted" id="unattCount">Remaining: __TOTAL__</span>
<span class="ready-count" id="rdyCount">Ready: __READY__/__TOTAL__</span>
</div></div>
<div class="question-area" id="qArea">
<div class="q-header">
<span class="q-number" id="qNum">Q __QNO__ / __TOTAL__</span>
<span class="q-subject" id="qSubject">__SUBJECT__</span></div>
<div class="q-text" id="qText">__QTEXT__</div>
<div id="optionsArea">__OPTIONS__</div>
</div>
<div class="nav-buttons">
<button class="btn btn-sm btn-secondary" onclick="go(-1)" id="prevBtn">← Previous</button>
<button class="btn btn-sm" onclick="clearAns()" style="background:#636e72">Clear Response</button>
<button class="btn btn-sm btn-secondary" onclick="go(1)" id="nextBtn">Next →</button>
<button class="btn btn-sm btn-danger" onclick="submitTest()">📋 Submit Test</button>
</div>
<div class="palette-area"><h2 style="font-size:16px">Question Palette</h2>
<div class="palette" id="palette">__PALETTE__</div>
<div class="legend">
<span><span class="dot" style="background:#00b894"></span> Answered</span>
<span><span class="dot" style="background:#fff;border:2px solid #dfe6e9"></span> Not Answered</span>
<span><span class="dot" style="background:#6c5ce7"></span> Current</span>
<span><span class="dot" style="background:#f0f0f0"></span> Not Ready</span>
</div></div></div>
<script>
const TID = "__TID__";
const TOTAL = __TOTAL__;
const READY = __READY__;
const DURATION = __DURATION__;
let currentQ = __QNO__;
let answers = __ANSWERS__;
let submitting = false;
let startTime = __START_TIME__;

function updateTimer(){
    if(!startTime) return;
    let elapsed = Math.floor(Date.now()/1000) - startTime;
    let remaining = DURATION*60 - elapsed;
    if(remaining <= 0){submitTest();return}
    let m = Math.floor(remaining/60);
    let s = remaining%60;
    let el = document.getElementById('timer');
    el.textContent = String(m).padStart(2,'0')+':'+String(s).padStart(2,'0');
    if(remaining < 300) el.classList.add('warning');
}
setInterval(updateTimer, 1000);
updateTimer();

function selectOpt(letter){
    document.querySelectorAll('.olbl').forEach(o => o.classList.remove('selected'));
    document.querySelector('.olbl[data-val="'+letter+'"]').classList.add('selected');
    answers[String(currentQ)] = letter;
    saveAnswer(currentQ, letter);
    updateCounts();
}
function clearAns(){
    document.querySelectorAll('.olbl').forEach(o => o.classList.remove('selected'));
    delete answers[String(currentQ)];
    saveAnswer(currentQ, '');
    updateCounts();
}
function saveAnswer(qno, ans){
    fetch('/answer/'+TID, {method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({qno:qno, answer:ans})});
}
function go(dir){
    let nq = currentQ + dir;
    if(nq < 1) nq = 1;
    if(nq > TOTAL) nq = TOTAL;
    window.location.href = '/test/'+TID+'?q='+nq;
}
function goTo(n){
    if(n > READY) return;
    window.location.href = '/test/'+TID+'?q='+n;
}
function submitTest(){
    if(submitting) return;
    let att = Object.keys(answers).filter(k => answers[k]).length;
    let unatt = TOTAL - att;
    if(!confirm('Submit test?\\n\\nAnswered: '+att+'\\nUnanswered: '+unatt+'\\n\\nAre you sure?')) return;
    submitting = true;
    window.location.href = '/submit/'+TID;
}
function updateCounts(){
    let att = Object.keys(answers).filter(k => answers[k]).length;
    document.getElementById('attCount').textContent = 'Answered: '+att;
    document.getElementById('unattCount').textContent = 'Remaining: '+(TOTAL-att);
    // Update palette
    document.querySelectorAll('.pbtn').forEach(b => {
        let n = parseInt(b.dataset.qno);
        b.classList.remove('answered','current');
        if(n === currentQ) b.classList.add('current');
        if(answers[String(n)]) b.classList.add('answered');
    });
}
updateCounts();
</script></body></html>"""

# ============================================================
#  RESULT PAGE
# ============================================================
RESULT_HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Result — __EXAM__</title><style>__CSS__</style></head><body>
<div class="container">
<div class="score-banner">
<div style="font-size:18px;margin-bottom:8px">__EXAM__ — __DIFF__</div>
<div class="big-score">__SCORE__</div>
<div class="max-score">out of __MAX_SCORE__</div>
<div style="margin-top:12px;font-size:16px">Accuracy: __ACCURACY__% | Time: __TIME_TAKEN__</div>
</div>
<div class="stats-grid">
<div class="stat-card"><div class="stat-val" style="color:#2d3436">__TOTAL_Q__</div><div class="stat-label">Total Questions</div></div>
<div class="stat-card"><div class="stat-val" style="color:#00b894">__CORRECT__</div><div class="stat-label">Correct ✓</div></div>
<div class="stat-card"><div class="stat-val" style="color:#d63031">__WRONG__</div><div class="stat-label">Wrong ✗</div></div>
<div class="stat-card"><div class="stat-val" style="color:#fdcb6e">__UNATTEMPTED__</div><div class="stat-label">Unattempted</div></div>
<div class="stat-card"><div class="stat-val" style="color:#00b894">__POS_MARKS__</div><div class="stat-label">Positive Marks</div></div>
<div class="stat-card"><div class="stat-val" style="color:#d63031">__NEG_MARKS__</div><div class="stat-label">Negative Marks</div></div>
</div>
<div class="card">
<h2>📋 Question-wise Review</h2>
<div class="filter-buttons">
<button class="fbtn active" onclick="filterQ('all',this)">All (__TOTAL_Q__)</button>
<button class="fbtn" onclick="filterQ('correct-review',this)">Correct (__CORRECT__)</button>
<button class="fbtn" onclick="filterQ('wrong-review',this)">Wrong (__WRONG__)</button>
<button class="fbtn" onclick="filterQ('skip-review',this)">Skipped (__UNATTEMPTED__)</button>
</div>
<div id="reviewArea">__REVIEW__</div>
</div>
<div style="text-align:center;margin:30px 0">
<a href="/" class="btn">🏠 Take Another Test</a></div>
</div>
<script>
function filterQ(cls, btn){
    document.querySelectorAll('.fbtn').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    document.querySelectorAll('.review-q').forEach(r=>{
        r.style.display = (cls==='all'||r.classList.contains(cls)) ? 'block':'none';
    });
}
</script></body></html>"""

# ============================================================
#  ROUTES
# ============================================================
@app.route("/")
def home():
    # Build exam cards grouped by category
    categories = {}
    for name, exam in EXAMS.items():
        cat = exam['category']
        if cat not in categories:
            categories[cat] = []
        categories[cat].append((name, exam))

    cards_html = ""
    for cat, exams_list in categories.items():
        cards_html += f'<div class="cat-title">{cat}</div><div class="exam-grid">'
        for name, exam in exams_list:
            total = exam['total_questions']
            dur = exam['duration']
            pos = exam['positive']
            neg = exam['negative']
            nsub = len(exam['subjects'])
            subnames = ", ".join(s['name'] for s in exam['subjects'][:4])
            if nsub > 4:
                subnames += f" +{nsub-4} more"
            cards_html += (
                f'<div class="exam-card" data-exam="{name}" data-qs="{total}" '
                f'data-dur="{dur}" data-pos="{pos}" data-neg="{neg}">'
                f'<h3>{name}</h3>'
                f'<div class="meta">{total} Qs | {dur} min | +{pos}/{neg}</div>'
                f'<div class="meta" style="margin-top:4px;font-size:12px">{subnames}</div>'
                f'</div>'
            )
        cards_html += '</div>'

    html = HOME_HTML.replace("__CSS__", RAW_CSS).replace("__EXAM_CARDS__", cards_html)
    return html

@app.route("/start", methods=["POST"])
def start():
    exam_name = request.form.get("exam", "")
    difficulty = request.form.get("difficulty", "medium")
    language = request.form.get("language", "english")

    if exam_name not in EXAMS:
        return redirect("/")

    exam = EXAMS[exam_name]
    test_id = str(uuid.uuid4())

    test = {
        "id": test_id,
        "exam_name": exam_name,
        "difficulty": difficulty,
        "language": language,
        "questions": [],
        "answers": {},
        "total_expected": exam['total_questions'],
        "generation_done": False,
        "start_time": None,
        "duration": exam['duration'],
        "positive": exam['positive'],
        "negative": exam['negative'],
        "abandoned": False
    }

    tests_storage[test_id] = test
    thread = Thread(target=generate_questions_bg, args=(test_id,), daemon=True)
    thread.start()
    session['test_id'] = test_id
    return redirect(f"/loading/{test_id}")

@app.route("/loading/<test_id>")
def loading(test_id):
    test = tests_storage.get(test_id)
    if not test:
        return redirect("/")

    with LOCK:
        ready = len(test['questions'])
        total = test['total_expected']

    if ready >= MIN_TO_START:
        if test['start_time'] is None:
            test['start_time'] = int(time.time())
        return redirect(f"/test/{test_id}?q=1")

    pct = int((ready / max(total, 1)) * 100) if total else 0
    html = (LOADING_HTML
            .replace("__CSS__", RAW_CSS)
            .replace("__EXAM__", test['exam_name'])
            .replace("__DIFF__", test['difficulty'].title())
            .replace("__LANG__", test['language'].title())
            .replace("__PCT__", str(pct))
            .replace("__READY__", str(ready))
            .replace("__TOTAL__", str(total))
            .replace("__MIN__", str(MIN_TO_START)))
    return html

@app.route("/test/<test_id>")
def test_page(test_id):
    test = tests_storage.get(test_id)
    if not test:
        return redirect("/")

    if test['start_time'] is None:
        test['start_time'] = int(time.time())

    qno = int(request.args.get("q", 1))
    with LOCK:
        ready = len(test['questions'])
        total = test['total_expected']

    if qno < 1:
        qno = 1
    if qno > total:
        qno = total

    # If question not ready yet
    if qno > ready:
        pct = int((ready / max(total, 1)) * 100)
        prev_q = max(1, ready)
        html = (WAIT_HTML
                .replace("__CSS__", RAW_CSS)
                .replace("__QNO__", str(qno))
                .replace("__PCT__", str(pct))
                .replace("__READY__", str(ready))
                .replace("__TOTAL__", str(total))
                .replace("__TID__", test_id)
                .replace("__PREV__", str(prev_q)))
        return html

    with LOCK:
        q = test['questions'][qno - 1]

    # Build options HTML
    opts_html = ""
    user_ans = test['answers'].get(str(qno), "")
    for letter in ["A", "B", "C", "D"]:
        sel = "selected" if user_ans == letter else ""
        opt_text = q['options'].get(letter, "")
        opts_html += (
            f'<div class="olbl {sel}" data-val="{letter}" onclick="selectOpt(\'{letter}\')">'
            f'<span class="opt-letter">{letter}</span>'
            f'<span>{opt_text}</span></div>'
        )

    # Build palette
    palette_html = ""
    for i in range(1, total + 1):
        cls = ""
        if i == qno:
            cls += " current"
        if test['answers'].get(str(i)):
            cls += " answered"
        if i > ready:
            cls += " notready"
            palette_html += f'<div class="pbtn{cls}" data-qno="{i}">{i}</div>'
        else:
            palette_html += f'<div class="pbtn{cls}" data-qno="{i}" onclick="goTo({i})">{i}</div>'

    # Timer display
    elapsed = int(time.time()) - test['start_time'] if test['start_time'] else 0
    remaining = test['duration'] * 60 - elapsed
    if remaining < 0:
        remaining = 0
    m = remaining // 60
    s = remaining % 60
    timer_str = f"{m:02d}:{s:02d}"

    answers_json = json.dumps(test['answers'])

    html = (TEST_HTML
            .replace("__CSS__", RAW_CSS)
            .replace("__EXAM__", test['exam_name'])
            .replace("__DIFF__", test['difficulty'].title())
            .replace("__LANG__", test['language'].title())
            .replace("__TIMER__", timer_str)
            .replace("__TOTAL__", str(total))
            .replace("__READY__", str(ready))
            .replace("__QNO__", str(qno))
            .replace("__SUBJECT__", q.get('subject', ''))
            .replace("__QTEXT__", q['question'])
            .replace("__OPTIONS__", opts_html)
            .replace("__PALETTE__", palette_html)
            .replace("__TID__", test_id)
            .replace("__DURATION__", str(test['duration']))
            .replace("__ANSWERS__", answers_json)
            .replace("__START_TIME__", str(test['start_time'] or 0)))
    return html

@app.route("/answer/<test_id>", methods=["POST"])
def save_answer(test_id):
    test = tests_storage.get(test_id)
    if not test:
        return jsonify({"ok": False})
    data = request.get_json()
    qno = str(data.get("qno", ""))
    ans = data.get("answer", "")
    with LOCK:
        if ans:
            test['answers'][qno] = ans
        else:
            test['answers'].pop(qno, None)
    return jsonify({"ok": True})

@app.route("/submit/<test_id>")
def submit(test_id):
    test = tests_storage.get(test_id)
    if not test:
        return redirect("/")

    test['abandoned'] = True

    with LOCK:
        questions = list(test['questions'])
        answers = dict(test['answers'])

    total_q = len(questions)
    if total_q == 0:
        return redirect("/")

    exam = EXAMS.get(test['exam_name'], {})
    pos_mark = exam.get('positive', 2)
    neg_mark = exam.get('negative', -0.5)

    # Calculate based on difficulty if custom scoring
    diff = test['difficulty']
    if diff == "easy":
        pos_mark = 1
        neg_mark = 0
    elif diff == "hard":
        pos_mark = 3
        neg_mark = -1
    else:
        pos_mark = exam.get('positive', 2)
        neg_mark = exam.get('negative', -0.5)

    correct_count = 0
    wrong_count = 0
    unattempted = 0
    positive_marks = 0
    negative_marks = 0
    review_html = ""

    for idx, q in enumerate(questions):
        qno = idx + 1
        user_ans = answers.get(str(qno), "")
        correct_ans = q['correct']

        if not user_ans:
            status_cls = "skip-review"
            status_label = "Skipped"
            status_bg = "skip-bg"
            unattempted += 1
        elif user_ans == correct_ans:
            status_cls = "correct-review"
            status_label = "Correct ✓"
            status_bg = "correct-bg"
            correct_count += 1
            positive_marks += pos_mark
        else:
            status_cls = "wrong-review"
            status_label = "Wrong ✗"
            status_bg = "wrong-bg"
            wrong_count += 1
            negative_marks += abs(neg_mark)

        opts_review = ""
        for letter in ["A", "B", "C", "D"]:
            opt_cls = ""
            suffix = ""
            if letter == correct_ans:
                opt_cls = "correct-opt"
                suffix = " ✓ Correct"
            elif letter == user_ans and user_ans != correct_ans:
                opt_cls = "wrong-opt"
                suffix = " ✗ Your Answer"
            opts_review += f'<div class="opt-row {opt_cls}">{letter}. {q["options"].get(letter, "")}{suffix}</div>'

        subject = q.get('subject', '')
        review_html += (
            f'<div class="review-q {status_cls}">'
            f'<div class="rq-head"><span><b>Q{qno}.</b> [{subject}]</span>'
            f'<span class="rq-status {status_bg}">{status_label}</span></div>'
            f'<div style="margin-bottom:10px;font-size:15px;line-height:1.6">{q["question"]}</div>'
            f'{opts_review}</div>'
        )

    total_score = positive_marks - negative_marks
    max_score = total_q * pos_mark
    accuracy = round((correct_count / max(correct_count + wrong_count, 1)) * 100, 1)

    # Time taken
    if test['start_time']:
        elapsed = int(time.time()) - test['start_time']
        mins = elapsed // 60
        secs = elapsed % 60
        time_taken = f"{mins}m {secs}s"
    else:
        time_taken = "N/A"

    html = (RESULT_HTML
            .replace("__CSS__", RAW_CSS)
            .replace("__EXAM__", test['exam_name'])
            .replace("__DIFF__", test['difficulty'].title())
            .replace("__SCORE__", str(round(total_score, 2)))
            .replace("__MAX_SCORE__", str(round(max_score, 2)))
            .replace("__ACCURACY__", str(accuracy))
            .replace("__TIME_TAKEN__", time_taken)
            .replace("__TOTAL_Q__", str(total_q))
            .replace("__CORRECT__", str(correct_count))
            .replace("__WRONG__", str(wrong_count))
            .replace("__UNATTEMPTED__", str(unattempted))
            .replace("__POS_MARKS__", f"+{round(positive_marks, 2)}")
            .replace("__NEG_MARKS__", f"-{round(negative_marks, 2)}")
            .replace("__REVIEW__", review_html))
    return html

# ============================================================
#  RUN
# ============================================================
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  🎯 AI MOCK TEST APP — FINAL VERSION")
    print("  📍 Open: http://127.0.0.1:5000")
    print(f"  🤖 Model: {OLLAMA_MODEL}")
    print(f"  📊 Exams: {len(EXAMS)}")
    print("=" * 60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
