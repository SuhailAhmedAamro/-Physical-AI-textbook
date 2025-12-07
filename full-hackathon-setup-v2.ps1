# ------------------------------------------
# Ultimate Hackathon Full Setup Script v2
# One-Click Prototype Ready
# ------------------------------------------

# Step 0: Set project root
$projectDir = "D:\Hackthoon-Q4\hackathon-book"
cd $projectDir

# -----------------------------
# 1️⃣ Create main folders
# -----------------------------
$folders = @(
    "docs",
    "rag-backend",
    "agents",
    "personalization_system",
    "frontend",
    "docusaurus_config"
)
foreach ($f in $folders) {
    $path = Join-Path $projectDir $f
    if (-Not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path | Out-Null
        Write-Host "✅ Created folder: $f"
    } else {
        Write-Host "⚡ Folder already exists: $f"
    }
}

# -----------------------------
# 2️⃣ Setup backend virtual environment
# -----------------------------
$backendDir = "$projectDir\rag-backend"
cd $backendDir

$venvDir = "$backendDir\rag-env"
if (-Not (Test-Path $venvDir)) {
    python -m venv rag-env
    Write-Host "✅ Virtual environment created at $venvDir"
} else {
    Write-Host "⚡ Virtual environment already exists"
}

# Activate virtual environment
& "$venvDir\Scripts\activate.ps1"

# Upgrade pip
python -m pip install --upgrade pip

# Install compatible torch (CPU)
pip install torch==2.9.1 torchvision==0.15.2 torchaudio==2.0.2

# Fix requirements.txt (replace torch==2.1.1 if exists)
$reqFile = "$backendDir\requirements.txt"
if (Test-Path $reqFile) {
    (Get-Content $reqFile) -replace "torch==2\.1\.1", "torch==2.9.1" | Set-Content $reqFile
    Write-Host "✅ requirements.txt fixed"
    pip install -r $reqFile --use-deprecated=legacy-resolver
    Write-Host "✅ Backend dependencies installed"
} else {
    Write-Host "⚠ requirements.txt not found, skipping"
}

# Verify Qdrant client
try {
    python -c "import qdrant_client; print('✅ Qdrant client installed successfully')"
} catch {
    Write-Host "❌ Qdrant client installation failed"
}

# -----------------------------
# 3️⃣ Auto-Init Qdrant Database
# -----------------------------
Write-Host "🔄 Initializing Qdrant database..."
# Assume Qdrant is running locally or start it (if Docker available)
# For simplicity, initialize collection via Python script
$initScript = @"
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

client = QdrantClient(host="localhost", port=6333)
client.recreate_collection(
    collection_name="hackathon_collection",
    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
)
print("✅ Qdrant collection initialized")
"@

$initScript | Out-File -FilePath "$backendDir\init_qdrant.py" -Encoding UTF8
python "$backendDir\init_qdrant.py"
Remove-Item "$backendDir\init_qdrant.py"

# -----------------------------
# 4️⃣ Create Sample Agent File
# -----------------------------
$sampleAgentPath = "$backendDir\agents\sample_agent.py"
if (-Not (Test-Path $sampleAgentPath)) {
    $sampleAgentCode = @"
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class SampleAgent:
    def __init__(self):
        self.name = "Sample Hackathon Agent"

    def process_query(self, query: str) -> Dict[str, Any]:
        # Sample processing logic
        response = {
            "answer": f"Sample response for: {query}",
            "confidence": 0.8,
            "sources": ["Sample Source"]
        }
        logger.info(f"Processed query: {query}")
        return response

    def generate_content(self, topic: str) -> str:
        return f"Generated content for topic: {topic}"
"@
    $sampleAgentCode | Out-File -FilePath $sampleAgentPath -Encoding UTF8
    Write-Host "✅ Sample agent created: sample_agent.py"
} else {
    Write-Host "⚡ Sample agent already exists"
}

