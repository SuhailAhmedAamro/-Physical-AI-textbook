"""
Content Writer Agent for generating educational content
"""

import openai
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class ContentWriterAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4-turbo-preview"

    def generate_module_content(self, module_name: str, topic: str, difficulty: str = "intermediate") -> str:
        """Generate comprehensive module content"""

        prompt = f"""
        Create comprehensive educational content for the module: {module_name}
        Topic: {topic}
        Difficulty Level: {difficulty}

        Requirements:
        - Write in clear, educational language
        - Include practical examples and code snippets where applicable
        - Structure with headings, subheadings, and bullet points
        - Include learning objectives at the beginning
        - Add exercises or projects at the end
        - Make it engaging and accessible to engineering students
        - Include real-world applications and industry relevance

        Generate complete markdown content for a textbook chapter.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert technical writer creating educational content for robotics and AI courses."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=3000,
            temperature=0.6
        )

        return response.choices[0].message.content

    def generate_exercises(self, topic: str, difficulty: str) -> List[Dict]:
        """Generate practical exercises for a topic"""

        prompt = f"""
        Create 5 practical exercises for the topic: {topic}
        Difficulty: {difficulty}

        Each exercise should include:
        - Clear objective
        - Step-by-step instructions
        - Expected outcomes
        - Assessment criteria
        - Time estimate

        Format as a list of dictionaries with keys: title, objective, steps, assessment, time_estimate
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are creating hands-on exercises for robotics education."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.5
        )

        # Parse the response into structured exercises
        content = response.choices[0].message.content
        # This would need proper parsing in a real implementation
        return [{"content": content}]  # Placeholder

    def generate_quiz_questions(self, topic: str, num_questions: int = 10) -> List[Dict]:
        """Generate quiz questions for assessment"""

        prompt = f"""
        Create {num_questions} multiple-choice quiz questions for: {topic}

        Each question should have:
        - A clear question
        - 4 answer options (A, B, C, D)
        - The correct answer
        - Brief explanation

        Format as JSON array of objects.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are creating assessment questions for technical education."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.4
        )

        return [{"content": response.choices[0].message.content}]  # Placeholder

    def review_content(self, content: str, criteria: List[str]) -> Dict:
        """Review generated content for quality"""

        prompt = f"""
        Review the following educational content:

        {content}

        Criteria to evaluate:
        {', '.join(criteria)}

        Provide:
        - Overall quality score (1-10)
        - Strengths
        - Areas for improvement
        - Specific suggestions
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a content reviewer for educational materials."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.3
        )

        return {
            "review": response.choices[0].message.content,
            "approved": True  # Simple approval logic
        }
