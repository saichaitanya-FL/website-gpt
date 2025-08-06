from fastapi import APIRouter, HTTPException, UploadFile, File, Query
from fastapi.responses import JSONResponse
import traceback
from pydantic import BaseModel
from typing import Dict, List
import tempfile
import os
from pathlib import Path
from app.db.supabase_db import supabase
from app.utils import WebsiteChatbot, WebsiteCrawler, QdrantIndexer, TextExtractor

def create_error_response(status_code: int, message: str):
    """Create error response in format expected by frontend"""
    return JSONResponse(
        status_code=status_code,
        content={"message": message}
    )

router=APIRouter()

crawler = WebsiteCrawler()
indexer = QdrantIndexer()
chatbot = WebsiteChatbot()
text_extractor = TextExtractor()

class CrawlIndexRequest(BaseModel):
    url: str
    max_pages: int = 20

class ChatRequest(BaseModel):
    question: str

# Response models
class CrawlIndexResponse(BaseModel):
    status: str
    pages_crawled: int
    indexed_pages: int
    message: str

class ChatResponse(BaseModel):
    status: str
    answer: str

class FileIndexResponse(BaseModel):
    status: str
    files_processed: int
    indexed_files: int
    message: str

class DashboardInfoResponse(BaseModel):
    pages_count: int
    files_count: int
    messages_count: int


@router.get("/get-info/{user_id}",response_model=DashboardInfoResponse)
async def get_dashboard_info(user_id: int):
    """Get dashboard info"""
    try:
        respose = supabase.table("user_documents").select("files_count, pages_count, messages_count").eq("user_id", user_id).execute()
        dashboard_data=respose.data
        return DashboardInfoResponse(
            pages_count=dashboard_data[0]["pages_count"],
            files_count=dashboard_data[0]["files_count"],
            messages_count=dashboard_data[0]["messages_count"]
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error getting dashboard info: {str(e)}")


@router.post("/crawl-index/{user_id}", response_model=CrawlIndexResponse)
async def crawl_and_index(user_id: int, request: CrawlIndexRequest, source_type: str = Query("website")):
    """Crawl website and index content in one step"""
    try:
        # Crawl website
        crawled_data = crawler.crawl(request.url, request.max_pages)
        
        if not crawled_data:
            return create_error_response(400, "No pages could be crawled from the URL")
        
        # Index crawled content
        response = supabase.table("user_documents").select("pages_count").eq("user_id", user_id).execute()
        existing_pages = response.data[0]["pages_count"] if response.data else 0
        if existing_pages > 30:
            return create_error_response(429, "Reached your free tier limit")

        indexed_count = indexer.index_content(crawled_data, user_id, source_type)
        updated_count = existing_pages + indexed_count
        
        if response.data:
            supabase.table("user_documents").update({"pages_count": updated_count}).eq("user_id", user_id).execute()
        else:
            supabase.table("user_documents").insert({"user_id": user_id, "pages_count": updated_count}).execute()

        
        return CrawlIndexResponse(
            status="success",
            pages_crawled=len(crawled_data),
            indexed_pages=indexed_count,
            message=f"Successfully crawled {len(crawled_data)} pages and indexed {indexed_count} new pages"
        )
    except HTTPException:
        raise  # Re-raise HTTPException as-is
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error crawling and indexing: {str(e)}")

@router.post("/file-index/{user_id}", response_model=FileIndexResponse)
async def extract_and_index_files(user_id: int, files: List[UploadFile] = File(...), source_type: str = Query("file")):
    """Extract text from document files and index content"""
    try:
        temp_files = []
        file_paths = []
        supported_extensions = ['.pdf', '.docx', '.txt', '.rtf', '.csv', '.json', 
                               '.xml', '.html', '.htm', '.md', '.rst', '.log', '.ini', 
                               '.cfg', '.conf', '.yaml', '.yml', '.py', '.js', '.css', 
                               '.sql', '.sh', '.bat', '.ps1']
        
        # Save uploaded files temporarily
        for file in files:
            file_ext = Path(file.filename).suffix.lower()
            if file_ext not in supported_extensions:
                return create_error_response(400, f"Unsupported file type: {file_ext}. Supported: {supported_extensions}")
            
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=file_ext)
            content = await file.read()
            temp_file.write(content)
            temp_file.close()
            
            temp_files.append(temp_file.name)
            file_paths.append(temp_file.name)
        
        # Extract text from files
        extracted_data = text_extractor.extract_from_files(file_paths)
        
        if not extracted_data:
            return create_error_response(400, "No text could be extracted from the files")
        
        # Index extracted content
        response = supabase.table("user_documents").select("files_count").eq("user_id", user_id).execute()
        existing_files = response.data[0]["files_count"] if response.data else 0
        if existing_files >= 6:
            return create_error_response(429, "Reached your free tier limit")
        indexed_count = indexer.index_content(extracted_data, user_id, source_type)
        updated_count = existing_files + indexed_count
        
        if response.data:
            supabase.table("user_documents").update({"files_count": updated_count}).eq("user_id", user_id).execute()
        else:
            supabase.table("user_documents").insert({"user_id": user_id, "files_count": updated_count}).execute()
        
        # Cleanup temp files
        for temp_file in temp_files:
            os.unlink(temp_file)
        
        return FileIndexResponse(
            status="success",
            files_processed=len(files),
            indexed_files=indexed_count,
            message=f"Successfully processed {len(files)} files and indexed {indexed_count} documents"
        )
    except HTTPException:
        # Cleanup temp files on HTTP error
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        raise  # Re-raise HTTPException as-is
    except Exception as e:
        # Cleanup temp files on error
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error processing files: {str(e)}")

@router.post("/chat/{user_id}", response_model=ChatResponse)
async def chat_with_content(user_id: int, request: ChatRequest, source_type: str = Query("website")):
    """Generate answer based on indexed content"""
    try:
        response = supabase.table("user_documents").select("messages_count").eq("user_id", user_id).execute()
        existing_messages = response.data[0]["messages_count"] if response.data else 0
        if existing_messages >= 50:
            return create_error_response(429, "Reached your free tier limit")

        answer = chatbot.generate_answer(request.question, user_id, source_type)
        updated_count = existing_messages + 1
        
        if response.data:
            supabase.table("user_documents").update({"messages_count": updated_count}).eq("user_id", user_id).execute()
        else:
            supabase.table("user_documents").insert({"user_id": user_id, "messages_count": updated_count}).execute()

        
        return ChatResponse(
            status="success",
            answer=answer,
        )
    except HTTPException:
        raise  # Re-raise HTTPException as-is
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error generating answer: {str(e)}")

    
