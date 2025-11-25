# Implementation Plan

- [x] 1. Set up project structure and Docker configuration
  - Create directory structure: `app/`, `app/services/`, `app/models/`, `app/database/`, `app/utils/`, `data/`, `pdfs/`
  - Create `requirements.txt` with dependencies: streamlit, reportlab, requests, apscheduler, hypothesis, cryptography, python-dotenv
  - Create `Dockerfile` with Python 3.11 slim base image, non-root user, and Streamlit configuration
  - Create `docker-compose.yml` with volume mounts for data and PDFs
  - Create `.env.example` file for environment variables
  - _Requirements: 8.1, 8.3_

- [x] 2. Implement database schema and initialization
  - Create `app/database/schema.py` with SQLite table definitions
  - Create `app/database/db_manager.py` with database connection and initialization logic
  - Implement table creation for: macro_arguments, news_api_sources, mailing_list, smtp_config, system_config, generation_history
  - Add database initialization on application startup
  - _Requirements: 8.2_

- [ ]* 2.1 Write property test for database initialization
  - **Property 17: Database initialization idempotence**
  - **Validates: Requirements 8.2**

- [x] 3. Create data models
  - Create `app/models/article.py` with Article dataclass including topics field
  - Create `app/models/api_source.py` with APISource dataclass
  - Create `app/models/smtp_config.py` with SMTPConfig dataclass
  - Create `app/models/email_result.py` with EmailResult dataclass
  - Create `app/models/generation_result.py` with GenerationResult dataclass
  - _Requirements: 4.2, 4.3_

- [x] 4. Implement configuration management service
  - Create `app/services/config_service.py` with methods for CRUD operations on configuration tables
  - Implement methods: add_macro_argument, remove_macro_argument, get_all_macro_arguments
  - Implement methods: add_email, remove_email, get_all_emails
  - Implement methods: enable_api_source, disable_api_source, get_enabled_api_sources
  - Implement methods: save_smtp_config, get_smtp_config (with password encryption/decryption)
  - Implement methods: set_auto_email_enabled, get_auto_email_enabled
  - Implement methods: save_schedule, get_schedule
  - _Requirements: 1.3, 1.4, 1.5, 2.2, 2.3, 2.5, 3.3, 3.4, 3.5, 7.2, 7.3, 7.5, 9.7, 10.2, 10.5_

- [ ]* 4.1 Write property test for configuration persistence
  - **Property 1: Configuration persistence round-trip**
  - **Validates: Requirements 1.3, 1.5, 2.5, 3.3, 3.5, 7.2, 7.3, 7.5, 9.7, 10.2, 10.5**

- [ ]* 4.2 Write property test for configuration removal
  - **Property 2: Configuration removal completeness**
  - **Validates: Requirements 1.4, 3.4**

- [ ]* 4.3 Write property test for SMTP password encryption
  - **Property 23: SMTP password encryption**
  - **Validates: Requirements 10.2**

- [x] 5. Implement input validation utilities
  - Create `app/utils/validators.py` with validation functions
  - Implement email_is_valid() function using regex pattern
  - Implement url_is_valid() function for API endpoint validation
  - _Requirements: 2.4, 3.2_

- [ ]* 5.1 Write property test for email validation
  - **Property 3: Email validation correctness**
  - **Validates: Requirements 3.2**

- [ ]* 5.2 Write property test for URL validation
  - **Property 4: API endpoint validation correctness**
  - **Validates: Requirements 2.4**

- [x] 6. Implement News Aggregation Service
  - Create `app/services/news_service.py` with NewsAggregationService class
  - Implement fetch_news() method to orchestrate fetching from all enabled APIs
  - Implement _fetch_from_newsapi() for NewsAPI.org integration
  - Implement _fetch_from_gnews() for GNews.io integration
  - Implement _fetch_from_guardian() for The Guardian API integration
  - Implement _deduplicate_articles() using title similarity comparison
  - Implement _classify_articles() using keyword matching against macro arguments
  - Implement _rank_articles() by recency and relevance score
  - Add error handling for network failures, invalid responses, and rate limiting
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_

- [ ]* 6.1 Write property test for news fetching completeness
  - **Property 5: News fetching completeness**
  - **Validates: Requirements 4.1**

- [ ]* 6.2 Write property test for article field extraction
  - **Property 6: Article field extraction completeness**
  - **Validates: Requirements 4.2**

- [ ]* 6.3 Write property test for article deduplication
  - **Property 7: Article deduplication correctness**
  - **Validates: Requirements 4.3**

