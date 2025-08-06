# WebsiteGPT Backend

AI-powered website chatbot backend that transforms any website into an intelligent conversational experience. Users can crawl websites, upload documents, and chat with their content using advanced AI.

## 🚀 Features

- **Website Content Crawling**: Automatically extract and process content from any website
- **Document Processing**: Support for PDF, DOCX, TXT, and 20+ file formats
- **Intelligent Indexing**: AI-powered content summarization with vector-based search
- **Chat History**: Source-scoped conversation management with context memory
- **Multi-User Support**: Isolated data per user with secure filtering
- **Rate Limiting**: Free tier limits with proper error handling
- **RESTful API**: Simple integration with any frontend

## 🛠 Tech Stack

- **Backend**: FastAPI (Python)
- **Vector Search**: Qdrant with Sentence Transformers
- **Database**: Supabase (PostgreSQL)
- **AI**: LLM Gateway for content summarization
- **File Processing**: PyPDF2, python-docx, docx2txt

## 📋 Prerequisites

- Python 3.8+
- Supabase account
- Qdrant vector database
- LLM API access

## ⚡ Quick Setup

### 1. Clone Repository
```bash
git clone <repository-url>
cd websiteGPT-backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
Create `.env` file in root directory:
```env
SUPABASE_URL=your-supabase-url
SUPABASE_KEY=your-supabase-key
LLM_API_KEY=your-llm-api-key
QDRANT_URL=http://localhost:6333
```

### 5. Database Setup
Run the SQL migration in your Supabase dashboard:
```sql
-- Execute migrations/create_chat_messages_table.sql
```

### 6. Start Qdrant (Docker)
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 7. Run Application
```bash
uvicorn app.main:app --reload --port 8000
```

## 📚 API Endpoints

### Content Management
- `POST /api/crawl-index/{user_id}?source_type=website` - Crawl and index website
- `POST /api/file-index/{user_id}?source_type=file` - Upload and index files
- `GET /api/get-info/{user_id}` - Get user dashboard info

### Chat System
- `POST /api/chat/{user_id}?source_type=website` - Simple chat (no history)
- `POST /api/chat-history/{user_id}?source_type=website` - Chat with history
- `GET /api/conversations/{user_id}?source_type=website` - Get conversations
- `DELETE /api/conversation/{conversation_id}` - Delete conversation

## 🔧 Configuration

### Supported File Types
- Documents: `.pdf`, `.docx`, `.txt`, `.rtf`
- Data: `.csv`, `.json`, `.xml`, `.yaml`
- Code: `.py`, `.js`, `.css`, `.sql`, `.html`
- Config: `.ini`, `.cfg`, `.conf`

### Free Tier Limits
- Pages: 30 per user
- Files: 6 per user  
- Messages: 50 per user

## 🏗 Project Structure

```
websiteGPT-backend/
├── app/
│   ├── main.py              # FastAPI application
│   ├── models/              # Pydantic models
│   ├── routes/              # API route handlers
│   ├── utils/               # Core utilities
│   │   ├── crawler.py       # Website crawler
│   │   ├── pdf_extractor.py # File text extraction
│   │   ├── indexer.py       # Vector indexing
│   │   └── chatbot.py       # Chat logic
│   └── db/                  # Database connections
├── migrations/              # SQL migrations
├── requirements.txt         # Python dependencies
└── README.md
```

## 🚦 Usage Examples

### Crawl Website
```bash
curl -X POST "http://localhost:8000/api/crawl-index/123?source_type=website" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "max_pages": 5}'
```

### Upload Files
```bash
curl -X POST "http://localhost:8000/api/file-index/123?source_type=file" \
  -F "files=@document.pdf"
```

### Chat with History
```bash
curl -X POST "http://localhost:8000/api/chat-history/123?source_type=website" \
  -H "Content-Type: application/json" \
  -d '{"message": "What services do you offer?"}'
```

## 🔒 Security Features

- User data isolation
- Rate limiting with proper error responses
- Input validation and sanitization
- Secure file upload handling

## 📈 Scalability

- Stateless API design
- Per-user vector indexing
- Horizontal scaling ready
- Efficient vector search with metadata filtering

## 🐛 Troubleshooting

### Common Issues

1. **Qdrant Connection Error**
   ```bash
   # Start Qdrant container
   docker run -p 6333:6333 qdrant/qdrant
   ```

2. **File Processing Errors**
   ```bash
   # Install additional dependencies
   pip install PyPDF2 python-docx docx2txt
   ```

3. **Database Connection Issues**
   - Verify Supabase URL and key in `.env`
   - Check network connectivity

## 📞 Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `http://localhost:8000/docs`
- Create an issue in the repository

## 📄 License

This project is licensed under the MIT License.

---

**WebsiteGPT Backend** - Making every website conversational with AI