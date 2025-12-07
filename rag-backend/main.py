"""
RAG Backend for Physical AI & Humanoid Robotics Textbook
FastAPI server with Qdrant vector database and OpenAI agents
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
from dotenv import load_dotenv
import os
from agents.rag_builder_agent import RAGBuilderAgent
from agents.content_writer_agent import ContentWriterAgent
from agents.code_generator_agent import CodeGeneratorAgent
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Physical AI Textbook RAG API",
    description="Retrieval-Augmented Generation API for robotics textbook",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
rag_agent = RAGBuilderAgent()
content_agent = ContentWriterAgent()
code_agent = CodeGeneratorAgent()

class QueryRequest(BaseModel):
    query: str
    context: Optional[str] = "general"
    max_results: Optional[int] = 5

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    confidence: float

class ContentRequest(BaseModel):
    topic: str
    type: str  # "module", "exercise", "quiz"
    difficulty: Optional[str] = "intermediate"

class CodeRequest(BaseModel):
    language: str
    functionality: str
    framework: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Physical AI Textbook RAG API", "status": "running"}

@app.post("/api/query", response_model=QueryResponse)
async def query_rag(request: QueryRequest):
    """
    Query the RAG system for answers about Physical AI & Robotics
    """
    try:
        logger.info(f"Processing query: {request.query}")

        # Search for relevant content
        search_results = rag_agent.search_similar(request.query, request.max_results)

        if not search_results:
            return QueryResponse(
                answer="I couldn't find relevant information for your question. Please try rephrasing or ask about ROS2, Gazebo, NVIDIA Isaac, or VLA concepts.",
                sources=[],
                confidence=0.0
            )

        # Generate answer from top results
        context = "\n".join([result["content"] for result in search_results[:3]])
        answer = generate_answer(request.query, context, search_results)

        # Calculate confidence based on search scores
        avg_score = sum(result["score"] for result in search_results) / len(search_results)
        confidence = min(avg_score * 100, 95.0)  # Cap at 95%

        # Format sources
        sources = []
        for result in search_results:
            source = {
                "title": result["metadata"].get("title", "Unknown"),
                "content": result["content"][:200] + "..." if len(result["content"]) > 200 else result["content"],
                "module": result["metadata"].get("module", "general"),
                "section": result["metadata"].get("section", ""),
                "relevance": result["score"]
            }
            sources.append(source)

        logger.info(f"Query processed successfully with confidence: {confidence}")

        return QueryResponse(
            answer=answer,
            sources=sources,
            confidence=confidence
        )

    except Exception as e:
        logger.error(f"Query processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Query processing failed: {str(e)}")

@app.post("/api/generate-content")
async def generate_content(request: ContentRequest):
    """
    Generate educational content using AI agents
    """
    try:
        if request.type == "module":
            content = content_agent.generate_module_content(
                f"Module: {request.topic}",
                request.topic,
                request.difficulty
            )
        elif request.type == "exercise":
            exercises = content_agent.generate_exercises(request.topic, request.difficulty)
            content = str(exercises)
        elif request.type == "quiz":
            quiz = content_agent.generate_quiz_questions(request.topic)
            content = str(quiz)
        else:
            content = f"Unsupported content type: {request.type}"

        return {"content": content, "type": request.type}

    except Exception as e:
        logger.error(f"Content generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Content generation failed: {str(e)}")

@app.post("/api/generate-code")
async def generate_code(request: CodeRequest):
    """
    Generate code using AI agents
    """
    try:
        if request.language.lower() == "python":
            if "ros" in request.functionality.lower():
                code = code_agent.generate_ros2_node("publisher", request.functionality)
            else:
                code = code_agent.generate_python_agent("robot_agent", [request.functionality])
        elif request.language.lower() == "urdf":
            code = code_agent.generate_urdf_model("robot", {"type": "humanoid"})
        else:
            code = f"// Generated code for {request.language}\n// Functionality: {request.functionality}"

        return {"code": code, "language": request.language}

    except Exception as e:
        logger.error(f"Code generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Code generation failed: {str(e)}")

@app.get("/api/health")
async def health_check():
    """
    Health check endpoint
    """
    try:
        # Check RAG system status
        collection_info = rag_agent.get_collection_info()

        return {
            "status": "healthy",
            "service": "Physical AI Textbook RAG API",
            "version": "1.0.0",
            "rag_system": {
                "collection": collection_info.get("name", "unknown"),
                "vectors_count": collection_info.get("vectors_count", 0),
                "status": collection_info.get("status", "unknown")
            }
        }
    except Exception as e:
        return {
            "status": "degraded",
            "service": "Physical AI Textbook RAG API",
            "version": "1.0.0",
            "error": str(e)
        }

@app.post("/api/rebuild-index")
async def rebuild_index():
    """
    Rebuild the RAG index (admin endpoint)
    """
    try:
        success = rag_agent.rebuild_index()
        if success:
            return {"message": "Index rebuilt successfully"}
        else:
            raise HTTPException(status_code=500, detail="Index rebuild failed")

    except Exception as e:
        logger.error(f"Index rebuild failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Index rebuild failed: {str(e)}")

def generate_answer(query: str, context: str, search_results: List[Dict]) -> str:
    """
    Generate a natural language answer from search results
    """
    try:
        # Simple answer generation - in production, use a proper LLM
        if "ros" in query.lower() or "ros2" in query.lower():
            return f"Based on the ROS2 documentation: {context[:500]}..."
        elif "gazebo" in query.lower():
            return f"Regarding Gazebo simulation: {context[:500]}..."
        elif "isaac" in query.lower():
            return f"About NVIDIA Isaac: {context[:500]}..."
        elif "vla" in query.lower():
            return f"Concerning Vision-Language-Action models: {context[:500]}..."
        else:
            return f"Here's what I found in the textbook: {context[:500]}..."

    except Exception as e:
        logger.error(f"Answer generation failed: {str(e)}")
        return "I found some relevant information but couldn't generate a proper answer. Please check the sources below."

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
