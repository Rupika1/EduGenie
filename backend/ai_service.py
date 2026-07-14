import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional

load_dotenv()

# Configure Gemini API if key is available
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
is_api_available = False

if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        is_api_available = True
    except Exception as e:
        print(f"Failed to configure Gemini API: {e}")
        is_api_available = False

# -------------------------------------------------------------
# HIGH-QUALITY MOCK DATA (Fallback & Out-of-the-box experience)
# -------------------------------------------------------------

MOCK_CHAT_DATA = {
    "ocean": {
        "reply": "The largest ocean on Earth is the **Pacific Ocean**. It covers more than 30% of the Earth's surface, which is more than all the Earth's land area combined! \n\nHere is some interesting context:\n- **Depth**: The Pacific Ocean is also home to the deepest point on Earth, the **Mariana Trench** (specifically Challenger Deep), which drops to about 11,000 meters (36,000 feet) deep.\n- **Ring of Fire**: It contains the Ring of Fire, a major area in the basin of the Pacific Ocean where many earthquakes and volcanic eruptions occur.\n- **Impact**: It plays a vital role in regulating the Earth's climate and support massive marine ecosystems that produce over 50% of the oxygen we breathe.",
        "additional_context": ["Pacific Ocean", "Mariana Trench", "Challenger Deep", "Ring of Fire", "Marine Ecosystems"]
    },
    "pythagor": {
        "reply": "The **Pythagorean Theorem** is a fundamental relation in geometry among the three sides of a right triangle. It states that: \n\n*The area of the square whose side is the hypotenuse (the side opposite the right angle) is equal to the sum of the areas of the squares on the other two sides.*\n\nMathematically, it is written as:\n$$\na^2 + b^2 = c^2\n$$\nwhere:\n- **a** and **b** are the lengths of the legs of the right triangle.\n- **c** is the length of the hypotenuse (the longest side).\n\n### Complexity Simplification Examples:\n- **As a 5-year-old**: Imagine you have two small square LEGO blocks. If you slide them together, they fit perfectly into one bigger square LEGO block! That's the secret of the right triangle's sides.\n- **High School Level**: It's the formula we use to find any side of a right-angled triangle. If you know how far you walked east and how far you walked north, the theorem helps you calculate the straight-line distance back home.",
        "additional_context": ["Right Triangle", "Hypotenuse", "Geometry", "Triangulation", "Euclidean Distance"]
    },
    "sql": {
        "reply": "**SQL** stands for **Structured Query Language**. It is the standard language used to communicate with relational database management systems (like MySQL, PostgreSQL, SQL Server, and SQLite).\n\nWith SQL, you can:\n1. **Query** data: Retrieve specific rows and columns from tables using `SELECT` statements.\n2. **Insert, Update, and Delete** data: Modify records using `INSERT`, `UPDATE`, and `DELETE` commands.\n3. **Create and Modify Schemas**: Structure how your data is stored using commands like `CREATE TABLE` and `ALTER TABLE`.\n4. **Control Access**: Manage who can view or modify database elements to ensure data security.",
        "additional_context": ["Relational Database", "SELECT Query", "Database Indexing", "Primary Key", "Foreign Key"]
    }
}

