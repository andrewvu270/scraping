# Requirements Document

## Introduction

This system scrapes information about Ontario universities and colleges using Firecrawl, extracts structured data about institutions, programs, and admission requirements, and stores the data in a Supabase database. The system enables automated collection and maintenance of educational institution data for Ontario post-secondary institutions.

## Glossary

- **Scraper**: The system component responsible for web scraping operations
- **Firecrawl**: The third-party web scraping service used to extract data from websites
- **Supabase**: The cloud database platform used for data storage
- **Institution**: An Ontario university or college
- **Program**: An academic program offered by an institution (e.g., Computer Science, Nursing)
- **Admission_Requirements**: The criteria needed to apply to a program (GPA, essays, extracurriculars)
- **Data_Pipeline**: The complete flow from scraping to storage
- **Database_Schema**: The structure of tables and relationships in Supabase

## Requirements

### Requirement 1: Institution Discovery and Scraping

**User Story:** As a system operator, I want to scrape all Ontario universities and colleges, so that I can collect comprehensive data about post-secondary institutions.

#### Acceptance Criteria

1. THE Scraper SHALL identify all Ontario universities and colleges from a configured source list
2. WHEN an institution website is scraped, THE Scraper SHALL extract the institution name
3. WHEN an institution website is scraped, THE Scraper SHALL extract all available program listings
4. WHEN scraping fails for an institution, THE Scraper SHALL log the error with institution details and continue processing remaining institutions
5. THE Scraper SHALL use Firecrawl API for all web scraping operations

### Requirement 2: Program Data Extraction

**User Story:** As a system operator, I want to extract detailed program information, so that I can provide comprehensive program data to users.

#### Acceptance Criteria

1. WHEN a program page is scraped, THE Scraper SHALL extract the program name
2. WHEN a program page is scraped, THE Scraper SHALL extract the program description if available
3. WHEN a program page is scraped, THE Scraper SHALL extract the program type (undergraduate, graduate, diploma, certificate)
4. WHEN a program page contains admission requirements, THE Scraper SHALL extract all requirement details
5. WHEN program data is incomplete, THE Scraper SHALL store available fields and mark missing fields as null

### Requirement 3: Admission Requirements Extraction

**User Story:** As a system operator, I want to extract admission requirements for each program, so that prospective students can understand what is needed to apply.

#### Acceptance Criteria

1. WHEN admission requirements are present, THE Scraper SHALL extract minimum GPA requirements
2. WHEN admission requirements are present, THE Scraper SHALL extract essay requirements (whether required, word count, topics)
3. WHEN admission requirements are present, THE Scraper SHALL extract extracurricular requirements (whether required, types)
4. WHEN admission requirements are present, THE Scraper SHALL extract prerequisite course requirements
5. WHEN admission requirements are present, THE Scraper SHALL extract standardized test requirements (if applicable)

### Requirement 4: Database Schema and Storage

**User Story:** As a system operator, I want to store scraped data in a structured database, so that the data can be queried and accessed efficiently.

#### Acceptance Criteria

1. THE Database_Schema SHALL include an institutions table with fields for institution name, type, website URL, and metadata
2. THE Database_Schema SHALL include a programs table with fields for program name, description, type, institution reference, and metadata
3. THE Database_Schema SHALL include an admission_requirements table with fields for GPA, essay requirements, extracurricular requirements, prerequisites, and program reference
4. WHEN data is scraped, THE Data_Pipeline SHALL store institution data in Supabase before storing related program data
5. WHEN data is scraped, THE Data_Pipeline SHALL store program data in Supabase before storing related admission requirements
6. THE Data_Pipeline SHALL maintain referential integrity between institutions, programs, and admission requirements

### Requirement 5: Data Validation and Quality

**User Story:** As a system operator, I want to validate scraped data before storage, so that the database contains clean and reliable information.

#### Acceptance Criteria

1. WHEN storing institution data, THE Data_Pipeline SHALL validate that institution names are non-empty strings
2. WHEN storing program data, THE Data_Pipeline SHALL validate that program names are non-empty strings
3. WHEN storing GPA requirements, THE Data_Pipeline SHALL validate that GPA values are numeric and within valid range (0-100 or 0.0-4.0)
4. WHEN validation fails for a record, THE Data_Pipeline SHALL log the validation error with record details and skip storing that record
5. THE Data_Pipeline SHALL deduplicate institutions and programs based on name and institution combination

### Requirement 6: Error Handling and Logging

**User Story:** As a system operator, I want comprehensive error handling and logging, so that I can monitor the scraping process and troubleshoot issues.

#### Acceptance Criteria

1. WHEN a Firecrawl API error occurs, THE Scraper SHALL log the error with API response details and continue processing
2. WHEN a database connection error occurs, THE Data_Pipeline SHALL log the error and retry the operation up to 3 times
3. WHEN a database write fails, THE Data_Pipeline SHALL log the error with the data that failed to write
4. THE Scraper SHALL log the start and completion of each institution scraping operation
5. THE Data_Pipeline SHALL log summary statistics after completion (institutions processed, programs extracted, records stored, errors encountered)

### Requirement 7: Configuration and Extensibility

**User Story:** As a system operator, I want to configure the scraper through external configuration, so that I can modify behavior without code changes.

#### Acceptance Criteria

1. THE Scraper SHALL read Firecrawl API credentials from environment variables or configuration files
2. THE Scraper SHALL read Supabase connection details from environment variables or configuration files
3. THE Scraper SHALL read the list of institution URLs from a configuration file
4. WHERE rate limiting is needed, THE Scraper SHALL support configurable delays between requests
5. THE Scraper SHALL support configurable timeout values for scraping operations