# -----------------------------
# 5️⃣ Frontend Setup (React + Docusaurus)
# -----------------------------
$frontendDir = "$projectDir\frontend"
cd $frontendDir

if (-Not (Test-Path "$frontendDir\package.json")) {
    Write-Host "ℹ Creating frontend React + Docusaurus project"
    npx create-react-app . --template cra-template
    npm install @docusaurus/core @docusaurus/preset-classic
    Write-Host "✅ Frontend + Docusaurus initialized"
} else {
    Write-Host "⚡ Frontend already initialized"
}

# Pre-fill Chatbot Widget
$chatbotPath = "$projectDir\src\components\ChatbotWidget.jsx"
if (-Not (Test-Path $chatbotPath)) {
    $chatbotCode = @"
import React, { useState } from 'react';
import './ChatbotWidget.css';

const ChatbotWidget = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { text: input, sender: 'user' };
    setMessages([...messages, userMessage]);

    // Simulate API call to backend
    const response = await fetch('http://localhost:8000/api/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: input }),
    });
    const data = await response.json();

    const botMessage = { text: data.answer, sender: 'bot' };
    setMessages(prev => [...prev, botMessage]);
    setInput('');
  };

  return (
    <div className="chatbot-widget">
      <div className="chat-window">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.sender}`}>
            {msg.text}
          </div>
        ))}
      </div>
      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
        placeholder="Ask me anything..."
      />
      <button onClick={sendMessage}>Send</button>
    </div>
  );
};

export default ChatbotWidget;
"@
    $chatbotCode | Out-File -FilePath $chatbotPath -Encoding UTF8
    Write-Host "✅ Chatbot widget pre-filled"
} else {
    Write-Host "⚡ Chatbot widget already exists"
}

# Pre-fill Urdu Translation Button
$urduButtonPath = "$projectDir\personalizer\UrduTranslationButton.jsx"
if (-Not (Test-Path $urduButtonPath)) {
    $urduButtonCode = @"
import React, { useState } from 'react';

const UrduTranslationButton = ({ text, onTranslate }) => {
  const [translated, setTranslated] = useState(false);

  const handleTranslate = async () => {
    // Simulate translation API call
    const translatedText = `ترجمہ: ${text}`; // Placeholder Urdu translation
    onTranslate(translatedText);
    setTranslated(true);
  };

  return (
    <button onClick={handleTranslate} disabled={translated}>
      {translated ? 'Translated to Urdu' : 'Translate to Urdu'}
    </button>
  );
};

export default UrduTranslationButton;
"@
    $urduButtonCode | Out-File -FilePath $urduButtonPath -Encoding UTF8
    Write-Host "✅ Urdu translation button pre-filled"
} else {
    Write-Host "⚡ Urdu button already exists"
}

# Create placeholder components/files
$files = @(
    "$backendDir\auth_skeleton.py",
    "$projectDir\docusaurus_config\sidebars.js"
)
foreach ($file in $files) {
    if (-Not (Test-Path $file)) {
        New-Item -ItemType File -Path $file | Out-Null
        Write-Host "✅ Created file: $(Split-Path $file -Leaf)"
    } else {
        Write-Host "⚡ File already exists: $(Split-Path $file -Leaf)"
    }
}

# Install npm dependencies
npm install

# -----------------------------
# 6️⃣ Final Instructions
# -----------------------------
Write-Host "🎉 Hackathon Full Setup v2 Complete! Prototype Ready!"
Write-Host "💡 Next steps:"
Write-Host "1. Ensure Qdrant is running: docker run -p 6333:6333 qdrant/qdrant (if using Docker)"
Write-Host "2. Activate backend: $venvDir\Scripts\activate.ps1"
Write-Host "3. Start backend server: uvicorn main:app --reload"
Write-Host "4. Start frontend: npm start"
Write-Host "5. Access Docusaurus at http://localhost:3000"
Write-Host "6. Chatbot widget integrated in frontend"
