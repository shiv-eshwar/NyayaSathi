from fastapi import FastAPI, APIRouter, HTTPException, UploadFile, File, Form
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
import uuid
from datetime import datetime
import asyncio
import json
import csv
import io
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI(title="NyayaSathi - Nepal Law RAG API with Document Management")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enhanced Legal Document Categories
LEGAL_DOMAINS = [
    "Constitutional Law", "Civil Law", "Criminal Law", "Administrative Law", 
    "Commercial Law", "Family Law", "Property Law", "Labor Law", "Tax Law",
    "Environmental Law", "Immigration Law", "International Law", "Human Rights",
    "Banking Law", "Insurance Law", "Intellectual Property", "Media Law",
    "Election Law", "Local Government", "Education Law", "Health Law"
]

DOCUMENT_TYPES = [
    "Constitution", "Act", "Rule", "Regulation", "Ordinance", "Notification",
    "Circular", "Directive", "Policy", "Supreme Court Decision", "High Court Decision",
    "Administrative Order", "Treaty", "Agreement", "Convention"
]

# Enhanced Legal Document Model
class LegalDocument(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_title: str
    jurisdiction: str = "Nepal"
    act_or_rule: str
    article_or_section: str
    gazette_issue_and_date: Optional[str] = None
    language: Literal["en", "ne", "mixed"] = "en"
    text_snippet: str
    url: Optional[str] = None
    tags: List[str] = []
    legal_domain: str  # Constitutional Law, Civil Law, etc.
    document_type: str  # Act, Rule, Regulation, etc.
    effective_date: Optional[str] = None
    status: Literal["active", "repealed", "amended"] = "active"
    parent_document: Optional[str] = None  # For amendments/rules under acts
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class LegalDocumentCreate(BaseModel):
    source_title: str
    act_or_rule: str
    article_or_section: str
    gazette_issue_and_date: Optional[str] = None
    language: Literal["en", "ne", "mixed"] = "en"
    text_snippet: str
    url: Optional[str] = None
    tags: List[str] = []
    legal_domain: str
    document_type: str
    effective_date: Optional[str] = None
    status: Literal["active", "repealed", "amended"] = "active"
    parent_document: Optional[str] = None

class BulkImportResult(BaseModel):
    total_documents: int
    imported_successfully: int
    errors: List[str]
    imported_ids: List[str]

# Enhanced Search Parameters
class SearchParams(BaseModel):
    query: Optional[str] = None
    legal_domain: Optional[str] = None
    document_type: Optional[str] = None
    status: Optional[str] = None
    language: Optional[str] = None
    tags: Optional[List[str]] = None
    limit: int = 10

# Sample Enhanced Legal Database
SAMPLE_LEGAL_DATA = [
    # Constitutional Law Documents  
    {
        "source_title": "Constitution of Nepal",
        "act_or_rule": "Constitution of Nepal 2015",
        "article_or_section": "Article 19",
        "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",
        "text_snippet": "Right to communication: (1) No communication, letter, information, article, editorial, writing, map, picture, report, paper, book, pamphlet, poster, banner or other reading and communication materials shall be censored. (2) No radio, television, online, electronic communication, communication means and press shall be closed, seized, banned or censored.",
        "url": "https://www.lawcommission.gov.np/en/archives/category/documents/prevailing-law/constitution/constitution-of-nepal",
        "tags": ["freedom of speech", "communication", "media", "censorship"],
        "legal_domain": "Constitutional Law",
        "document_type": "Constitution",
        "effective_date": "2015-09-20",
        "status": "active"
    },
    {
        "source_title": "Constitution of Nepal",
        "act_or_rule": "Constitution of Nepal 2015",
        "article_or_section": "Article 27",
        "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",
        "text_snippet": "Right to privacy: Except in circumstances provided for by law, the privacy of person, house, property, document, data, correspondence and character of a person shall be inviolable.",
        "url": "https://www.lawcommission.gov.np/en/archives/category/documents/prevailing-law/constitution/constitution-of-nepal",
        "tags": ["privacy", "personal data", "documents"],
        "legal_domain": "Constitutional Law",
        "document_type": "Constitution",
        "effective_date": "2015-09-20",
        "status": "active"
    },
    {
        "source_title": "Constitution of Nepal",
        "act_or_rule": "Constitution of Nepal 2015",
        "article_or_section": "Article 51",
        "gazette_issue_and_date": "Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",
        "text_snippet": "Policies of the State: (1) The State shall, subject to the provisions of this Constitution, pursue policies which will help promote the welfare of the people by establishing a just society based on proportional inclusive and participatory principles in order to ensure economic equality, prosperity and social justice.",
        "url": "https://www.lawcommission.gov.np/en/archives/category/documents/prevailing-law/constitution/constitution-of-nepal",
        "tags": ["state policy", "social justice", "economic equality"],
        "legal_domain": "Constitutional Law",
        "document_type": "Constitution",
        "effective_date": "2015-09-20",
        "status": "active"
    },
    
    # Administrative Law Documents
    {
        "source_title": "Right to Information Act",
        "act_or_rule": "Right to Information Act 2064 (2007)",
        "article_or_section": "Section 3",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 57, No. 8, 2064/4/18 (August 3, 2007)",
        "language": "en",
        "text_snippet": "Right to information: (1) Subject to this Act, every citizen shall have the right to information. (2) Every citizen shall have the right to seek or receive information on matters of public importance or of his/her interest from any public body.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/rti-act-2064-2007",
        "tags": ["right to information", "public body", "citizen rights"],
        "legal_domain": "Administrative Law",
        "document_type": "Act",
        "effective_date": "2007-08-03",
        "status": "active"
    },
    {
        "source_title": "Right to Information Act",
        "act_or_rule": "Right to Information Act 2064 (2007)",
        "article_or_section": "Section 5",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 57, No. 8, 2064/4/18 (August 3, 2007)",
        "language": "en",
        "text_snippet": "Information to be provided: (1) Every public body shall, within twenty-one days of the receipt of an application, provide the information sought by the applicant. (2) If the information sought is related to the life and liberty of a person, such information shall be provided within twenty-four hours.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/rti-act-2064-2007",
        "tags": ["information provision", "timeline", "emergency information"],
        "legal_domain": "Administrative Law",
        "document_type": "Act",
        "effective_date": "2007-08-03",
        "status": "active"
    },
    
    # Privacy and Data Protection
    {
        "source_title": "Privacy Act",
        "act_or_rule": "Privacy Act 2075 (2018)",
        "article_or_section": "Section 4",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 68, No. 6, 2075/5/29 (September 14, 2018)",
        "language": "en",
        "text_snippet": "Prohibition on processing of personal data: (1) No person shall process personal data of any person without his/her consent. (2) Personal data may be processed without consent only in circumstances specified in this Act.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/privacy-act-2075-2018",
        "tags": ["personal data", "consent", "data processing"],
        "legal_domain": "Administrative Law",
        "document_type": "Act",
        "effective_date": "2018-09-14",
        "status": "active"
    },
    
    # Civil Registration
    {
        "source_title": "Birth Registration Rules",
        "act_or_rule": "Birth, Death and Other Personal Events Registration Rules 2033 (1976)",
        "article_or_section": "Rule 4",
        "gazette_issue_and_date": "Nepal Gazette Part 2, Vol. 26, No. 32, 2033/8/15 (November 30, 1976)",
        "language": "en",
        "text_snippet": "Documents required for birth registration: (1) Application in prescribed format, (2) Hospital discharge certificate or birth attendance certificate, (3) Citizenship certificate of parents or guardians, (4) Marriage certificate of parents (if available).",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/birth-registration-rules",
        "tags": ["birth certificate", "registration", "required documents"],
        "legal_domain": "Civil Law",
        "document_type": "Rule",
        "effective_date": "1976-11-30",
        "status": "active"
    },
    
    # Commercial Law
    {
        "source_title": "Company Act",
        "act_or_rule": "Company Act 2063 (2006)",
        "article_or_section": "Section 7",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 56, No. 10, 2063/6/15 (October 1, 2006)",
        "language": "en",
        "text_snippet": "Registration of company: (1) No company shall commence business without being registered under this Act. (2) An application for registration shall be made to the Office of the Company Registrar in the prescribed format.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/company-act-2063",
        "tags": ["company registration", "business license", "company registrar"],
        "legal_domain": "Commercial Law",
        "document_type": "Act",
        "effective_date": "2006-10-01",
        "status": "active"
    },
    
    # Labor Law
    {
        "source_title": "Labor Act",
        "act_or_rule": "Labor Act 2074 (2017)",
        "article_or_section": "Section 4",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 67, No. 19, 2074/6/2 (September 18, 2017)",
        "language": "en",
        "text_snippet": "Right to work: (1) Every person shall have the right to work and earn livelihood by engaging in any profession, occupation, industry or trade of his/her choice. (2) No person shall be forced to work against his/her will.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/labor-act-2074",
        "tags": ["right to work", "employment", "forced labor"],
        "legal_domain": "Labor Law",
        "document_type": "Act",
        "effective_date": "2017-09-18",
        "status": "active"
    },
    
    # Criminal Law
    {
        "source_title": "National Criminal Code",
        "act_or_rule": "National Criminal Code 2074 (2017)",
        "article_or_section": "Section 12",
        "gazette_issue_and_date": "Nepal Gazette Part 1, Vol. 67, No. 22, 2074/6/25 (October 11, 2017)",
        "language": "en",
        "text_snippet": "Punishment for theft: (1) A person who commits theft shall be punished with imprisonment for a term not exceeding three years or with a fine not exceeding thirty thousand rupees or with both.",
        "url": "https://www.lawcommission.gov.np/en/archives/documents/criminal-code-2074",
        "tags": ["theft", "punishment", "imprisonment", "fine"],
        "legal_domain": "Criminal Law",
        "document_type": "Act",
        "effective_date": "2017-10-11",
        "status": "active"
    }
]

# Pydantic Models (keeping existing ones and adding new)
class LegalQuery(BaseModel):
    query: str
    language_preference: Optional[str] = "en"
    domain_filter: Optional[str] = None
    document_type_filter: Optional[str] = None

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

async def initialize_sample_data():
    """Initialize database with sample legal documents"""
    try:
        # Check if documents already exist
        existing_count = await db.legal_documents.count_documents({})
        if existing_count > 0:
            logging.info(f"Database already has {existing_count} documents")
            return
        
        # Insert sample documents
        documents = []
        for doc_data in SAMPLE_LEGAL_DATA:
            doc = LegalDocument(**doc_data)
            documents.append(doc.dict())
        
        result = await db.legal_documents.insert_many(documents)
        logging.info(f"Initialized database with {len(result.inserted_ids)} sample documents")
        
    except Exception as e:
        logging.error(f"Error initializing sample data: {e}")

def calculate_relevance_score(query: str, document: Dict[str, Any]) -> float:
    """Enhanced relevance scoring algorithm"""
    query_lower = query.lower()
    score = 0.0
    
    # Text content matching (highest weight)
    text_snippet = document.get("text_snippet", "").lower()
    query_words = query_lower.split()
    
    for word in query_words:
        if word in text_snippet:
            score += 3.0  # High weight for text content
    
    # Tags matching (medium weight)
    tags = [tag.lower() for tag in document.get("tags", [])]
    for word in query_words:
        for tag in tags:
            if word in tag:
                score += 2.0
    
    # Title matching (medium weight)
    source_title = document.get("source_title", "").lower()
    act_or_rule = document.get("act_or_rule", "").lower()
    
    for word in query_words:
        if word in source_title or word in act_or_rule:
            score += 1.5
    
    # Domain relevance (lower weight)
    legal_domain = document.get("legal_domain", "").lower()
    for word in query_words:
        if word in legal_domain:
            score += 1.0
    
    # Boost for active documents
    if document.get("status") == "active":
        score += 0.5
    
    return score

async def retrieve_relevant_passages(query: str, limit: int = 5, domain_filter: str = None, document_type_filter: str = None) -> List[Dict[str, Any]]:
    """Enhanced retrieval from legal database with filtering"""
    try:
        # Build query filter
        db_filter = {"status": "active"}  # Only active documents
        
        if domain_filter:
            db_filter["legal_domain"] = domain_filter
        
        if document_type_filter:
            db_filter["document_type"] = document_type_filter
        
        # Get documents from database
        cursor = db.legal_documents.find(db_filter)
        documents = await cursor.to_list(length=None)
        
        if not documents:
            # Fallback to sample data if database is empty
            documents = [doc for doc in SAMPLE_LEGAL_DATA if doc.get("status", "active") == "active"]
        
        # Calculate relevance scores
        scored_documents = []
        for doc in documents:
            score = calculate_relevance_score(query, doc)
            if score > 0:  # Only include relevant documents
                scored_documents.append({**doc, "relevance_score": score})
        
        # Sort by relevance and return top results
        scored_documents.sort(key=lambda x: x["relevance_score"], reverse=True)
        return scored_documents[:limit]
        
    except Exception as e:
        logging.error(f"Error in retrieve_relevant_passages: {e}")
        # Fallback to sample data
        return [doc for doc in SAMPLE_LEGAL_DATA[:limit] if doc.get("status", "active") == "active"]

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
        context += f"Legal Domain: {passage.get('legal_domain', 'N/A')}\n"
        context += f"Document Type: {passage.get('document_type', 'N/A')}\n"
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
    return {"message": "NyayaSathi - Nepal Law RAG API with Document Management", "version": "2.0.0"}

@api_router.post("/query", response_model=LegalResponse)
async def process_legal_query(query_input: LegalQuery):
    """Process a legal query and return grounded answer with citations"""
    try:
        # Step 1: Retrieve relevant passages with optional filtering
        passages = await retrieve_relevant_passages(
            query_input.query,
            domain_filter=query_input.domain_filter,
            document_type_filter=query_input.document_type_filter
        )
        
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

# Document Management Routes

@api_router.get("/legal-documents", response_model=List[LegalDocument])
async def get_legal_documents(
    domain: Optional[str] = None,
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 50,
    skip: int = 0
):
    """Get legal documents with filtering"""
    try:
        filter_query = {}
        if domain:
            filter_query["legal_domain"] = domain
        if document_type:
            filter_query["document_type"] = document_type
        if status:
            filter_query["status"] = status
        
        cursor = db.legal_documents.find(filter_query).skip(skip).limit(limit)
        documents = await cursor.to_list(length=None)
        
        return [LegalDocument(**doc) for doc in documents]
        
    except Exception as e:
        logging.error(f"Error fetching legal documents: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching documents: {str(e)}")

@api_router.post("/legal-documents", response_model=LegalDocument)
async def create_legal_document(document: LegalDocumentCreate):
    """Create a new legal document"""
    try:
        doc = LegalDocument(**document.dict())
        result = await db.legal_documents.insert_one(doc.dict())
        
        if result.inserted_id:
            return doc
        else:
            raise HTTPException(status_code=500, detail="Failed to create document")
            
    except Exception as e:
        logging.error(f"Error creating legal document: {e}")
        raise HTTPException(status_code=500, detail=f"Error creating document: {str(e)}")

@api_router.put("/legal-documents/{document_id}", response_model=LegalDocument)
async def update_legal_document(document_id: str, document: LegalDocumentCreate):
    """Update an existing legal document"""
    try:
        update_data = document.dict()
        update_data["updated_at"] = datetime.utcnow()
        
        result = await db.legal_documents.update_one(
            {"id": document_id},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Return updated document
        updated_doc = await db.legal_documents.find_one({"id": document_id})
        return LegalDocument(**updated_doc)
        
    except Exception as e:
        logging.error(f"Error updating legal document: {e}")
        raise HTTPException(status_code=500, detail=f"Error updating document: {str(e)}")

@api_router.delete("/legal-documents/{document_id}")
async def delete_legal_document(document_id: str):
    """Delete a legal document"""
    try:
        result = await db.legal_documents.delete_one({"id": document_id})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {"message": "Document deleted successfully"}
        
    except Exception as e:
        logging.error(f"Error deleting legal document: {e}")
        raise HTTPException(status_code=500, detail=f"Error deleting document: {str(e)}")

@api_router.post("/legal-documents/bulk-import", response_model=BulkImportResult)
async def bulk_import_documents(file: UploadFile = File(...)):
    """Bulk import legal documents from JSON or CSV file"""
    try:
        content = await file.read()
        
        documents = []
        errors = []
        
        if file.filename.endswith('.json'):
            # Parse JSON file
            data = json.loads(content.decode('utf-8'))
            if not isinstance(data, list):
                data = [data]
            
            for i, doc_data in enumerate(data):
                try:
                    doc = LegalDocumentCreate(**doc_data)
                    documents.append(LegalDocument(**doc.dict()))
                except Exception as e:
                    errors.append(f"Row {i+1}: {str(e)}")
        
        elif file.filename.endswith('.csv'):
            # Parse CSV file
            csv_content = io.StringIO(content.decode('utf-8'))
            reader = csv.DictReader(csv_content)
            
            for i, row in enumerate(reader):
                try:
                    # Convert tags from string to list
                    if 'tags' in row and isinstance(row['tags'], str):
                        row['tags'] = [tag.strip() for tag in row['tags'].split(',')]
                    
                    doc = LegalDocumentCreate(**row)
                    documents.append(LegalDocument(**doc.dict()))
                except Exception as e:
                    errors.append(f"Row {i+1}: {str(e)}")
        
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use JSON or CSV.")
        
        # Insert valid documents
        imported_ids = []
        if documents:
            doc_dicts = [doc.dict() for doc in documents]
            result = await db.legal_documents.insert_many(doc_dicts)
            imported_ids = [str(id) for id in result.inserted_ids]
        
        return BulkImportResult(
            total_documents=len(documents) + len(errors),
            imported_successfully=len(documents),
            errors=errors,
            imported_ids=imported_ids
        )
        
    except Exception as e:
        logging.error(f"Error in bulk import: {e}")
        raise HTTPException(status_code=500, detail=f"Error in bulk import: {str(e)}")

@api_router.get("/legal-documents/template")
async def get_document_template():
    """Get template for legal document structure"""
    template = {
        "source_title": "Example: Constitution of Nepal",
        "act_or_rule": "Example: Constitution of Nepal 2015",
        "article_or_section": "Example: Article 19",
        "gazette_issue_and_date": "Example: Nepal Gazette Part 3, Vol. 72, No. 6, 2072/6/3 (September 20, 2015)",
        "language": "en",  # or "ne" or "mixed"
        "text_snippet": "Full text of the legal provision...",
        "url": "https://www.lawcommission.gov.np/...",
        "tags": ["tag1", "tag2", "tag3"],
        "legal_domain": "Constitutional Law",  # See /domains endpoint for options
        "document_type": "Constitution",  # See /document-types endpoint for options
        "effective_date": "2015-09-20",
        "status": "active",  # or "repealed" or "amended"
        "parent_document": "optional_parent_document_id"
    }
    
    return {
        "template": template,
        "available_domains": LEGAL_DOMAINS,
        "available_document_types": DOCUMENT_TYPES,
        "available_languages": ["en", "ne", "mixed"],
        "available_statuses": ["active", "repealed", "amended"]
    }

@api_router.get("/domains")
async def get_legal_domains():
    """Get available legal domains"""
    return {"domains": LEGAL_DOMAINS}

@api_router.get("/document-types")
async def get_document_types():
    """Get available document types"""
    return {"document_types": DOCUMENT_TYPES}

@api_router.get("/statistics")
async def get_statistics():
    """Get database statistics"""
    try:
        total_docs = await db.legal_documents.count_documents({})
        active_docs = await db.legal_documents.count_documents({"status": "active"})
        
        # Count by domain
        pipeline = [
            {"$group": {"_id": "$legal_domain", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        domain_stats = await db.legal_documents.aggregate(pipeline).to_list(length=None)
        
        # Count by document type
        pipeline = [
            {"$group": {"_id": "$document_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        type_stats = await db.legal_documents.aggregate(pipeline).to_list(length=None)
        
        return {
            "total_documents": total_docs,
            "active_documents": active_docs,
            "by_domain": domain_stats,
            "by_document_type": type_stats
        }
        
    except Exception as e:
        logging.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")

# Search Routes
@api_router.post("/search")
async def advanced_search(search_params: SearchParams):
    """Advanced search with filters"""
    try:
        filter_query = {}
        
        if search_params.legal_domain:
            filter_query["legal_domain"] = search_params.legal_domain
        if search_params.document_type:
            filter_query["document_type"] = search_params.document_type
        if search_params.status:
            filter_query["status"] = search_params.status
        if search_params.language:
            filter_query["language"] = search_params.language
        if search_params.tags:
            filter_query["tags"] = {"$in": search_params.tags}
        
        cursor = db.legal_documents.find(filter_query).limit(search_params.limit)
        documents = await cursor.to_list(length=None)
        
        # Convert documents to proper format (remove MongoDB ObjectId)
        clean_documents = []
        for doc in documents:
            # Remove MongoDB _id field and convert to LegalDocument format
            if '_id' in doc:
                del doc['_id']
            clean_documents.append(doc)
        
        # If there's a query, calculate relevance scores
        if search_params.query:
            scored_documents = []
            for doc in clean_documents:
                score = calculate_relevance_score(search_params.query, doc)
                scored_documents.append({**doc, "relevance_score": score})
            
            # Sort by relevance
            scored_documents.sort(key=lambda x: x["relevance_score"], reverse=True)
            clean_documents = scored_documents
        
        return {"results": clean_documents, "total": len(clean_documents)}
        
    except Exception as e:
        logging.error(f"Error in advanced search: {e}")
        raise HTTPException(status_code=500, detail=f"Error in search: {str(e)}")

# Existing routes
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
    try:
        total_docs = await db.legal_documents.count_documents({})
        if total_docs > 0:
            return {"total_documents": total_docs, "message": "Using database documents"}
        else:
            return {"total_documents": len(SAMPLE_LEGAL_DATA), "documents": SAMPLE_LEGAL_DATA}
    except Exception as e:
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

@app.on_event("startup")
async def startup_event():
    """Initialize database with sample data"""
    await initialize_sample_data()

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()