MOCK_QUIZZES = {
    "pythagoras": {
        "topic": "Pythagoras Theorem",
        "questions": [
            {
                "id": 1,
                "question": "In a right triangle, what is the side opposite the right angle called?",
                "options": ["Leg", "Hypotenuse", "Adjacent", "Base"],
                "correct_answer": "Hypotenuse",
                "explanation": "The hypotenuse is the longest side of a right triangle and is always opposite the 90-degree right angle."
            },
            {
                "id": 2,
                "question": "Which of the following represents the correct formula for the Pythagorean Theorem?",
                "options": ["a + b = c", "a^2 - b^2 = c^2", "a^2 + b^2 = c^2", "ab = c^2"],
                "correct_answer": "a^2 + b^2 = c^2",
                "explanation": "The Pythagorean Theorem states that the sum of the squares of the two legs (a and b) equals the square of the hypotenuse (c)."
            },
            {
                "id": 3,
                "question": "A right triangle has legs of lengths 3 cm and 4 cm. What is the length of the hypotenuse?",
                "options": "5 cm, 7 cm, 12 cm, 25 cm".split(", "),
                "correct_answer": "5 cm",
                "explanation": "Using a^2 + b^2 = c^2: 3^2 + 4^2 = 9 + 16 = 25. The square root of 25 is 5 cm."
            },
            {
                "id": 4,
                "question": "If the hypotenuse of a right triangle is 10 cm and one leg is 6 cm, what is the length of the other leg?",
                "options": ["4 cm", "8 cm", "16 cm", "64 cm"],
                "correct_answer": "8 cm",
                "explanation": "Using a^2 + b^2 = c^2: 6^2 + b^2 = 10^2 -> 36 + b^2 = 100 -> b^2 = 64. The square root of 64 is 8 cm."
            },
            {
                "id": 5,
                "question": "Can the Pythagorean Theorem be applied to an obtuse triangle?",
                "options": ["Yes, always", "Only if the largest angle is 120 degrees", "No, it only applies to right triangles", "Yes, by adding a constant factor"],
                "correct_answer": "No, it only applies to right triangles",
                "explanation": "The Pythagorean Theorem is strictly a property of right-angled triangles (where one angle is exactly 90 degrees)."
            }
        ]
    },
    "ocean": {
        "topic": "Oceans and Rivers",
        "questions": [
            {
                "id": 1,
                "question": "Which ocean is the largest and deepest on Earth?",
                "options": ["Atlantic Ocean", "Indian Ocean", "Southern Ocean", "Pacific Ocean"],
                "correct_answer": "Pacific Ocean",
                "explanation": "The Pacific Ocean covers more than 30% of the Earth's surface and contains the deepest known spot, the Challenger Deep."
            },
            {
                "id": 2,
                "question": "What is the longest river in the world?",
                "options": ["Amazon River", "Nile River", "Yangtze River", "Mississippi River"],
                "correct_answer": "Nile River",
                "explanation": "The Nile River in Africa is traditionally considered the longest river in the world, spanning about 6,650 kilometers (4,132 miles)."
            },
            {
                "id": 3,
                "question": "What percentage of Earth's water is stored in oceans?",
                "options": ["Around 50%", "Around 70%", "Around 97%", "Around 99%"],
                "correct_answer": "Around 97%",
                "explanation": "About 97% of Earth's water is saline water found in oceans, while only about 3% is freshwater."
            },
            {
                "id": 4,
                "question": "Which river carries the largest volume of water in the world?",
                "options": ["Nile River", "Congo River", "Amazon River", "Ganges River"],
                "correct_answer": "Amazon River",
                "explanation": "The Amazon River carries the largest volume of water, accounting for approximately 20% of the world's total river flow."
            },
            {
                "id": 5,
                "question": "What is the phenomenon where cold, nutrient-rich water rises from the ocean depths to the surface?",
                "options": ["Upwelling", "Downwelling", "El Niño", "Thermocline"],
                "correct_answer": "Upwelling",
                "explanation": "Upwelling is an oceanographic phenomenon that involves wind-driven motion of dense, cooler, and usually nutrient-rich water towards the ocean surface."
            }
        ]
    },
    "sql": {
        "topic": "Structured Query Language (SQL)",
        "questions": [
            {
                "id": 1,
                "question": "Which SQL statement is used to extract data from a database?",
                "options": ["EXTRACT", "GET", "SELECT", "QUERY"],
                "correct_answer": "SELECT",
                "explanation": "The SELECT statement is the fundamental query statement in SQL used to retrieve rows of data from database tables."
            },
            {
                "id": 2,
                "question": "What does the SQL command 'ORDER BY' do?",
                "options": ["Sorts the result set", "Groups rows together", "Filters records based on conditions", "Links tables together"],
                "correct_answer": "Sorts the result set",
                "explanation": "ORDER BY is used to sort the output of a query in ascending (ASC) or descending (DESC) order based on one or more columns."
            },
            {
                "id": 3,
                "question": "Which SQL keyword is used to filter records based on a condition?",
                "options": ["WHERE", "HAVING", "IF", "FILTER"],
                "correct_answer": "WHERE",
                "explanation": "The WHERE clause is used to extract only those records that fulfill a specified search condition."
            },
            {
                "id": 4,
                "question": "Which JOIN returns all records when there is a match in either left or right table?",
                "options": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "FULL OUTER JOIN"],
                "correct_answer": "FULL OUTER JOIN",
                "explanation": "FULL OUTER JOIN returns all rows from the joined tables, matched or unmatched. Rows without matches in the other table will have NULL values."
            },
            {
                "id": 5,
                "question": "What constraint is used to uniquely identify each record in a database table?",
                "options": ["FOREIGN KEY", "UNIQUE KEY", "PRIMARY KEY", "INDEX KEY"],
                "correct_answer": "PRIMARY KEY",
                "explanation": "A PRIMARY KEY constraint uniquely identifies each record in a database table. It must contain unique values and cannot contain NULL values."
            }
        ]
    }
}

