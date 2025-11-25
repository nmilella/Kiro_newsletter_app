# Requirements Document

## Introduction

The Weekly Newsletter System is an automated solution for AXA Italy that generates and distributes weekly newsletters to internal employees. The system allows administrators to configure news topics and API sources, automatically fetches trending news articles, generates formatted PDF newsletters, and distributes them via email to configurable mailing lists. The solution runs locally in a Docker container using open-source technologies.

## Glossary

- **Newsletter System**: The complete automated solution for generating and distributing weekly newsletters
- **Admin User**: An internal employee with privileges to configure topics, API sources, and mailing lists
- **Macro Argument**: A broad topic category (e.g., "technology", "finance", "healthcare") used to filter news content
- **News API Service**: An external free API that provides news articles and trending topics
- **PDF Newsletter**: The formatted document containing selected news articles for distribution
- **Mailing List**: A collection of email addresses that will receive the newsletter
- **Frontend Interface**: The Streamlit-based web interface for system configuration
- **Docker Container**: The isolated environment where the Newsletter System runs

## Requirements

### Requirement 1

**User Story:** As an admin user, I want to configure macro arguments for news selection, so that the newsletter contains relevant content for our employees.

#### Acceptance Criteria

1. WHEN the admin user accesses the macro arguments configuration page THEN the Newsletter System SHALL display a text input field for entering macro arguments
2. WHEN the admin user enters a macro argument and confirms the input THEN the Newsletter System SHALL create a visual bubble element displaying the argument text
3. WHEN a macro argument bubble is displayed THEN the Newsletter System SHALL persist the argument to the database
4. WHEN the admin user clicks on a macro argument bubble THEN the Newsletter System SHALL remove the argument from both the display and the database
5. WHEN the macro arguments page loads THEN the Newsletter System SHALL retrieve and display all previously saved macro arguments as bubbles

### Requirement 2

**User Story:** As an admin user, I want to select which news API services to use, so that I can control the sources of newsletter content.

#### Acceptance Criteria

1. WHEN the admin user accesses the API configuration page THEN the Newsletter System SHALL display a list of available free news API services including NewsAPI.org, GNews.io, and The Guardian API
2. WHEN the admin user selects an API service from the list THEN the Newsletter System SHALL enable that API for news fetching
3. WHEN the admin user deselects an API service THEN the Newsletter System SHALL disable that API and exclude it from news fetching
4. WHEN the admin user enters a custom API endpoint THEN the Newsletter System SHALL validate the endpoint format and add it to the available services
5. WHEN API selections are modified THEN the Newsletter System SHALL persist the configuration to the database

### Requirement 3

**User Story:** As an admin user, I want to configure email recipients for the newsletter, so that the right employees receive the content.

#### Acceptance Criteria

1. WHEN the admin user accesses the mailing list configuration page THEN the Newsletter System SHALL display a text input field for entering email addresses
2. WHEN the admin user enters an email address and confirms the input THEN the Newsletter System SHALL validate the email format and create a visual bubble element
3. WHEN an email address bubble is displayed THEN the Newsletter System SHALL persist the address to the database
4. WHEN the admin user clicks on an email address bubble THEN the Newsletter System SHALL remove the address from both the display and the database
5. WHEN the mailing list page loads THEN the Newsletter System SHALL retrieve and display all previously saved email addresses as bubbles

### Requirement 4

**User Story:** As the Newsletter System, I want to automatically fetch trending news based on configured macro arguments, so that the newsletter contains current and relevant content.

#### Acceptance Criteria

1. WHEN the weekly newsletter generation is triggered THEN the Newsletter System SHALL query each enabled news API service with the configured macro arguments
2. WHEN API responses are received THEN the Newsletter System SHALL parse and extract article titles, descriptions, URLs, and publication dates
3. WHEN articles are parsed THEN the Newsletter System SHALL classify each article into one or more topic categories based on the configured macro arguments
4. WHEN multiple API services return results THEN the Newsletter System SHALL aggregate and deduplicate articles based on title similarity
5. WHEN articles are collected THEN the Newsletter System SHALL rank them by relevance and recency
6. IF an API service fails to respond THEN the Newsletter System SHALL log the error and continue with remaining services

### Requirement 5

**User Story:** As the Newsletter System, I want to generate a well-formatted PDF newsletter, so that employees receive professional-looking content.

#### Acceptance Criteria

1. WHEN news articles have been collected THEN the Newsletter System SHALL generate a PDF document with a header containing the newsletter title and date
2. WHEN formatting the PDF THEN the Newsletter System SHALL group articles by topic sections with topic headings
3. WHEN formatting the PDF THEN the Newsletter System SHALL display each article with topic tags, title, summary, and source link with clear visual separation
4. WHEN the PDF is generated THEN the Newsletter System SHALL include a footer with AXA Italy branding
5. WHEN the PDF generation completes THEN the Newsletter System SHALL save the file to a local storage folder with a timestamp-based filename
6. WHEN the PDF is saved THEN the Newsletter System SHALL verify the file was written successfully before proceeding to email distribution