- [ ]* 6.4 Write property test for article ranking
  - **Property 8: Article ranking order**
  - **Validates: Requirements 4.4**

- [ ]* 6.5 Write property test for topic classification
  - **Property 8a: Article topic classification completeness**
  - **Validates: Requirements 4.3**

- [ ]* 6.6 Write property test for API failure resilience
  - **Property 9: API failure resilience**
  - **Validates: Requirements 4.5**

- [x] 7. Implement PDF Generation Service
  - Create `app/services/pdf_service.py` with PDFGenerationService class
  - Implement generate_newsletter() method to create PDF from articles
  - Implement _create_header() with AXA Italy branding and date
  - Implement _group_articles_by_topic() to organize articles by topic
  - Implement _create_topic_section() to add topic headings
  - Implement _create_article_section() to format articles with topic tags, title, summary, and link
  - Implement _create_footer() with AXA Italy branding and page numbers
  - Add styling with AXA blue color scheme (#00008F)
  - Save PDF to configured output path with timestamp-based filename
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ]* 7.1 Write property test for PDF content completeness
  - **Property 10: PDF content completeness**
  - **Validates: Requirements 5.1, 5.2, 5.3**

- [ ]* 7.2 Write property test for PDF file persistence
  - **Property 11: PDF file persistence**
  - **Validates: Requirements 5.4, 5.5**

- [x] 8. Implement Email Distribution Service
  - Create `app/services/email_service.py` with EmailDistributionService class
  - Implement send_newsletter() method to send PDF to all recipients
  - Implement _create_email_message() to compose email with PDF attachment
  - Implement _send_single_email() using smtplib with SMTP configuration
  - Add error handling for connection failures, authentication errors, and recipient errors
  - Log delivery status for each recipient
  - Continue sending to remaining recipients if one fails
  - _Requirements: 6.2, 6.3, 6.4, 6.5, 6.6_

- [ ]* 8.1 Write property test for email conditional behavior
  - **Property 12: Email sending conditional behavior**
  - **Validates: Requirements 6.1, 7.4**

- [ ]* 8.2 Write property test for email recipient completeness
  - **Property 13: Email recipient completeness**
  - **Validates: Requirements 6.2**

- [ ]* 8.3 Write property test for email content completeness
  - **Property 14: Email content completeness**
  - **Validates: Requirements 6.3, 6.4**

- [ ]* 8.4 Write property test for email delivery logging
  - **Property 15: Email delivery logging completeness**
  - **Validates: Requirements 6.5**

- [ ]* 8.5 Write property test for email failure resilience
  - **Property 16: Email failure resilience**
  - **Validates: Requirements 6.6**

- [x] 9. Implement Newsletter Generation Service
  - Create `app/services/newsletter_service.py` with NewsletterGenerationService class
  - Implement generate() method to orchestrate the complete generation workflow
  - Check if auto_email_enabled before sending emails
  - Fetch news using NewsAggregationService
  - Generate PDF using PDFGenerationService
  - Send emails using EmailDistributionService (if enabled)
  - Log generation history to database
  - Return GenerationResult with success status and details
  - _Requirements: 6.1, 7.4, 9.2_

- [x] 9.1 Write unit test for complete newsletter generation flow
  - Test generation with email enabled
  - Test generation with email disabled
  - Test generation with API failures
  - _Requirements: 6.1, 7.4, 9.2_

- [x] 10. Implement Scheduler Service
  - Create `app/services/scheduler_service.py` with SchedulerService class
  - Implement start() method to initialize APScheduler background thread
  - Implement update_schedule() to configure weekly generation time
  - Implement trigger_generation() to manually trigger newsletter generation
  - Add job to scheduler based on configured day/time
  - Log execution status and timestamp for automatic generations
  - _Requirements: 9.7, 9.8, 9.9_

- [ ]* 10.1 Write property test for scheduled generation execution
  - **Property 21: Scheduled generation execution accuracy**
  - **Validates: Requirements 9.8**

- [ ]* 10.2 Write property test for automatic generation logging
  - **Property 22: Automatic generation logging completeness**
  - **Validates: Requirements 9.9**

- [x] 11. Create main Streamlit application entry point
  - Create `main.py` as main Streamlit application (renamed from `app.py` to avoid naming conflict with `app/` package)
  - Initialize database on startup
  - Start scheduler service in background
  - Configure Streamlit page settings and navigation
  - Add error handling for startup failures
  - _Requirements: 8.2, 9.8_

- [ ]* 11.1 Write property test for data persistence across restarts
  - **Property 18: Data persistence across container restarts**
  - **Validates: Requirements 8.4**

