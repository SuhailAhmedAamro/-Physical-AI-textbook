#!/usr/bin/env python3
"""
Setup script for Physical AI Textbook RAG Backend
Initializes the vector database and loads textbook content
"""

import os
import sys
from dotenv import load_dotenv
from agents.rag_builder_agent import RAGBuilderAgent
from agents.loader.load_book import BookLoader

def main():
    print("🚀 Setting up Physical AI Textbook RAG Backend...")

    # Load environment variables
    load_dotenv()

    # Check required environment variables
    required_vars = ['OPENAI_API_KEY', 'QDRANT_API_KEY', 'QDRANT_URL']
    missing_vars = [var for var in required_vars if not os.getenv(var)]

    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please check your .env file")
        sys.exit(1)

    print("✅ Environment variables loaded")

    # Initialize RAG Builder Agent
    print("🔧 Initializing RAG Builder Agent...")
    rag_agent = RAGBuilderAgent()

    # Setup collection
    print("📚 Setting up vector database collection...")
    if not rag_agent.setup_collection():
        print("❌ Failed to setup collection")
        sys.exit(1)

    print("✅ Collection created successfully")

    # Load textbook content
    print("📖 Loading textbook content...")
    docs_path = os.path.join(os.path.dirname(__file__), "..", "docs")
    if not os.path.exists(docs_path):
        print(f"⚠️  Docs path not found: {docs_path}")
        print("Creating sample content for testing...")

        # Create sample docs directory with basic content
        os.makedirs(docs_path, exist_ok=True)

        sample_content = """
# Introduction to Physical AI & Robotics

Physical AI combines artificial intelligence with physical systems, enabling robots to perceive, reason, and act in the real world.

## Key Concepts

### ROS2 (Robot Operating System 2)
ROS2 is a flexible framework for writing robot software. It provides tools and libraries to help software developers create complex and robust robot behavior across a wide variety of robotic platforms.

### Gazebo Simulation
Gazebo is a 3D dynamic simulator with the ability to accurately and efficiently simulate populations of robots in complex indoor and outdoor environments.

### NVIDIA Isaac
NVIDIA Isaac™ platform delivers scalable, end-to-end robotics AI, from training to deployment, for industrial and service robots.

### Vision-Language-Action (VLA)
Vision-Language-Action models combine computer vision, natural language processing, and action planning to enable robots to understand and execute complex tasks.
"""

        with open(os.path.join(docs_path, "intro.md"), "w") as f:
            f.write(sample_content)

        print("✅ Sample content created")

    # Load and index content
    if not rag_agent.load_textbook_content(docs_path):
        print("❌ Failed to load textbook content")
        sys.exit(1)

    print("✅ Textbook content loaded and indexed")

    # Verify setup
    collection_info = rag_agent.get_collection_info()
    if collection_info.get('status') == 'ready':
        print(f"✅ Setup complete! Collection has {collection_info.get('vectors_count', 0)} vectors")
    else:
        print("⚠️  Setup completed but collection status is not ready")

    print("\n🎉 Physical AI Textbook RAG Backend is ready!")
    print("\nTo start the server:")
    print("  python main.py")
    print("\nTo test the API:")
    print("  curl http://localhost:8000/api/health")

if __name__ == "__main__":
    main()