MOCK_ROADMAPS = {
    "sql": {
        "subject": "Structured Query Language (SQL)",
        "difficulty_levels": [
            {
                "level": "Beginner",
                "description": "Establish a strong foundation in database concepts and basic queries.",
                "modules": [
                    {
                        "title": "Module 1: Database Basics & SELECT",
                        "duration": "1 week",
                        "topics": ["What is a Relational Database?", "Installing SQLite / MySQL", "SELECT & FROM", "Filtering with WHERE", "Logical Operators (AND, OR, NOT)"],
                        "study_tips": "Focus on understanding how databases tables are structured, and write queries against simple, single-table datasets first.",
                        "resources": ["W3Schools SQL Tutorial", "Kaggle Intro to SQL"]
                    },
                    {
                        "title": "Module 2: Sorting, Grouping & Functions",
                        "duration": "1 week",
                        "topics": ["Sorting with ORDER BY", "Aggregations (COUNT, SUM, AVG, MIN, MAX)", "Grouping with GROUP BY", "Filtering groups with HAVING", "LIMIT & DISTINCT"],
                        "study_tips": "Always remember that WHERE filters rows before grouping, and HAVING filters rows after grouping.",
                        "resources": ["SQLBolt Interactive Lessons 5-9", "DataCamp SQL Course"]
                    }
                ]
            },
            {
                "level": "Intermediate",
                "description": "Learn to combine datasets and perform complex structural operations.",
                "modules": [
                    {
                        "title": "Module 3: Joining Multiple Tables",
                        "duration": "2 weeks",
                        "topics": ["INNER JOIN", "LEFT JOIN & RIGHT JOIN", "FULL OUTER JOIN", "Self Joins", "Union vs Union All"],
                        "study_tips": "Use visual Venn diagrams to understand JOIN types. Practice identifying common keys between tables.",
                        "resources": ["Mode Analytics SQL JOINs Tutorial", "LeetCode Database Challenges"]
                    },
                    {
                        "title": "Module 4: Subqueries & String Functions",
                        "duration": "1 week",
                        "topics": ["Subqueries in WHERE, FROM, and SELECT", "Correlated Subqueries", "Common String Functions (CONCAT, SUBSTR, UPPER, LOWER)", "Date/Time operations"],
                        "study_tips": "Try rewriting subqueries as JOINs where possible to see the performance and stylistic differences.",
                        "resources": ["HackerRank SQL Practice", "SQLZoo Joins and Subqueries"]
                    }
                ]
            },
            {
                "level": "Advanced",
                "description": "Master professional database engineering and analytics tools.",
                "modules": [
                    {
                        "title": "Module 5: Window Functions & CTEs",
                        "duration": "2 weeks",
                        "topics": ["Common Table Expressions (CTEs) using WITH", "ROW_NUMBER(), RANK(), DENSE_RANK()", "LAG() and LEAD() for time-series analysis", "Cumulative Sums (PARTITION BY)"],
                        "study_tips": "Window functions are crucial for data science interviews. Write queries using partitioned running totals to build muscle memory.",
                        "resources": ["Alex The Analyst SQL Playlists on YouTube", "Advanced SQL queries on Mode"]
                    },
                    {
                        "title": "Module 6: Indexing, Transactions & Optimization",
                        "duration": "1 week",
                        "topics": ["Database Indexes (B-Trees)", "Query Execution Plans (EXPLAIN)", "ACID Transactions (COMMIT, ROLLBACK)", "Database Views & Stored Procedures"],
                        "study_tips": "Understand that indexes speed up SELECT queries but slow down INSERT/UPDATE operations.",
                        "resources": ["Database Design Course - freeCodeCamp", "Use The Index, Luke! (SQL indexing guide)"]
                    }
                ]
            }
        ]
    },
    "ocean": {
        "subject": "Oceans and Rivers (Geography)",
        "difficulty_levels": [
            {
                "level": "Beginner",
                "description": "Discover the physical layout of earth's water bodies.",
                "modules": [
                    {
                        "title": "Module 1: The Five Oceans",
                        "duration": "3 days",
                        "topics": ["Pacific, Atlantic, Indian, Southern, Arctic Oceans", "Ocean Sizes & Depths", "Tectonic Plates and Ocean Basins"],
                        "study_tips": "Label the oceans on a blank world map to memorize their locations and relative sizes.",
                        "resources": ["National Geographic Education", "NASA Climate Kids"]
                    },
                    {
                        "title": "Module 2: Major River Systems",
                        "duration": "4 days",
                        "topics": ["The Nile, Amazon, Yangtze, and Mississippi", "Source, Flow, and Delta structures", "How rivers shape landscapes (erosion)"],
                        "study_tips": "Trace the course of the Nile and the Amazon to understand the difference between length and water volume.",
                        "resources": ["Britannica Kids - Rivers"]
                    }
                ]
            },
            {
                "level": "Intermediate",
                "description": "Understand marine life, currents, and ocean dynamics.",
                "modules": [
                    {
                        "title": "Module 3: Ocean Currents & Circulation",
                        "duration": "1 week",
                        "topics": ["Surface Currents & Gyres", "Deep Ocean Thermohaline Circulation (The Conveyor Belt)", "El Niño & La Niña climate phenomena"],
                        "study_tips": "Draw the main currents like the Gulf Stream to see how warm water regulates weather in places like Europe.",
                        "resources": ["NOAA Ocean Service Education", "CrashCourse Geography - Oceans"]
                    },
                    {
                        "title": "Module 4: Marine Ecosystems & Zones",
                        "duration": "1 week",
                        "topics": ["Intertidal, Pelagic, and Benthic zones", "The Photic vs. Aphotic zone (Light penetration)", "Coral Reefs & Deep Sea hydrothermal vents"],
                        "study_tips": "Create a diagram detailing ocean zones by depth, matching marine animals to their specific layer.",
                        "resources": ["Woods Hole Oceanographic Institution", "Blue Planet documentary series"]
                    }
                ]
            },
            {
                "level": "Advanced",
                "description": "Explore marine conservation, climatology, and policy.",
                "modules": [
                    {
                        "title": "Module 5: Oceans & Global Climate Change",
                        "duration": "1 week",
                        "topics": ["Oceans as carbon sinks", "Ocean Acidification and Coral Bleaching", "Sea Level Rise and its implications"],
                        "study_tips": "Read summaries from the IPCC report on oceans to understand the science behind thermal expansion.",
                        "resources": ["IPCC Special Report on Oceans", "Climate.gov Global Climate Dashboard"]
                    },
                    {
                        "title": "Module 6: Human Impact & Marine Policy",
                        "duration": "1 week",
                        "topics": ["Overfishing & Marine Protected Areas (MPAs)", "Plastic Pollution and the Great Pacific Garbage Patch", "The Law of the Sea (UNCLOS)"],
                        "study_tips": "Map out what actions are forbidden inside Marine Protected Areas compared to international waters.",
                        "resources": ["United Nations Oceans and Law of the Sea", "Ocean Conservancy publications"]
                    }
                ]
            }
        ]
    }
}