### Requirement 6

**User Story:** As the Newsletter System, I want to automatically email the newsletter to configured recipients, so that employees receive the content without manual intervention.

#### Acceptance Criteria

1. WHEN the PDF newsletter is successfully generated and saved THEN the Newsletter System SHALL check if automatic email sending is enabled before proceeding
2. WHEN automatic email sending is enabled and the PDF is ready THEN the Newsletter System SHALL retrieve all email addresses from the configured mailing lists
3. WHEN sending emails THEN the Newsletter System SHALL attach the PDF newsletter to each message
4. WHEN composing the email THEN the Newsletter System SHALL include a subject line with the newsletter date and a brief body message
5. WHEN emails are sent THEN the Newsletter System SHALL log the delivery status for each recipient
6. IF email delivery fails for any recipient THEN the Newsletter System SHALL log the error and continue sending to remaining recipients

### Requirement 7

**User Story:** As an admin user, I want to enable or disable automatic email sending, so that I can control whether newsletters are distributed automatically or only saved locally.

#### Acceptance Criteria

1. WHEN the admin user accesses the email configuration page THEN the Newsletter System SHALL display a toggle control for enabling or disabling automatic email sending
2. WHEN the admin user enables automatic email sending THEN the Newsletter System SHALL persist the enabled state to the database
3. WHEN the admin user disables automatic email sending THEN the Newsletter System SHALL persist the disabled state and prevent automatic email distribution
4. WHEN newsletter generation completes and automatic email sending is disabled THEN the Newsletter System SHALL save the PDF locally without sending emails
5. WHEN the email configuration page loads THEN the Newsletter System SHALL display the current state of the automatic email sending toggle

### Requirement 8

**User Story:** As a system administrator, I want the Newsletter System to run in a Docker container, so that it can be deployed consistently and isolated from other systems.

#### Acceptance Criteria

1. WHEN the Docker container is built THEN the Newsletter System SHALL include all required dependencies for Python, Streamlit, SQLite, and PDF generation
2. WHEN the container starts THEN the Newsletter System SHALL initialize the SQLite database with required tables if they do not exist
3. WHEN the container is running THEN the Newsletter System SHALL expose the Streamlit frontend on a configurable port
4. WHEN the container is stopped THEN the Newsletter System SHALL persist all configuration data and generated PDFs to mounted volumes
5. WHEN the Docker image is rebuilt THEN the Newsletter System SHALL use the --no-cache option to ensure fresh dependencies

### Requirement 9

**User Story:** As an admin user, I want to trigger newsletter generation manually or automatically on a schedule, so that I can test the system or have newsletters sent without manual intervention.

#### Acceptance Criteria

1. WHEN the admin user accesses the newsletter generation page THEN the Newsletter System SHALL display a button to trigger manual generation
2. WHEN the admin user clicks the generation button THEN the Newsletter System SHALL initiate the news fetching process
3. WHILE newsletter generation is in progress THEN the Newsletter System SHALL display a progress indicator
4. WHEN newsletter generation completes successfully THEN the Newsletter System SHALL display a success message with the PDF filename
5. IF newsletter generation fails THEN the Newsletter System SHALL display an error message with details about the failure
6. WHEN the admin user accesses the scheduling configuration section THEN the Newsletter System SHALL display options for setting the day and time for weekly automatic generation
7. WHEN the admin user configures a schedule THEN the Newsletter System SHALL persist the schedule settings to the database
8. WHEN the scheduled time arrives THEN the Newsletter System SHALL automatically trigger the newsletter generation and distribution process
9. WHEN automatic generation completes THEN the Newsletter System SHALL log the execution status and timestamp

### Requirement 10

**User Story:** As an admin user, I want to configure SMTP settings for email delivery, so that the Newsletter System can send emails through our mail server.

#### Acceptance Criteria

1. WHEN the admin user accesses the SMTP configuration page THEN the Newsletter System SHALL display input fields for SMTP host, port, username, and password
2. WHEN the admin user enters SMTP credentials THEN the Newsletter System SHALL encrypt the password before storing it in the database
3. WHEN the admin user saves SMTP settings THEN the Newsletter System SHALL validate the connection by attempting to authenticate with the mail server
4. IF SMTP validation fails THEN the Newsletter System SHALL display an error message with connection details
5. WHEN SMTP settings are successfully saved THEN the Newsletter System SHALL use these credentials for all email sending operations
