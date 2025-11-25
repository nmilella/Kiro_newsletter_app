# Design Document

## Overview

The Weekly Newsletter System is a containerized Python application that automates the creation and distribution of weekly newsletters for AXA Italy employees. The system consists of a Streamlit-based web frontend for administrative configuration, a SQLite database for persistent storage, a news aggregation engine that interfaces with multiple free news APIs, a PDF generation module, and an email distribution service.

The architecture follows a modular design with clear separation of concerns:
- **Frontend Layer**: Streamlit web interface for admin configuration
- **Business Logic Layer**: News aggregation, PDF generation, and scheduling services
- **Data Layer**: SQLite database for configuration and state management
- **Integration Layer**: News API clients and SMTP email service

The system runs entirely within a Docker container, ensuring consistent deployment and isolation from other systems. All configuration data and generated PDFs persist to mounted volumes for durability.

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Container                         │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         Streamlit Frontend (Port 8501)             │    │
│  │  - Configuration Pages                             │    │
│  │  - Manual Generation Trigger                       │    │
│  └────────────────┬───────────────────────────────────┘    │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────┐    │
│  │           Application Services                     │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │  Newsletter Generation Service               │ │    │
│  │  │  - Orchestrates the generation workflow      │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │  News Aggregation Service                    │ │    │
│  │  │  - Fetches from multiple APIs                │ │    │
│  │  │  - Deduplicates and ranks articles           │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │  PDF Generation Service                      │ │    │
│  │  │  - Creates formatted newsletters             │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │  Email Distribution Service                  │ │    │
│  │  │  - Sends via SMTP                            │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  │  ┌──────────────────────────────────────────────┐ │    │
│  │  │  Scheduler Service                           │ │    │
│  │  │  - Triggers weekly generation                │ │    │
│  │  └──────────────────────────────────────────────┘ │    │
│  └────────────────┬───────────────────────────────────┘    │
│                   │                                          │
│  ┌────────────────▼───────────────────────────────────┐    │
│  │         SQLite Database                            │    │
│  │  - Configuration tables                            │    │
│  │  - Generation history                              │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         File System (Mounted Volume)               │    │
│  │  - Generated PDF storage                           │    │
│  │  - Database file                                   │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
└─────────────────────────────────────────────────────────────┘
         │                                    │
         │                                    │
         ▼                                    ▼
  External News APIs              SMTP Email Server
  - NewsAPI.org                   (Configured by admin)
  - GNews.io
  - The Guardian API