# -------------------------------------------------------------
# GENERIC DYNAMIC MOCK GENERATORS FOR ARBITRARY TOPICS
# -------------------------------------------------------------

def generate_generic_chat(query: str, complexity: str) -> Dict[str, Any]:
    topics = [w.capitalize() for w in re.findall(r'\b\w{3,}\b', query) if w.lower() not in ['what', 'when', 'where', 'which', 'how', 'explain', 'concept', 'about', 'the', 'and']]
    topic_str = " ".join(topics) if topics else query
    
    replies = {
        "5-year-old": f"Imagine **{topic_str}** is like a big game or a toy! It helps us understand the world around us. In simple words, it is something that happens when things work together to make something cool. For example, just like baking a cake, you mix ingredients (details) to get a delicious result! Isn't that fun?",
        "high-school": f"**{topic_str}** refers to a key topic in academic studies. Understanding it requires looking at its core principles, how it fits into the broader field of study, and its primary real-world application. For example, we observe this concept in action when analyzing standard processes in science or technology.",
        "college": f"In academic terms, **{topic_str}** represents a multi-faceted concept characterized by complex interactions. It operates under standard theoretical frameworks, requiring critical analysis of its components, empirical variables, and systemic dynamics. Researchers utilize this concept to model and solve practical problems in the field.",
        "professional": f"From a practitioner's perspective, **{topic_str}** represents a critical mechanism within industry pipelines. Implementing or analyzing this concept involves optimizing processes, addressing architectural trade-offs, managing latency or edge cases, and adhering to modern compliance and efficiency standards. It remains a foundational pillar for cutting-edge deployments.",
        "default": f"**{topic_str}** is an educational topic. It encompasses several key ideas: \n- **Core definition**: The fundamental definition and meaning of the topic.\n- **Application**: Where and how it is used in academic or practical scenarios.\n- **Significance**: Why learning this concept matters for your educational development.\n\nFeel free to select another explanation complexity level (like 'As a 5-year-old') or ask a more specific question!"
    }
    
    selected_reply = replies.get(complexity, replies["default"])
    
    return {
        "reply": selected_reply,
        "additional_context": topics[:3] + ["General Study", "Concept Explainer"] if topics else ["Learning Path", "Education"]
    }