- [x] 12. Create Streamlit frontend - Dashboard page





  - Create `app/pages/1_dashboard.py` for main dashboard
  - Display recent generation history from database
  - Add "Generate Newsletter" button that calls NewsletterGenerationService.generate()
  - Show progress indicator during generation
  - Display success message with PDF filename on completion
  - Display error message with details on failure
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [ ]* 12.1 Write property test for manual generation trigger
  - **Property 19: Manual generation trigger responsiveness**
  - **Validates: Requirements 9.2**

- [ ]* 12.2 Write property test for generation status feedback
  - **Property 20: Generation status feedback completeness**
  - **Validates: Requirements 9.4, 9.5**

- [x] 13. Create Streamlit frontend - Macro Arguments page




  - Create `app/pages/2_macro_arguments.py` for topic configuration
  - Display text input field for entering macro arguments
  - Create bubble elements for each saved argument
  - Implement add functionality using ConfigurationService.add_macro_argument()
  - Implement remove functionality using ConfigurationService.remove_macro_argument()
  - Load and display all saved arguments using ConfigurationService.get_all_macro_arguments()
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 14. Create Streamlit frontend - API Sources page





  - Create `app/pages/3_api_sources.py` for API configuration
  - Display list of API sources from database with enable/disable checkboxes
  - Add text input for API keys for each source
  - Implement enable/disable functionality using ConfigurationService methods
  - Update API keys in database when changed
  - Validate API URLs using validators.url_is_valid()
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

- [x] 15. Create Streamlit frontend - Mailing List page





  - Create `app/pages/4_mailing_list.py` for email configuration
  - Display text input field for entering email addresses
  - Validate email format using validators.email_is_valid() before adding
  - Create bubble elements for each saved email
  - Implement add functionality using ConfigurationService.add_email()
  - Implement remove functionality using ConfigurationService.remove_email()
  - Load and display all saved emails using ConfigurationService.get_all_emails()
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 16. Create Streamlit frontend - Email Settings page





  - Create `app/pages/5_email_settings.py` for SMTP and email configuration
  - Display toggle control for enabling/disabling automatic email sending using ConfigurationService
  - Display input fields for SMTP host, port, username, and password
  - Mask password input field
  - Implement save functionality using ConfigurationService.save_smtp_config()
  - Optionally validate SMTP connection on save by attempting connection
  - Display error message if validation fails
  - Display current toggle state using ConfigurationService.get_auto_email_enabled()
  - _Requirements: 7.1, 7.2, 7.3, 7.5, 10.1, 10.2, 10.3, 10.4, 10.5_

- [ ]* 16.1 Write property test for SMTP validation feedback
  - **Property 24: SMTP validation feedback**
  - **Validates: Requirements 10.3, 10.4**

- [x] 17. Create Streamlit frontend - Schedule page





  - Create `app/pages/6_schedule.py` for scheduling configuration
  - Display day-of-week selector (Monday-Sunday)
  - Display time picker for hour and minute
  - Display toggle to enable/disable scheduled generation
  - Implement save functionality using ConfigurationService.save_schedule()
  - Update SchedulerService when schedule changes
  - Display current schedule using ConfigurationService.get_schedule()
  - _Requirements: 9.6, 9.7_

- [x] 18. Create seed data for default API sources












  - Create `app/database/seed_data.py` to populate default API sources
  - Add NewsAPI.org with API URL template (https://newsapi.org/v2/everything)
  - Add GNews.io with API URL template (https://gnews.io/api/v4/search)
  - Add The Guardian API with API URL template (https://content.guardianapis.com/search)
  - Call seed function from database initialization if tables are empty
  - _Requirements: 2.1_

- [x] 19. Add structured logging configuration
  - Create `app/utils/logger.py` with structured logging configuration
  - Configure logging format with timestamps and component names
  - Set appropriate log levels (INFO, WARNING, ERROR)
  - Ensure all services use the configured logger
  - _Requirements: 4.5, 6.5, 6.6, 9.9_

- [x] 20. Update Docker configuration for production





  - Verify Dockerfile has correct Python version and dependencies
  - Ensure docker-compose.yml has correct volume mounts
  - Add health check to docker-compose.yml
  - Document environment variables in .env.example
  - _Requirements: 8.1, 8.3, 8.4_

- [x] 21. Final checkpoint - Integration testing





  - Build Docker image with --no-cache flag
  - Test container startup and database initialization
  - Test volume mounts for data and PDF persistence
  - Test Streamlit frontend accessibility on port 8501
  - Verify complete workflow: configure → generate → email
  - Ensure all tests pass, ask the user if questions arise.
