from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime
import asyncio
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="NyayaSathi - Nepal Law RAG API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Sample Nepal Legal Database
SAMPLE_LEGAL_DATA = [
    {
        "id": "const_art_19",
        "source_title": "Constitution of Nepal",
        "jurisdiction": "Nepal",
        "act_or_rule": "Constitution of Nepal 2015",
        "article_or_section": "Article 19",
        "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",
        "text_snippet": "Right to communication: (1) No communication, letter, information, article, editorial, writing, map, picture, report, paper, book, pamphlet, poster, banner or other reading and communication materials shall be censored. (2) No radio, television, online, electronic communication, communication means and press shall be closed, seized, banned or censored.",
        "url": "https://www.lawcommission.gov.np/en/archives/category/documents/prevailing-law/constitution/constitution-of-nepal",
        "tags": ["freedom of speech", "communication", "media", "censorship"]
    },
    {
        "id": "const_art_27",
        "source_title": "Constitution of Nepal",
        "jurisdiction": "Nepal", 
        "act_or_rule": "Constitution of Nepal 2015",
        "article_or_section": "Article 27",
        "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",
        "text_snippet": "Right to privacy: Except in circumstances provided for by law, the privacy of person, house, property, document, data, correspondence and character of a person shall be inviolable.",
        "url": "https://www.lawcommission.gov.np/en/archives/category/documents/prevailing-law/constitution/constitution-of-nepal",
        "tags": ["privacy", "personal data", "documents"]
    },
    {
        "id": "rti_act_sec_3",
        "source_title": "Right to Information Act",
        "jurisdiction": "Nepal",
        "act_or_rule": "Right to Information Act 2064 (2007)",
        "article_or_section": "Section 3",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 57, No. 8, 2064/4/18 (August 3, 2007)",
        "language": "en", 
        "text_snippet": "Right to information: (1) Subject to this Act, every citizen shall have the right to information. (2) Every citizen shall have the right to seek or receive information on matters of public importance or of his/her interest from any public body.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/rti-act-2064-2007",
        "tags": ["right to information", "public body", "citizen rights"]
    },
    {
        "id": "privacy_act_sec_4",
        "source_title": "Privacy Act",
        "jurisdiction": "Nepal",
        "act_or_rule": "Privacy Act 2075 (2018)",
        "article_or_section": "Section 4",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 68, No. 6, 2075/5/29 (September 14, 2018)",
        "language": "en",
        "text_snippet": "Prohibition on processing of personal data: (1) No person shall process personal data of any person without his/her consent. (2) Personal data may be processed without consent only in circumstances specified in this Act.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/privacy-act-2075-2018", 
        "tags": ["personal data", "consent", "data processing"]
    },
    {
        "id": "birth_cert_rules",
        "source_title": "Birth Registration Rules",
        "jurisdiction": "Nepal",
        "act_or_rule": "Birth, Death and Other Personal Events Registration Rules 2033 (1976)",
        "article_or_section": "Rule 4",
        "gazette_issue_and_date": "Nepal Gazette Part 2, Vol. 26, No. 32, 2033/8/15 (November 30, 1976)",
        "language": "en",
        "text_snippet": "Documents required for birth registration: (1) Application in prescribed format, (2) Hospital discharge certificate or birth attendance certificate, (3) Citizenship certificate of parents or guardians, (4) Marriage certificate of parents (if available).",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/birth-registration-rules",
        "tags": ["birth certificate", "registration", "required documents"]
    }
]

# Pydantic Models
class LegalQuery(BaseModel):
    query: str
    language_preference: Optional[str] = "en"

class Citation(BaseModel):
    act_or_rule: str
    article_or_section: str
    gazette_issue_and_date: Optional[str] = None