def generate_generic_quiz(topic: str) -> Dict[str, Any]:
    return {
        "topic": topic,
        "questions": [
            {
                "id": 1,
                "question": f"What is the primary definition of {topic}?",
                "options": [f"A fundamental framework for analyzing operations related to {topic}", f"A temporary placeholder for {topic}", "A programming language from the 1970s", "An geographical water body"],
                "correct_answer": f"A fundamental framework for analyzing operations related to {topic}",
                "explanation": f"The primary definition of {topic} revolves around its role as a key framework in its respective domain."
            },
            {
                "id": 2,
                "question": f"In what context is {topic} most frequently applied?",
                "options": ["Space exploration only", "Educational and practical problem solving", "Cooking and culinary arts", "Art history research"],
                "correct_answer": "Educational and practical problem solving",
                "explanation": f"Most fields utilize {topic} to structure and resolve complex problems systematically."
            },
            {
                "id": 3,
                "question": f"Why is studying {topic} considered beneficial for learners?",
                "options": ["It guarantees immediate employment", "It exercises cognitive critical thinking and problem solving", "It is required for every single academic major", "It allows you to bypass general math classes"],
                "correct_answer": "It exercises cognitive critical thinking and problem solving",
                "explanation": f"Studying {topic} helps build cognitive pathways and analytical frameworks useful across various disciplines."
            },
            {
                "id": 4,
                "question": f"Which of the following is a common mistake when dealing with {topic}?",
                "options": ["Oversimplifying the core parameters", "Practicing too many examples", "Using modern tools and textbooks", "Taking notes during lectures"],
                "correct_answer": "Oversimplifying the core parameters",
                "explanation": f"Many beginners oversimplify the underlying rules of {topic}, leading to analytical errors later on."
            },
            {
                "id": 5,
                "question": f"What is the recommended next step after learning the basics of {topic}?",
                "options": ["Stopping your studies completely", "Applying the knowledge to practical projects and quizzes", "Publishing an academic paper immediately", "Changing your field of study"],
                "correct_answer": "Applying the knowledge to practical projects and quizzes",
                "explanation": "Active recall and application through quizzes and projects are scientifically proven to reinforce newly acquired knowledge."
            }
        ]
    }

