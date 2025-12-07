"""
Code Generator Agent for creating ROS2, Python, and robotics code
"""

import openai
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class CodeGeneratorAgent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
        self.model = "gpt-4-turbo-preview"

    def generate_ros2_node(self, node_type: str, functionality: str) -> str:
        """Generate ROS2 node code"""

        prompt = f"""
        Create a ROS2 {node_type} node in Python with the following functionality:
        {functionality}

        Requirements:
        - Use rclpy library
        - Include proper error handling
        - Add comments explaining the code
        - Follow ROS2 best practices
        - Include launch file if needed

        Generate complete, runnable code.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert ROS2 developer creating educational code examples."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.4
        )

        return response.choices[0].message.content

    def generate_urdf_model(self, robot_type: str, specifications: Dict) -> str:
        """Generate URDF model for robots"""

        prompt = f"""
        Create a URDF (Unified Robot Description Format) file for a {robot_type} robot.

        Specifications: {specifications}

        Requirements:
        - Include links and joints
        - Add visual and collision elements
        - Include inertial properties
        - Make it compatible with Gazebo
        - Add proper comments

        Generate complete URDF XML.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are creating URDF models for robotic simulation."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.3
        )

        return response.choices[0].message.content

    def generate_python_agent(self, agent_type: str, capabilities: List[str]) -> str:
        """Generate Python agent code for robotics tasks"""

        prompt = f"""
        Create a Python class for a {agent_type} agent with these capabilities:
        {', '.join(capabilities)}

        Requirements:
        - Use object-oriented design
        - Include proper error handling
        - Add docstrings and comments
        - Make it modular and reusable
        - Include example usage

        Generate complete Python code.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are creating Python agents for robotics applications."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1500,
            temperature=0.5
        )

        return response.choices[0].message.content

    def generate_fastapi_endpoint(self, endpoint_name: str, functionality: str) -> str:
        """Generate FastAPI endpoint code"""

        prompt = f"""
        Create a FastAPI endpoint for: {endpoint_name}

        Functionality: {functionality}

        Requirements:
        - Use Pydantic models for request/response
        - Include proper error handling
        - Add API documentation
        - Include validation
        - Make it RESTful

        Generate complete FastAPI code.
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are creating FastAPI endpoints for robotics applications."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1200,
            temperature=0.4
        )

        return response.choices[0].message.content

    def review_code(self, code: str, language: str) -> Dict:
        """Review generated code for quality and best practices"""

        prompt = f"""
        Review this {language} code for robotics applications:

        ```{language}
        {code}
        ```

        Provide feedback on:
        - Code quality and structure
        - Best practices compliance
        - Performance considerations
        - Security aspects
        - Suggestions for improvement
        """

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a senior code reviewer for robotics software."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.3
        )

        return {
            "review": response.choices[0].message.content,
            "approved": True  # Simple approval logic
        }