```

### Technology Stack

- **Frontend**: Streamlit 1.28+ (Python web framework)
- **Backend**: Python 3.11+
- **Database**: SQLite 3
- **PDF Generation**: ReportLab library
- **Email**: smtplib (Python standard library)
- **Scheduling**: APScheduler library
- **HTTP Client**: requests library
- **Containerization**: Docker

### Data Flow

1. **Configuration Flow**: Admin configures macro arguments, API sources, mailing lists, and SMTP settings via Streamlit UI → Data persists to SQLite
2. **Manual Generation Flow**: Admin clicks generate button → Newsletter Generation Service orchestrates news fetching → News Aggregation Service queries APIs → PDF Generation Service creates document → Email Distribution Service sends (if enabled)
3. **Scheduled Generation Flow**: Scheduler triggers at configured time → Same flow as manual generation
4. **News Fetching Flow**: For each enabled API and macro argument → HTTP request to API → Parse response → Aggregate results → Deduplicate → Rank by relevance

## Components and Interfaces

### 1. Database Schema

```sql
-- Configuration tables
CREATE TABLE macro_arguments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    argument TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE news_api_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    api_url TEXT NOT NULL,
    api_key TEXT,
    enabled BOOLEAN DEFAULT 1,
    is_custom BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE mailing_list (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE smtp_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    host TEXT NOT NULL,
    port INTEGER NOT NULL,
    username TEXT NOT NULL,
    password_encrypted TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE system_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    auto_email_enabled BOOLEAN DEFAULT 1,
    schedule_enabled BOOLEAN DEFAULT 0,
    schedule_day_of_week INTEGER,  -- 0=Monday, 6=Sunday
    schedule_hour INTEGER,
    schedule_minute INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE generation_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pdf_filename TEXT NOT NULL,
    article_count INTEGER,
    email_sent BOOLEAN,
    email_count INTEGER,
    status TEXT,  -- 'success', 'partial', 'failed'
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. News Aggregation Service

**Interface:**
```python
class NewsAggregationService:
    def fetch_news(self, macro_arguments: List[str], api_sources: List[APISource]) -> List[Article]:
        """
        Fetches news from all enabled APIs for given macro arguments.
        Returns aggregated, deduplicated, classified, and ranked articles.
        """
        pass
    
    def _fetch_from_newsapi(self, query: str, api_key: str) -> List[Article]:
        """Fetch from NewsAPI.org"""
        pass
    
    def _fetch_from_gnews(self, query: str, api_key: str) -> List[Article]:
        """Fetch from GNews.io"""
        pass
    
    def _fetch_from_guardian(self, query: str, api_key: str) -> List[Article]:
        """Fetch from The Guardian API"""
        pass
    
    def _deduplicate_articles(self, articles: List[Article]) -> List[Article]:
        """Remove duplicate articles based on title similarity"""
        pass
    
    def _classify_articles(self, articles: List[Article], macro_arguments: List[str]) -> List[Article]:
        """Classify each article into one or more topic categories using keyword matching"""
        pass
    
    def _rank_articles(self, articles: List[Article]) -> List[Article]:
        """Rank by relevance and recency"""
        pass
```

**Topic Classification Logic:**
- Uses keyword matching to classify articles into configured macro arguments
- Each article can be tagged with multiple topics if relevant
- Classification based on title and description text analysis
- Keywords extracted from macro arguments (e.g., "technology" → ["tech", "digital", "software", "AI"])
- Articles with no matching topics tagged as "General"

**API Integration Details:**

- **NewsAPI.org**: `https://newsapi.org/v2/everything?q={query}&apiKey={key}`
- **GNews.io**: `https://gnews.io/api/v4/search?q={query}&token={key}`
- **The Guardian**: `https://content.guardianapis.com/search?q={query}&api-key={key}`

### 3. PDF Generation Service

**Interface:**
```python
class PDFGenerationService:
    def generate_newsletter(self, articles: List[Article], output_path: str) -> str:
        """
        Generates a formatted PDF newsletter grouped by topics.
        Returns the full path to the generated PDF.
        """
        pass
    
    def _create_header(self, canvas, date: str) -> None:
        """Add newsletter header with AXA branding"""
        pass
    
    def _group_articles_by_topic(self, articles: List[Article]) -> Dict[str, List[Article]]:
        """Group articles by their primary topic for organized presentation"""
        pass
    
    def _create_topic_section(self, canvas, topic: str, articles: List[Article]) -> None:
        """Create a section for a specific topic with its articles"""
        pass
    
    def _create_article_section(self, canvas, article: Article) -> None:
        """Format and add an article to the PDF with topic tags"""
        pass
    
    def _create_footer(self, canvas, page_num: int) -> None:
        """Add footer with AXA Italy branding"""
        pass
```

**PDF Layout:**
- Header: AXA Italy logo, "Weekly Newsletter", date
- Body: Articles grouped by topic sections
  - Topic heading (bold, 16pt, AXA blue)
  - Articles under each topic:
    - Title (bold, 14pt)
    - Topic tags (colored badges, 8pt)
    - Summary (regular, 10pt)
    - Source link (blue, 9pt)
- Footer: "AXA Italy - Internal Communications", page number
- Styling: Professional color scheme (AXA blue: #00008F), clean spacing, topic color coding

### 4. Email Distribution Service

**Interface:**
```python
class EmailDistributionService:
    def send_newsletter(self, pdf_path: str, recipients: List[str], smtp_config: SMTPConfig) -> EmailResult:
        """
        Sends newsletter PDF to all recipients.
        Returns result with success/failure details for each recipient.
        """
        pass
    
    def _create_email_message(self, pdf_path: str, recipient: str) -> MIMEMultipart:
        """Create email with PDF attachment"""
        pass
    
    def _send_single_email(self, message: MIMEMultipart, smtp_config: SMTPConfig) -> bool:
        """Send single email via SMTP"""
        pass
```

### 5. Scheduler Service

**Interface:**
```python
class SchedulerService:
    def start(self) -> None:
        """Start the scheduler background thread"""
        pass
    
    def update_schedule(self, day_of_week: int, hour: int, minute: int) -> None:
        """Update the weekly schedule"""
        pass
    
    def trigger_generation(self) -> None:
        """Manually trigger newsletter generation"""
        pass
```

### 6. Streamlit Frontend

**Pages:**
1. **Dashboard**: Overview, manual generation button, recent generation history
2. **Macro Arguments**: Text input with bubble display for topic configuration
3. **API Sources**: Checkboxes for predefined APIs, text input for custom APIs
4. **Mailing List**: Text input with bubble display for email addresses
5. **Email Settings**: SMTP configuration form, auto-send toggle
6. **Schedule**: Day/time picker for weekly generation

## Data Models

### Article
```python
@dataclass
class Article:
    title: str
    description: str
    url: str
    source: str
    published_at: datetime
    topics: List[str]  # Classified topic tags
    relevance_score: float = 0.0
```

### APISource
```python
@dataclass
class APISource:
    id: int
    name: str
    api_url: str
    api_key: Optional[str]
    enabled: bool
    is_custom: bool
```

### SMTPConfig
```python
@dataclass
class SMTPConfig:
    host: str
    port: int
    username: str
    password: str  # Decrypted in memory only
```

### EmailResult
```python
@dataclass
class EmailResult:
    total_recipients: int
    successful: int
    failed: int
    failed_addresses: List[str]
    error_messages: Dict[str, str]
```

### GenerationResult
```python
@dataclass
class GenerationResult:
    success: bool
    pdf_path: Optional[str]
    article_count: int
    email_result: Optional[EmailResult]
    error_message: Optional[str]
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

After reviewing all acceptance criteria, many properties are redundant or can be consolidated. The following properties provide comprehensive coverage without duplication:

### Property 1: Configuration persistence round-trip
*For any* configuration item (macro argument, email address, API selection, SMTP setting, or schedule), when saved to the database and then retrieved, the retrieved value should match the original value.
**Validates: Requirements 1.3, 1.5, 2.5, 3.3, 3.5, 7.2, 7.3, 7.5, 9.7, 10.2, 10.5**

### Property 2: Configuration removal completeness
*For any* configuration item (macro argument or email address), when removed via the UI, it should be absent from both the UI display and the database.
**Validates: Requirements 1.4, 3.4**

### Property 3: Email validation correctness
*For any* string input, the email validation should accept valid email formats (containing @ and domain) and reject invalid formats.
**Validates: Requirements 3.2**

### Property 4: API endpoint validation correctness
*For any* string input, the API endpoint validation should accept valid URL formats (starting with http:// or https://) and reject invalid formats.
**Validates: Requirements 2.4**

### Property 5: News fetching completeness
*For any* set of enabled API sources and configured macro arguments, when newsletter generation is triggered, the system should query all enabled APIs with all macro arguments.
**Validates: Requirements 4.1**

### Property 6: Article field extraction completeness
*For any* valid API response, the parsed article should contain non-empty values for title, description, url, source, and published_at fields.
**Validates: Requirements 4.2**

### Property 7: Article deduplication correctness
*For any* set of articles containing duplicates (articles with similar titles), the deduplicated result should contain only unique articles based on title similarity.
**Validates: Requirements 4.3**

### Property 8: Article ranking order
*For any* set of articles with different publication dates, the ranked articles should be ordered with more recent articles appearing before older articles.
**Validates: Requirements 4.4**

### Property 8a: Article topic classification completeness
*For any* article processed by the system, the article should have at least one topic tag assigned (either a matching macro argument or "General").
**Validates: Requirements 4.2**

### Property 9: API failure resilience
*For any* set of API sources where at least one fails, the system should continue processing remaining APIs and log the failure without throwing an exception.
**Validates: Requirements 4.5**

### Property 10: PDF content completeness
*For any* generated PDF newsletter, the document should contain a header with title and date, all article titles and summaries with topic tags, articles grouped by topic sections, and a footer with AXA Italy branding.
**Validates: Requirements 5.1, 5.2, 5.3**

### Property 11: PDF file persistence
*For any* successful PDF generation, a file should exist at the specified output path with a timestamp-based filename.
**Validates: Requirements 5.4, 5.5**

### Property 12: Email sending conditional behavior
*For any* newsletter generation, if automatic email sending is disabled, the PDF should be saved locally but no emails should be sent.
**Validates: Requirements 6.1, 7.4**

### Property 13: Email recipient completeness
*For any* newsletter distribution with automatic email sending enabled, the system should attempt to send emails to all configured recipients in the mailing list.
**Validates: Requirements 6.2**

### Property 14: Email content completeness
*For any* sent email, the message should contain a subject line with the date, a body message, and the PDF newsletter as an attachment.
**Validates: Requirements 6.3, 6.4**

### Property 15: Email delivery logging completeness
*For any* email sending operation, the system should log the delivery status (success or failure) for each recipient.
**Validates: Requirements 6.5**

### Property 16: Email failure resilience
*For any* set of recipients where at least one email fails, the system should continue sending to remaining recipients and log all failures.
**Validates: Requirements 6.6**

### Property 17: Database initialization idempotence
*For any* container start, if the database already exists with all required tables, no tables should be dropped or recreated.
**Validates: Requirements 8.2**

### Property 18: Data persistence across container restarts
*For any* configuration data or generated PDF, after stopping and restarting the container, the data should still be accessible.
**Validates: Requirements 8.4**

### Property 19: Manual generation trigger responsiveness
*For any* click of the generation button, the news fetching process should initiate within a reasonable time (< 2 seconds).
**Validates: Requirements 9.2**

### Property 20: Generation status feedback completeness
*For any* newsletter generation (successful or failed), the UI should display appropriate feedback (success message with filename or error message with details).
**Validates: Requirements 9.4, 9.5**

### Property 21: Scheduled generation execution accuracy
*For any* configured schedule, when the scheduled time arrives (within 1 minute tolerance), the newsletter generation should be triggered automatically.
**Validates: Requirements 9.8**

### Property 22: Automatic generation logging completeness
*For any* scheduled newsletter generation, the system should log the execution status and timestamp.
**Validates: Requirements 9.9**

### Property 23: SMTP password encryption
*For any* password entered in SMTP configuration, the value stored in the database should be encrypted (different from the plaintext input).
**Validates: Requirements 10.2**

### Property 24: SMTP validation feedback
*For any* SMTP configuration with invalid credentials, the system should display an error message and prevent saving the configuration.
**Validates: Requirements 10.3, 10.4**

## Error Handling

### API Errors
- **Network Failures**: Catch connection errors, log with API name and error details, continue with remaining APIs
- **Invalid Responses**: Catch JSON parsing errors, log malformed response, skip that API
- **Rate Limiting**: Detect 429 status codes, log rate limit hit, skip that API for current generation
- **Authentication Errors**: Detect 401/403 status codes, log invalid API key, disable that API source

### Database Errors
- **Connection Failures**: Retry up to 3 times with exponential backoff, log error, display user-friendly message
- **Constraint Violations**: Catch unique constraint errors (duplicate emails/arguments), display specific error message
- **Disk Space**: Catch disk full errors, log critical error, alert admin via UI

### PDF Generation Errors
- **File System Errors**: Catch permission errors, log with path details, display error to admin
- **Memory Errors**: Catch out-of-memory errors when processing large article sets, limit articles to 50 per newsletter
- **Encoding Errors**: Handle non-UTF8 characters in article text, replace with safe characters

### Email Errors
- **SMTP Connection Failures**: Catch connection errors, log with SMTP host details, mark generation as partial success
- **Authentication Failures**: Catch auth errors, log, prompt admin to reconfigure SMTP
- **Recipient Errors**: Catch invalid recipient errors, log specific email address, continue with remaining recipients
- **Attachment Errors**: Catch file not found errors, log, abort email sending

### Scheduler Errors
- **Missed Schedules**: If system is down during scheduled time, trigger generation on next startup
- **Concurrent Execution**: Prevent multiple simultaneous generations using a lock file

## Testing Strategy

The Weekly Newsletter System will employ a dual testing approach combining unit tests for specific scenarios and property-based tests for universal correctness properties.

### Unit Testing Approach

Unit tests will verify specific examples, edge cases, and integration points:

**Configuration Management:**
- Test adding/removing macro arguments with specific values
- Test adding/removing email addresses with specific formats
- Test enabling/disabling specific API sources
- Test SMTP configuration with specific credentials

**News Aggregation:**
- Test parsing specific API response formats from NewsAPI, GNews, and Guardian
- Test deduplication with specific duplicate article sets
- Test ranking with specific article dates

**PDF Generation:**
- Test PDF creation with a specific set of 5 articles
- Test PDF with empty article list (edge case)
- Test PDF with articles containing special characters

**Email Distribution:**
- Test email sending with specific recipient list
- Test email with missing SMTP configuration (error case)
- Test email with invalid recipient format (error case)

**Scheduler:**
- Test schedule configuration with specific day/time
- Test manual trigger with specific configuration

### Property-Based Testing Approach

Property-based tests will verify universal properties across many randomly generated inputs using the **Hypothesis** library for Python:

**Configuration Properties:**
- Property 1: Configuration persistence round-trip (test with 100+ random configurations)
- Property 2: Configuration removal completeness (test with 100+ random items)
- Property 3: Email validation correctness (test with 100+ random strings)
- Property 4: API endpoint validation correctness (test with 100+ random URLs)

**News Aggregation Properties:**
- Property 5: News fetching completeness (test with random API/argument combinations)
- Property 6: Article field extraction completeness (test with random API responses)
- Property 7: Article deduplication correctness (test with random article sets)
- Property 8: Article ranking order (test with random article dates)
- Property 9: API failure resilience (test with random failure scenarios)

**PDF Generation Properties:**
- Property 10: PDF content completeness (test with random article sets)
- Property 11: PDF file persistence (test with random generation scenarios)

**Email Distribution Properties:**
- Property 12: Email sending conditional behavior (test with random configurations)
- Property 13: Email recipient completeness (test with random recipient lists)
- Property 14: Email content completeness (test with random newsletters)
- Property 15: Email delivery logging completeness (test with random sending scenarios)
- Property 16: Email failure resilience (test with random failure scenarios)

**System Properties:**
- Property 17: Database initialization idempotence (test with random restart scenarios)
- Property 18: Data persistence across container restarts (test with random data)
- Property 19: Manual generation trigger responsiveness (test with random triggers)
- Property 20: Generation status feedback completeness (test with random outcomes)
- Property 21: Scheduled generation execution accuracy (test with random schedules)
- Property 22: Automatic generation logging completeness (test with random generations)
- Property 23: SMTP password encryption (test with random passwords)
- Property 24: SMTP validation feedback (test with random credentials)

**Testing Configuration:**
- Each property-based test will run a minimum of 100 iterations
- Each test will be tagged with a comment: `# Feature: weekly-newsletter-system, Property X: [property description]`
- Tests will use Hypothesis strategies to generate realistic test data (valid emails, URLs, dates, etc.)

### Integration Testing

- Test complete newsletter generation flow from API fetch to PDF creation
- Test complete email distribution flow from PDF generation to SMTP sending
- Test scheduler triggering complete generation flow
- Test Docker container startup and shutdown with data persistence

### Manual Testing

- Verify Streamlit UI responsiveness and visual appearance
- Verify PDF visual formatting and AXA branding
- Verify email appearance in actual email clients
- Verify Docker container resource usage (memory, CPU)

## Security Considerations

### Password Encryption
- SMTP passwords encrypted using Fernet symmetric encryption (cryptography library)
- Encryption key stored in environment variable, not in database
- Passwords decrypted only in memory when needed for SMTP connection

### Input Validation
- Email addresses validated using regex pattern
- API URLs validated to prevent injection attacks
- SQL queries use parameterized statements to prevent SQL injection
- File paths sanitized to prevent directory traversal

### API Key Management
- API keys stored in database (not in code)
- API keys not logged in error messages
- API keys not displayed in UI (masked with asterisks)

### Container Security
- Container runs as non-root user
- Minimal base image (python:3.11-slim)
- No unnecessary packages installed
- Volumes mounted with appropriate permissions

## Performance Considerations

### API Rate Limiting
- Implement exponential backoff for API requests
- Cache API responses for 1 hour to avoid redundant requests
- Limit concurrent API requests to 3 at a time

### PDF Generation
- Limit newsletter to maximum 50 articles to prevent memory issues
- Generate PDFs asynchronously to avoid blocking UI
- Compress images in PDF to reduce file size

### Database Optimization
- Index on email addresses and macro arguments for fast lookups
- Vacuum database weekly to reclaim space
- Limit generation history to last 100 entries

### Email Sending
- Send emails asynchronously to avoid blocking
- Batch email sending with 1-second delay between sends to avoid SMTP rate limits
- Timeout email operations after 30 seconds

## Deployment

### Docker Configuration

**Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 newsletter && chown -R newsletter:newsletter /app
USER newsletter

# Expose Streamlit port
EXPOSE 8501

# Run application
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  newsletter:
    build:
      context: .
      args:
        - no-cache
    ports:
      - "8501:8501"
    volumes:
      - ./data:/app/data
      - ./pdfs:/app/pdfs
    environment:
      - ENCRYPTION_KEY=${ENCRYPTION_KEY}
    restart: unless-stopped
```

### Environment Variables
- `ENCRYPTION_KEY`: Fernet encryption key for SMTP password encryption
- `DATABASE_PATH`: Path to SQLite database file (default: /app/data/newsletter.db)
- `PDF_OUTPUT_PATH`: Path to PDF storage folder (default: /app/pdfs)

### Volume Mounts
- `/app/data`: Database and configuration persistence
- `/app/pdfs`: Generated newsletter PDFs

### Build and Run Commands
```bash
# Build with no cache
docker build --no-cache -t newsletter-system .

# Run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

## Maintenance and Monitoring

### Logging
- All operations logged to stdout (captured by Docker)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Structured logging with timestamps and component names

### Monitoring Metrics
- Newsletter generation success/failure rate
- API response times and failure rates
- Email delivery success/failure rate
- PDF generation time
- Database size

### Backup Strategy
- Database backed up daily to mounted volume
- Generated PDFs retained for 90 days
- Configuration exported weekly to JSON file

### Update Strategy
- Rebuild Docker image with --no-cache when code changes
- Test in development environment before production deployment
- Rolling updates to minimize downtime