def generate_generic_roadmap(subject: str) -> Dict[str, Any]:
    return {
        "subject": subject,
        "difficulty_levels": [
            {
                "level": "Beginner",
                "description": f"Introduction and foundational theories of {subject}.",
                "modules": [
                    {
                        "title": f"Module 1: Foundations of {subject}",
                        "duration": "1 week",
                        "topics": [f"Basic Terminology of {subject}", "Historical context and importance", "Setting up tools and study workspaces"],
                        "study_tips": "Focus on vocabulary and high-level concepts rather than complicated mechanics.",
                        "resources": ["Introductory YouTube tutorials", "Wikipedia main articles"]
                    }
                ]
            },
            {
                "level": "Intermediate",
                "description": f"Developing structural proficiency in {subject}.",
                "modules": [
                    {
                        "title": f"Module 2: Applied {subject} Principles",
                        "duration": "2 weeks",
                        "topics": [f"Core mechanics of {subject}", "Problem-solving methodologies", "Case studies of standard applications"],
                        "study_tips": "Solve at least 3 practical exercises every day to build confidence.",
                        "resources": [f"Intermediate textbooks on {subject}", "Online interactive courses"]
                    }
                ]
            },
            {
                "level": "Advanced",
                "description": f"Expert topics, research, and advanced optimization of {subject}.",
                "modules": [
                    {
                        "title": f"Module 3: Advanced Optimization & Case Studies",
                        "duration": "2 weeks",
                        "topics": [f"Specialized scenarios of {subject}", "Performance tuning and scaling", "Future trends in the domain"],
                        "study_tips": "Try to teach a basic concept of this module to someone else to check your mastery.",
                        "resources": [f"Industry whitepapers on {subject}", "Advanced certification materials"]
                    }
                ]
            }
        ]
    }

# -------------------------------------------------------------
# CORE AI SERVICE CLASS
# -------------------------------------------------------------