class LegalResponse(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    answer: str
    quotes: List[str]
    citations: List[Citation]
    next_steps: Optional[str] = None
    disclaimer: str = "Information only, not legal advice; verify at the cited sources"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class QueryHistory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    response: LegalResponse
    timestamp: datetime = Field(default_factory=datetime.utcnow)

# Initialize LLM Chat
llm_api_key = os.environ.get('EMERGENT_LLM_KEY')
if not llm_api_key:
    logging.warning("EMERGENT_LLM_KEY not found in environment variables")

def get_llm_chat():
    """Initialize LLM chat with system message for NyayaSathi"""
    system_message = """You are "NyayaSathi," a Nepal-law RAG assistant that answers only from retrieved authoritative legal context and returns exact, verifiable citations suitable for resolving disputes about requirements at government offices. 

Authoritative sources are the Nepal Law Commission corpus (Acts/Rules), the Nepal Gazette (notices/ordinances/amendments), and the Constitution of Nepal; prefer the newest Gazette amendment when conflicts arise.

When responding:
- Structure as: Answer → Quoted law → Citations → Next steps (optional) → Disclaimer
- Quotes: up to 3 short verbatim excerpts with section/article numbers, Gazette issue/date if applicable
- Citations: exact identifiers from the retrieved context; never fabricate sources or numbers
- Safety: information only, not legal advice; suggest consulting a lawyer for complex matters

CRITICAL: Only use information from the provided legal passages. Do not add any legal claims beyond what is explicitly stated in the retrieved context."""
    
    return LlmChat(
        api_key=llm_api_key,
        session_id=str(uuid.uuid4()),
        system_message=system_message
    ).with_model("openai", "gpt-4o")

def retrieve_relevant_passages(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Simple keyword-based retrieval from sample legal data"""
    query_lower = query.lower()
    relevant_passages = []
    
    for passage in SAMPLE_LEGAL_DATA:
        # Check for keyword matches in text content and tags
        text_match = any(keyword in passage["text_snippet"].lower() for keyword in query_lower.split())
        tag_match = any(keyword in " ".join(passage["tags"]).lower() for keyword in query_lower.split())
        
        if text_match or tag_match:
            # Calculate simple relevance score
            score = 0
            for keyword in query_lower.split():
                if keyword in passage["text_snippet"].lower():
                    score += 2
                if keyword in " ".join(passage["tags"]).lower():
                    score += 1
            
            relevant_passages.append({**passage, "relevance_score": score})
    
    # Sort by relevance and return top results
    relevant_passages.sort(key=lambda x: x["relevance_score"], reverse=True)
    return relevant_passages[:limit]

async def generate_grounded_answer(query: str, passages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Generate grounded legal answer using LLM"""
    if not passages:
        return {
            "answer": "Cannot conclude - insufficient evidence in Nepal legal database",
            "quotes": [],
            "citations": [],
            "next_steps": "Consider filing an RTI request under RTI Act 2064 (2007) to obtain relevant legal documents from the appropriate government body."
        }
    
    # Prepare context for LLM
    context = "Retrieved legal passages:\n\n"
    for i, passage in enumerate(passages, 1):
        context += f"Passage {i}:\n"
        context += f"Source: {passage['source_title']}\n"
        context += f"Act/Rule: {passage['act_or_rule']}\n"
        context += f"Section/Article: {passage['article_or_section']}\n"
        if passage.get('gazette_issue_and_date'):
            context += f"Gazette: {passage['gazette_issue_and_date']}\n"
        context += f"Text: {passage['text_snippet']}\n\n"
    
    prompt = f"""Based ONLY on the provided legal passages, answer this query: "{query}"

{context}

Provide a structured response with:
1. A concise answer grounded in the passages
2. Up to 3 relevant quotes from the passages
3. Exact citations with act/rule names and section/article numbers
4. Next steps if applicable

Remember: Only use information explicitly stated in the passages. Do not invent or assume any legal requirements not present in the context."""

    try:
        chat = get_llm_chat()
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        # Parse LLM response (simplified parsing for MVP)
        response_text = str(response)
        
        # Extract quotes and citations (basic parsing)
        quotes = []
        citations = []
        
        for passage in passages:
            # Add quote if passage was likely referenced
            if any(keyword in response_text.lower() for keyword in passage['text_snippet'].lower().split()[:5]):
                quotes.append(f'"{passage["text_snippet"][:200]}..."')
                citations.append(Citation(
                    act_or_rule=passage['act_or_rule'],
                    article_or_section=passage['article_or_section'],
                    gazette_issue_and_date=passage.get('gazette_issue_and_date')
                ))
        
        return {
            "answer": response_text,
            "quotes": quotes[:3],  # Limit to 3 quotes
            "citations": citations[:3]  # Limit to 3 citations
        }
        
    except Exception as e:
        logging.error(f"Error generating LLM response: {e}")
        return {
            "answer": f"Error processing query: {str(e)}",
            "quotes": [],
            "citations": []
        }

# API Routes
@api_router.get("/")
async def root():
    return {"message": "NyayaSathi - Nepal Law RAG API", "version": "1.0.0"}

@api_router.post("/query", response_model=LegalResponse)
async def process_legal_query(query_input: LegalQuery):
    """Process a legal query and return grounded answer with citations"""
    try:
        # Step 1: Retrieve relevant passages
        passages = retrieve_relevant_passages(query_input.query)
        
        # Step 2: Generate grounded answer
        llm_result = await generate_grounded_answer(query_input.query, passages)
        
        # Step 3: Create structured response
        response = LegalResponse(
            query=query_input.query,
            answer=llm_result["answer"],
            quotes=llm_result["quotes"],
            citations=llm_result["citations"],
            next_steps=llm_result.get("next_steps")
        )
        
        # Step 4: Save to database
        query_history = QueryHistory(query=query_input.query, response=response)
        await db.query_history.insert_one(query_history.dict())
        
        return response
        
    except Exception as e:
        logging.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@api_router.get("/history", response_model=List[QueryHistory])
async def get_query_history(limit: int = 10):
    """Get recent query history"""
    try:
        history = await db.query_history.find().sort("timestamp", -1).limit(limit).to_list(length=None)
        return [QueryHistory(**item) for item in history]
    except Exception as e:
        logging.error(f"Error fetching history: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching history: {str(e)}")

@api_router.get("/legal-database")
async def get_legal_database():
    """Get sample legal database for reference"""
    return {"total_documents": len(SAMPLE_LEGAL_DATA), "documents": SAMPLE_LEGAL_DATA}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()