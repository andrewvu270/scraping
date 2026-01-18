# Implementation Plan: Ontario Education Scraper

## Overview

This implementation plan breaks down the Ontario Education Scraper into discrete coding tasks. The system will be built in Python, using Firecrawl for web scraping and Supabase (PostgreSQL) for data storage. Tasks are ordered to build incrementally, with testing integrated throughout.

## Tasks

- [x] 1. Set up project structure and dependencies
  - Create Python project with virtual environment
  - Install dependencies: `firecrawl-py`, `supabase`, `python-dotenv`, `hypothesis` (for property testing), `openai` or `google-generativeai` (for embeddings)
  - Create directory structure: `src/`, `tests/`, `config/`
  - Set up `.env.example` file for environment variables
  - Create `requirements.txt` with all dependencies
  - _Requirements: 7.1, 7.2_

- [ ] 2. Implement Configuration Manager
  - [ ] 2.1 Create configuration module with environment variable loading
    - Implement `ConfigurationManager` class
    - Load Firecrawl API key from `FIRECRAWL_API_KEY` env var
    - Load Supabase URL and key from `SUPABASE_URL` and `SUPABASE_KEY` env vars
    - Load scraping parameters (delays, timeouts, retries) with defaults
    - _Requirements: 7.1, 7.2, 7.4, 7.5_
  
  - [ ] 2.2 Implement institution URL loading from JSON config file
    - Read `config/institutions.json` file
    - Parse JSON and extract institution URLs
    - Validate JSON structure
    - _Requirements: 7.3, 1.1_
  
  - [ ]* 2.3 Write property test for configuration loading completeness
    - **Property 1: Configuration Loading Completeness**
    - **Validates: Requirements 1.1**
  
  - [ ]* 2.4 Write unit tests for configuration manager
    - Test environment variable loading
    - Test config file parsing
    - Test missing config file handling
    - _Requirements: 7.1, 7.2, 7.3_

- [ ] 3. Implement Logger
  - [ ] 3.1 Create logging module with structured logging
    - Implement logger with JSON formatting
    - Support log levels: DEBUG, INFO, WARNING, ERROR
    - Include timestamp, level, category, message, context in all logs
    - _Requirements: 6.1, 6.3, 6.4, 6.5_
  
  - [ ]* 3.2 Write unit tests for logger
    - Test log entry formatting
    - Test different log levels
    - Test context inclusion
    - _Requirements: 6.1, 6.3, 6.4_

- [ ] 4. Set up Supabase database schema
  - [ ] 4.1 Create database migration script
    - Write SQL script to enable pgvector extension
    - Write SQL script to create `institutions` table
    - Write SQL script to create `programs` table with vector embedding column
    - Write SQL script to create `admission_requirements` table
    - Include all indexes (including HNSW vector index) and constraints from design
    - Create RPC function for hybrid search queries
    - _Requirements: 4.1, 4.2, 4.3_
  
  - [ ]* 4.2 Write unit tests to verify schema
    - Test that all tables exist
    - Test that all columns exist with correct types
    - Test that foreign key constraints are in place
    - Test that pgvector extension is enabled
    - Test that vector index exists
    - _Requirements: 4.1, 4.2, 4.3_

- [ ] 5. Implement Database Layer
  - [ ] 5.1 Create database connection module
    - Implement `DatabaseLayer` class with Supabase client
    - Implement `connect()` and `close()` methods
    - Handle connection errors with logging
    - _Requirements: 6.2_
  
  - [ ] 5.2 Implement institution CRUD operations
    - Implement `insert_institution()` method
    - Implement `institution_exists()` method
    - Handle unique constraint violations
    - _Requirements: 4.4, 5.5_
  
  - [ ] 5.3 Implement program CRUD operations
    - Implement `insert_program()` method with institution_id foreign key and vector embedding
    - Implement `program_exists()` method
    - Handle unique constraint violations
    - _Requirements: 4.5, 5.5_
  
  - [ ] 5.4 Implement admission requirements CRUD operations
    - Implement `insert_admission_requirements()` method with program_id foreign key
    - Handle unique constraint violations
    - _Requirements: 4.6_
  
  - [ ] 5.5 Implement retry logic for transient errors
    - Add retry decorator with exponential backoff (1s, 2s, 4s)
    - Retry up to 3 times on connection/timeout errors
    - Log each retry attempt
    - _Requirements: 6.2_
  
  - [ ]* 5.6 Write property test for insertion order preservation
    - **Property 6: Insertion Order Preservation**
    - **Validates: Requirements 4.4, 4.5**
  
  - [ ]* 5.7 Write property test for referential integrity
    - **Property 7: Referential Integrity Maintenance**
    - **Validates: Requirements 4.6**
  
  - [ ]* 5.8 Write property test for retry logic correctness
    - **Property 12: Retry Logic Correctness**
    - **Validates: Requirements 6.2**
  
  - [ ]* 5.9 Write unit tests for database layer
    - Test successful inserts
    - Test duplicate handling
    - Test foreign key constraint enforcement
    - Test connection error handling
    - _Requirements: 4.4, 4.5, 4.6, 5.5, 6.2_

