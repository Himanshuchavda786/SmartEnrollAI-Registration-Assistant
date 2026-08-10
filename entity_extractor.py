"""
===============================================================================
SmartEnrollAI
Entity Extraction Module
===============================================================================

Purpose
-------
Extract useful student information from chatbot messages.

Supported Entities
------------------
1. Name
2. Email
3. Phone
4. College
5. Degree
6. Skills
7. Internship Domain

Integration
-----------
Used by:

    chatbot.py

Expected call:

    entities = entity_extractor.extract(user_message)

Example Result
--------------
{
    "name": "Himanshu Chavda",
    "email": "himanshu@gmail.com",
    "phone": "9876543210",
    "college": "ABC Engineering College",
    "degree": "BE",
    "skills": [
        "python",
        "machine learning",
        "sql"
    ],
    "internship": "AI"
}

===============================================================================
"""

import re


class EntityExtractor:

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(self):

        # ---------------------------------------------------------------------
        # Degree keywords
        # ---------------------------------------------------------------------

        self.degree_keywords = [
            "B.E.",
            "BE",
            "BTech",
            "B.Tech",
            "Bachelor of Engineering",
            "Bachelor of Technology",
            "Bachelor",
            "M.E.",
            "ME",
            "MTech",
            "M.Tech",
            "Master of Engineering",
            "Master of Technology",
            "Master",
            "BCA",
            "MCA",
            "Computer Engineering",
            "Computer Science"
        ]


        # ---------------------------------------------------------------------
        # Skill keywords
        # ---------------------------------------------------------------------

        self.skill_keywords = [

            "python",
            "java",
            "c++",
            "c",
            "c#",

            "machine learning",
            "artificial intelligence",
            "data science",
            "data analysis",
            "deep learning",

            "sql",
            "mysql",
            "postgresql",

            "html",
            "css",
            "javascript",
            "typescript",

            "react",
            "angular",
            "node.js",
            "flask",
            "django",

            "nlp",
            "natural language processing",

            "tensorflow",
            "pytorch",
            "scikit-learn",
            "sklearn",

            "power bi",
            "tableau",

            "git",
            "github",

            "aws",
            "azure",
            "cloud computing"
        ]


        # ---------------------------------------------------------------------
        # Internship domains
        # ---------------------------------------------------------------------

        self.internship_keywords = [

            "Artificial Intelligence",
            "AI",

            "Machine Learning",
            "ML",

            "Data Science",
            "Data Analytics",

            "Python",

            "Web Development",

            "Full Stack Development",

            "Frontend Development",

            "Backend Development",

            "NLP",
            "Natural Language Processing",

            "Deep Learning",

            "Cloud Computing",

            "Cyber Security",

            "Software Development",

            "Mobile App Development",

            "Flutter",

            "Java"
        ]


    # =========================================================================
    # MAIN EXTRACTION METHOD
    # =========================================================================

    def extract(self, text):
        """
        Extract all supported entities from user text.

        This is the main method used by chatbot.py.
        """

        entities = {}


        # ---------------------------------------------------------------------
        # Validate input
        # ---------------------------------------------------------------------

        if not isinstance(text, str):

            return entities


        text = text.strip()


        if not text:

            return entities


        # ---------------------------------------------------------------------
        # Extract Name
        # ---------------------------------------------------------------------

        name = self.extract_name(text)

        if name:

            entities["name"] = name


        # ---------------------------------------------------------------------
        # Extract Email
        # ---------------------------------------------------------------------

        email = self.extract_email(text)

        if email:

            entities["email"] = email


        # ---------------------------------------------------------------------
        # Extract Phone
        # ---------------------------------------------------------------------

        phone = self.extract_phone(text)

        if phone:

            entities["phone"] = phone


        # ---------------------------------------------------------------------
        # Extract College
        # ---------------------------------------------------------------------

        college = self.extract_college(text)

        if college:

            entities["college"] = college


        # ---------------------------------------------------------------------
        # Extract Degree
        # ---------------------------------------------------------------------

        degree = self.extract_degree(text)

        if degree:

            entities["degree"] = degree


        # ---------------------------------------------------------------------
        # Extract Skills
        # ---------------------------------------------------------------------

        skills = self.extract_skills(text)

        if skills:

            entities["skills"] = skills


        # ---------------------------------------------------------------------
        # Extract Internship Domain
        # ---------------------------------------------------------------------

        internship = self.extract_internship(text)

        if internship:

            entities["internship"] = internship


        return entities


    # =========================================================================
    # BACKWARD COMPATIBILITY
    # =========================================================================

    def extract_entities(self, text):
        """
        Backward-compatible method.

        Older code may use:

            extractor.extract_entities(text)

        New chatbot.py uses:

            extractor.extract(text)
        """

        return self.extract(text)


    # =========================================================================
    # NAME EXTRACTION
    # =========================================================================

    def extract_name(self, text):
        """
        Extract a person's name from common phrases.
        """

        patterns = [

            r"\bmy\s+name\s+is\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,4})\b",

            r"\bi\s+am\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,4})\b",

            r"\bi'm\s+([A-Za-z]+(?:\s+[A-Za-z]+){0,4})\b",

            r"\bname\s*[:\-]\s*([A-Za-z]+(?:\s+[A-Za-z]+){0,4})\b"

        ]


        for pattern in patterns:

            result = re.search(
                pattern,
                text,
                re.IGNORECASE
            )


            if result:

                name = result.group(1).strip()

                # -------------------------------------------------------------
                # Remove trailing sentence punctuation
                # -------------------------------------------------------------

                name = name.rstrip(".,!?;")


                if name:

                    return name


        return None


    # =========================================================================
    # EMAIL EXTRACTION
    # =========================================================================

    def extract_email(self, text):
        """
        Extract email address.
        """

        email_pattern = (
            r"\b[A-Za-z0-9._%+-]+"
            r"@[A-Za-z0-9.-]+"
            r"\.[A-Za-z]{2,}\b"
        )


        result = re.search(
            email_pattern,
            text
        )


        if result:

            return result.group(0).lower()


        return None


    # =========================================================================
    # PHONE EXTRACTION
    # =========================================================================

    def extract_phone(self, text):
        """
        Extract Indian 10-digit mobile numbers.

        Supported examples:

            9876543210
            +91 9876543210
            +91-9876543210
            91 9876543210
        """

        phone_pattern = (
            r"(?:\+91[\s\-]?)?"
            r"([6-9]\d{9})\b"
        )


        result = re.search(
            phone_pattern,
            text
        )


        if result:

            return result.group(1)


        return None


    # =========================================================================
    # COLLEGE EXTRACTION
    # =========================================================================

    def extract_college(self, text):
        """
        Extract college/institute names from common sentences.
        """

        patterns = [

            r"\bcollege\s+is\s+([A-Za-z0-9&.,'()\- ]+)",

            r"\bstudying\s+at\s+([A-Za-z0-9&.,'()\- ]+)",

            r"\bstudy(?:ing)?\s+in\s+([A-Za-z0-9&.,'()\- ]+)",

            r"\bfrom\s+([A-Za-z0-9&.,'()\- ]+college)",

            r"\bcollege\s*[:\-]\s*([A-Za-z0-9&.,'()\- ]+)"

        ]


        for pattern in patterns:

            result = re.search(
                pattern,
                text,
                re.IGNORECASE
            )


            if result:

                college = result.group(1).strip()


                # -------------------------------------------------------------
                # Remove sentence punctuation
                # -------------------------------------------------------------

                college = college.rstrip(".,!?;")


                if college:

                    return college


        return None


    # =========================================================================
    # DEGREE EXTRACTION
    # =========================================================================

    def extract_degree(self, text):
        """
        Detect the student's degree.
        """

        text_lower = text.lower()


        # ---------------------------------------------------------------------
        # Check longer phrases first.
        #
        # This prevents "Bachelor" from being selected before
        # "Bachelor of Engineering".
        # ---------------------------------------------------------------------

        sorted_degrees = sorted(
            self.degree_keywords,
            key=len,
            reverse=True
        )


        for degree in sorted_degrees:

            if degree.lower() in text_lower:

                return degree


        return None


    # =========================================================================
    # SKILL EXTRACTION
    # =========================================================================

    def extract_skills(self, text):
        """
        Detect all known technical skills.
        """

        text_lower = text.lower()

        found_skills = []


        # ---------------------------------------------------------------------
        # Check longer skills first.
        # ---------------------------------------------------------------------

        sorted_skills = sorted(
            self.skill_keywords,
            key=len,
            reverse=True
        )


        for skill in sorted_skills:

            skill_lower = skill.lower()


            # -------------------------------------------------------------
            # Special handling for short skills
            # -------------------------------------------------------------

            if skill_lower in [
                "c",
                "c++",
                "c#"
            ]:

                pattern = (
                    r"(?<![a-zA-Z0-9])"
                    + re.escape(skill_lower)
                    + r"(?![a-zA-Z0-9])"
                )

                found = re.search(
                    pattern,
                    text_lower
                )

                if found:

                    found_skills.append(skill)

            else:

                if skill_lower in text_lower:

                    found_skills.append(skill)


        # ---------------------------------------------------------------------
        # Remove duplicates while preserving order
        # ---------------------------------------------------------------------

        unique_skills = []

        for skill in found_skills:

            if skill not in unique_skills:

                unique_skills.append(skill)


        if unique_skills:

            return unique_skills


        return None


    # =========================================================================
    # INTERNSHIP DOMAIN EXTRACTION
    # =========================================================================

    def extract_internship(self, text):
        """
        Detect the internship domain requested by the student.
        """

        text_lower = text.lower()


        # ---------------------------------------------------------------------
        # Check longer domains first.
        # ---------------------------------------------------------------------

        sorted_domains = sorted(
            self.internship_keywords,
            key=len,
            reverse=True
        )


        for internship in sorted_domains:

            internship_lower = internship.lower()


            if internship_lower in text_lower:

                return internship


        return None


# =============================================================================
# TESTING
# =============================================================================

if __name__ == "__main__":

    extractor = EntityExtractor()


    message = """
    My name is Himanshu Chavda.
    My email is himanshu@gmail.com.
    My phone number is 9876543210.
    I am studying BE Computer Engineering
    at ABC Engineering College.
    I know Python, Machine Learning and SQL.
    I want an AI internship.
    """


    result = extractor.extract(message)


    print("\nExtracted Entities:")
    print("-------------------")


    for key, value in result.items():

        print(
            f"{key}: {value}"
        )