class AIService:
    @staticmethod
    async def get_chat_response(query: str, complexity: str) -> Dict[str, Any]:
        """
        Answers educational questions or explains concepts with a specified complexity.
        """
        # If API is available, query Gemini
        if is_api_available:
            try:
                model = genai.GenerativeModel('gemini-1.5-flash')
                prompt = (
                    f"You are EduGenie, an intelligent AI-powered educational assistant.\n"
                    f"Explain the following concept or answer this question: '{query}'.\n"
                    f"Adapt your tone and explanation to the complexity level: '{complexity}'.\n"
                    f"The complexity levels are:\n"
                    f"- '5-year-old': Very simple words, analogies, imaginative.\n"
                    f"- 'high-school': Straightforward, introduces key terminology, clear definitions.\n"
                    f"- 'college': Deeper technical detail, academic tone, theoretical models.\n"
                    f"- 'professional': Highly technical, practical applications, implementation details, edge cases.\n"
                    f"- 'default' or others: Well-rounded, rich educational explanation with formatting.\n\n"
                    f"Use markdown styling, bullet points, and LaTeX notation (using standard delimiters like $a^2 + b^2 = c^2$ or $$a^2 + b^2 = c^2$$) for formulas where appropriate.\n\n"
                    f"Return your response strictly in the following JSON format:\n"
                    f"{{\n"
                    f"  \"reply\": \"<your detailed, formatted explanation here>\",\n"
                    f"  \"additional_context\": [\"keyword1\", \"keyword2\", \"keyword3\"]\n"
                    f"}}\n"
                    f"Ensure you output valid JSON only."
                )
                
                response = model.generate_content(prompt)
                text = response.text.strip()
                # Clean up json formatting if the model wrapped it in markdown code blocks
                if text.startswith("```json"):
                    text = text[7:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()
                
                return json.loads(text)
            except Exception as e:
                print(f"Gemini API chat failed, falling back to mock: {e}")

        # Fallback to Mock Data
        query_lower = query.lower()
        for key in MOCK_CHAT_DATA:
            if key in query_lower:
                data = MOCK_CHAT_DATA[key].copy()
                # Simulate complexity level overrides in mock output if needed
                if complexity != "default" and key == "pythagor":
                    # We already have explanations inside the mock, but we can customize
                    pass
                return data

        return generate_generic_chat(query, complexity)

    @staticmethod
    async def generate_quiz(topic: str, num_questions: int = 5) -> Dict[str, Any]:
        """
        Generates a dynamic multiple choice quiz on a given topic.
        """
        if is_api_available:
            try:
                model = genai.GenerativeModel('gemini-1.5-flash')
                prompt = (
                    f"You are EduGenie, an intelligent AI quiz generator.\n"
                    f"Create a multiple choice quiz about the topic: '{topic}'.\n"
                    f"Generate exactly {num_questions} questions.\n"
                    f"Each question must have exactly 4 options, a correct answer (matching one of the options exactly), and a short educational explanation of why it is correct.\n\n"
                    f"Format the response strictly as a JSON object matching this structure:\n"
                    f"{{\n"
                    f"  \"topic\": \"{topic}\",\n"
                    f"  \"questions\": [\n"
                    f"    {{\n"
                    f"      \"id\": 1,\n"
                    f"      \"question\": \"Question text?\",\n"
                    f"      \"options\": [\"Option A\", \"Option B\", \"Option C\", \"Option D\"],\n"
                    f"      \"correct_answer\": \"Option A\",\n"
                    f"      \"explanation\": \"This is correct because...\"\n"
                    f"    }}\n"
                    f"  ]\n"
                    f"}}\n"
                    f"Ensure you return valid, parsable JSON."
                )
                
                response = model.generate_content(prompt)
                text = response.text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()
                
                return json.loads(text)
            except Exception as e:
                print(f"Gemini API quiz failed, falling back to mock: {e}")

        # Fallback to Mock Data
        topic_lower = topic.lower()
        for key in MOCK_QUIZZES:
            if key in topic_lower:
                return MOCK_QUIZZES[key]

        return generate_generic_quiz(topic)

    @staticmethod
    async def summarize_text(text: str, summary_type: str) -> Dict[str, Any]:
        """
        Summarizes the input text according to the desired output format.
        """
        word_count = len(text.split())
        
        if is_api_available:
            try:
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                style_instruct = "short paragraph summary"
                if summary_type == "bullet-points":
                    style_instruct = "list of bullet points summarizing key takeaways"
                elif summary_type == "detailed":
                    style_instruct = "detailed structured breakdown with headings and explanations"
                
                prompt = (
                    f"You are EduGenie, an educational summarizer.\n"
                    f"Summarize the following text: \n\n{text}\n\n"
                    f"The summary type must be: '{summary_type}' ({style_instruct}).\n"
                    f"Use markdown for formatting.\n"
                    f"Return your response strictly in the following JSON format:\n"
                    f"{{\n"
                    f"  \"summary\": \"<your formatted summary here>\"\n"
                    f"}}\n"
                    f"Ensure you output valid JSON."
                )
                
                response = model.generate_content(prompt)
                res_text = response.text.strip()
                if res_text.startswith("```json"):
                    res_text = res_text[7:]
                if res_text.endswith("```"):
                    res_text = res_text[:-3]
                res_text = res_text.strip()
                
                parsed = json.loads(res_text)
                summary_val = parsed.get("summary", "")
                
                return {
                    "summary": summary_val,
                    "word_count_original": word_count,
                    "word_count_summary": len(summary_val.split())
                }
            except Exception as e:
                print(f"Gemini API summarization failed, falling back: {e}")

        # Local Fallback Summarizer (Basic Heuristic)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return {
                "summary": "No text provided to summarize.",
                "word_count_original": 0,
                "word_count_summary": 0
            }
            
        if len(sentences) <= 2:
            summary = " ".join(sentences)
        else:
            if summary_type == "bullet-points":
                # Take key sentences
                bullet_count = min(3, len(sentences))
                summary_bullets = []
                # Simple heuristic: take the first sentence, the last sentence, and one in the middle
                summary_bullets.append(f"- {sentences[0]}")
                if len(sentences) > 3:
                    summary_bullets.append(f"- {sentences[len(sentences)//2]}")
                summary_bullets.append(f"- {sentences[-1]}")
                summary = "\n".join(summary_bullets)
            elif summary_type == "detailed":
                # Take more sentences
                summary = f"### Key Summary Details\n\n**Overview:** {sentences[0]} {sentences[1] if len(sentences) > 1 else ''}\n\n**Core Analysis:** {sentences[len(sentences)//2] if len(sentences) > 2 else ''}\n\n**Conclusion:** {sentences[-1]}"
            else: # "short"
                summary = f"{sentences[0]} ... {sentences[len(sentences)//2]} ... {sentences[-1]}"
                
        return {
            "summary": summary,
            "word_count_original": word_count,
            "word_count_summary": len(summary.split())
        }

    @staticmethod
    async def recommend_path(subject: str) -> Dict[str, Any]:
        """
        Generates a structured learning path/roadmap.
        """
        if is_api_available:
            try:
                model = genai.GenerativeModel('gemini-1.5-flash')
                prompt = (
                    f"You are EduGenie, an expert curriculum designer.\n"
                    f"Create a structured, highly educational learning path for learning: '{subject}'.\n"
                    f"The path must be structured into exactly three levels: 'Beginner', 'Intermediate', and 'Advanced'.\n"
                    f"Each level should have 1 or 2 modules (total of 4 to 6 modules across the path).\n"
                    f"Each module must contain: title, duration, list of 3-5 specific topics, study_tips, list of 2 helpful resources.\n\n"
                    f"Format the response strictly as a JSON object matching this structure:\n"
                    f"{{\n"
                    f"  \"subject\": \"{subject}\",\n"
                    f"  \"difficulty_levels\": [\n"
                    f"    {{\n"
                    f"      \"level\": \"Beginner\",\n"
                    f"      \"description\": \"Description of level goals...\",\n"
                    f"      \"modules\": [\n"
                    f"        {{\n"
                    f"          \"title\": \"Module 1: Title\",\n"
                    f"          \"duration\": \"1 week\",\n"
                    f"          \"topics\": [\"topic A\", \"topic B\"],\n"
                    f"          \"study_tips\": \"Advice for studying...\",\n"
                    f"          \"resources\": [\"resource link 1\", \"resource link 2\"]\n"
                    f"        }}\n"
                    f"      ]\n"
                    f"    }}\n"
                    f"  ]\n"
                    f"}}\n"
                    f"Ensure you return valid, parsable JSON."
                )
                
                response = model.generate_content(prompt)
                text = response.text.strip()
                if text.startswith("```json"):
                    text = text[7:]
                if text.endswith("```"):
                    text = text[:-3]
                text = text.strip()
                
                return json.loads(text)
            except Exception as e:
                print(f"Gemini API roadmap failed, falling back to mock: {e}")

        # Fallback to Mock Data
        subject_lower = subject.lower()
        for key in MOCK_ROADMAPS:
            if key in subject_lower:
                return MOCK_ROADMAPS[key]

        return generate_generic_roadmap(subject)