- [ ] 6. Checkpoint - Ensure database layer tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 7. Implement Data Models
  - [ ] 7.1 Create data model classes
    - Implement `Institution` dataclass with validation
    - Implement `Program` dataclass with validation
    - Implement `AdmissionRequirements` dataclass with validation
    - Implement `InstitutionType` and `ProgramType` enums
    - _Requirements: 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ]* 7.2 Write unit tests for data models
    - Test dataclass instantiation
    - Test enum values
    - Test field types
    - _Requirements: 2.1, 2.2, 2.3_

- [ ] 8. Implement Validator
  - [ ] 8.1 Create validation module
    - Implement `Validator` class
    - Implement `validate_institution()` method (non-empty name, valid URL)
    - Implement `validate_program()` method (non-empty name, valid type)
    - Implement `validate_admission_requirements()` method (GPA range 0-4.0 or 0-100)
    - Return `ValidationResult` with errors list
    - _Requirements: 5.1, 5.2, 5.3_
  
  - [ ] 8.2 Implement deduplication methods
    - Implement `deduplicate_institutions()` by name
    - Implement `deduplicate_programs()` by name + institution
    - _Requirements: 5.5_
  
  - [ ]* 8.3 Write property test for validation rejection
    - **Property 8: Validation Rejection of Invalid Data**
    - **Validates: Requirements 5.1, 5.2, 5.3**
  
  - [ ]* 8.4 Write property test for validation error logging
    - **Property 9: Validation Error Logging**
    - **Validates: Requirements 5.4**
  
  - [ ]* 8.5 Write property test for deduplication correctness
    - **Property 10: Deduplication Correctness**
    - **Validates: Requirements 5.5**
  
  - [ ]* 8.6 Write unit tests for validator
    - Test validation with valid data
    - Test validation with invalid data (empty strings, out-of-range GPA)
    - Test deduplication with duplicates
    - Test deduplication with unique records
    - _Requirements: 5.1, 5.2, 5.3, 5.5_

- [ ] 9. Implement Data Extractor
  - [ ] 9.1 Create extraction module for institutions
    - Implement `DataExtractor` class
    - Implement `extract_institution()` method
    - Use regex patterns to find institution name in content
    - Determine institution type (university vs college) from name/content
    - _Requirements: 1.2_
  
  - [ ] 9.2 Implement program extraction
    - Implement `extract_programs()` method
    - Use regex patterns to find program names
    - Extract program descriptions (optional)
    - Classify program type (undergraduate, graduate, diploma, certificate)
    - Handle missing optional fields with null
    - _Requirements: 2.1, 2.2, 2.3, 2.5_
  
  - [ ] 9.3 Implement admission requirements extraction
    - Implement `extract_admission_requirements()` method
    - Extract GPA with regex patterns ("3.5 GPA", "85%", "B+ average")
    - Extract essay requirements (keywords: "essay", "personal statement")
    - Extract extracurricular requirements (keywords: "extracurricular", "volunteer")
    - Extract prerequisite courses (course codes like "MHF4U")
    - Extract standardized tests (keywords: "SAT", "ACT", "GRE")
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ] 9.4 Implement embedding generation
    - Create `EmbeddingService` class
    - Implement `is_enabled()` method to check if OpenAI key is configured
    - Implement `generate_embedding()` method using OpenAI API (returns None if key missing)
    - Generate 1536-dimension embeddings from program descriptions
    - Handle API errors and rate limiting
    - Cache embeddings to avoid redundant API calls
    - Gracefully skip embeddings if OpenAI key is not provided
    - _Requirements: 4.2_
  
  - [ ]* 9.5 Write property test for institution data extraction
    - **Property 2: Institution Data Extraction Completeness**
    - **Validates: Requirements 1.2, 1.3**
  
  - [ ]* 9.6 Write property test for program data extraction
    - **Property 4: Program Data Extraction Completeness**
    - **Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**
  
  - [ ]* 9.7 Write property test for admission requirements extraction
    - **Property 5: Admission Requirements Extraction Completeness**
    - **Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**
  
  - [ ]* 9.8 Write unit tests for data extractor
    - Test extraction from sample University of Toronto page
    - Test extraction from sample University of Waterloo page
    - Test extraction with missing fields
    - Test extraction with various GPA formats
    - Test extraction with special characters
    - _Requirements: 1.2, 2.1, 2.2, 2.3, 3.1, 3.2, 3.3, 3.4, 3.5_
  
  - [ ]* 9.9 Write unit tests for embedding service
    - Test embedding generation with sample text (when key is provided)
    - Test embedding dimension (should be 1536)
    - Test graceful degradation when OpenAI key is missing (returns None)
    - Test API error handling
    - Test rate limiting handling
    - _Requirements: 4.2_

- [ ] 10. Checkpoint - Ensure extraction and validation tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [ ] 11. Implement Scraper Service
  - [ ] 11.1 Create Firecrawl client wrapper
    - Initialize Firecrawl client with API key
    - Implement `scrape_page()` method using Firecrawl `/scrape` endpoint
    - Implement `crawl_site()` method using Firecrawl `/crawl` endpoint
    - Request markdown format for easier parsing
    - Handle Firecrawl API errors (rate limiting, server errors)
    - _Requirements: 1.5_
  
  - [ ] 11.2 Implement main scraper orchestration
    - Implement `ScraperService` class
    - Implement `scrape_all_institutions()` method
    - Iterate through institution URLs from config
    - Call Firecrawl for each institution
    - Respect configurable delays between requests
    - Respect configurable timeouts
    - Log start and completion for each institution
    - _Requirements: 1.1, 1.4, 6.4, 7.4, 7.5_
  
  - [ ] 11.3 Implement error handling and continuation
    - Catch and log Firecrawl API errors
    - Continue processing remaining institutions on failure
    - Collect all errors for summary
    - _Requirements: 1.4, 6.1_
  
  - [ ]* 11.4 Write property test for scraper resilience
    - **Property 3: Scraper Resilience to Individual Failures**
    - **Validates: Requirements 1.4**
  
  - [ ]* 11.5 Write property test for error logging completeness
    - **Property 11: Error Logging Completeness**
    - **Validates: Requirements 6.1, 6.3**
  
  - [ ]* 11.6 Write property test for operation logging
    - **Property 13: Operation Logging Completeness**
    - **Validates: Requirements 6.4**
  
  - [ ]* 11.7 Write property test for configurable delay enforcement
    - **Property 15: Configurable Delay Enforcement**
    - **Validates: Requirements 7.4**
  
  - [ ]* 11.8 Write property test for configurable timeout enforcement
    - **Property 16: Configurable Timeout Enforcement**
    - **Validates: Requirements 7.5**
  
  - [ ]* 11.9 Write unit tests for scraper service
    - Test scraping with mocked Firecrawl responses
    - Test error handling for API failures
    - Test rate limiting handling
    - Test timeout handling
    - _Requirements: 1.4, 6.1, 7.4, 7.5_

- [ ] 12. Implement Data Pipeline Integration
  - [ ] 12.1 Create main pipeline orchestrator
    - Implement `DataPipeline` class
    - Coordinate scraper, extractor, validator, and database layer
    - For each institution: scrape → extract → validate → store
    - Maintain insertion order (institutions before programs before requirements)
    - _Requirements: 4.4, 4.5_
  
  - [ ] 12.2 Implement summary statistics tracking
    - Track institutions processed count
    - Track programs extracted count
    - Track records stored count
    - Track errors encountered count
    - Log summary at completion
    - _Requirements: 6.5_
  
  - [ ]* 12.3 Write property test for summary statistics accuracy
    - **Property 14: Summary Statistics Accuracy**
    - **Validates: Requirements 6.5**
  
  - [ ]* 12.4 Write integration tests for complete pipeline
    - Test end-to-end with mocked Firecrawl and test database
    - Test with 2-3 test institutions
    - Verify data in database matches expected structure
    - Verify summary statistics
    - Test error handling for one failed institution
    - _Requirements: 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 4.4, 4.5, 6.5_

- [ ] 13. Create main entry point and CLI
  - [ ] 13.1 Implement command-line interface
    - Create `main.py` with CLI using `argparse`
    - Support `--config` flag for config file path
    - Support `--dry-run` flag for testing without database writes
    - Support `--institutions` flag to scrape specific institutions
    - Initialize all components and run pipeline
    - _Requirements: 7.3_
  
  - [ ]* 13.2 Write unit tests for CLI
    - Test argument parsing
    - Test dry-run mode
    - Test specific institution filtering
    - _Requirements: 7.3_

- [ ] 14. Create example configuration and documentation
  - [ ] 14.1 Create example configuration file
    - Create `config/institutions.example.json` with 5-10 Ontario institutions
    - Include University of Toronto, University of Waterloo, McMaster, etc.
    - Document JSON structure
    - _Requirements: 7.3_
  
  - [ ] 14.2 Create README with setup and usage instructions
    - Document installation steps
    - Document environment variable setup
    - Document how to run the scraper
    - Include example commands
    - Document configuration file format
    - _Requirements: 7.1, 7.2, 7.3_

- [ ] 15. Final checkpoint - Run complete system test
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Property tests validate universal correctness properties with minimum 100 iterations
- Unit tests validate specific examples and edge cases
- Integration tests verify end-to-end functionality
- The implementation uses Python with Firecrawl and Supabase libraries
