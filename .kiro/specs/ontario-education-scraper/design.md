# Design Document: Ontario Education Scraper

## Overview

The Ontario Education Scraper is a data pipeline system that automatically collects information about Ontario universities and colleges, including their programs and admission requirements. The system uses [Firecrawl](https://docs.firecrawl.dev) for web scraping and [Supabase](https://supabase.com) (PostgreSQL) for data storage.

**Key Components:**
- **Scraper Service**: Orchestrates the scraping workflow using Firecrawl API
- **Data Extractor**: Parses scraped content and extracts structured data
- **Database Layer**: Manages Supabase connections and data persistence
- **Configuration Manager**: Handles API credentials and institution URLs

**Technology Stack:**
- Firecrawl API for web scraping (handles JavaScript rendering, anti-bot mechanisms)
- Supabase (PostgreSQL) for data storage with pgvector extension for hybrid relational + vector database
- Python for implementation
- OpenAI or Gemini API for generating embeddings

## Architecture

### High-Level Architecture

```mermaid
graph TD
    A[Configuration File] --> B[Scraper Service]
    B --> C[Firecrawl API]
    C --> D[Data Extractor]
    D --> E[Validator]
    E --> F[Database Layer]
    F --> G[Supabase PostgreSQL]
    B --> H[Logger]
    E --> H
    F --> H
```

### Component Responsibilities

**1. Configuration Manager**
- Loads institution URLs from configuration file
- Provides Firecrawl API credentials from environment variables
- Provides Supabase connection details from environment variables
- Manages scraping parameters (timeouts, delays, retry limits)

**2. Scraper Service**
- Iterates through configured institution URLs
- Calls Firecrawl API to scrape each institution's website
- Handles rate limiting with configurable delays
- Implements retry logic for failed requests
- Coordinates the overall scraping workflow

**3. Data Extractor**
- Parses markdown/HTML content from Firecrawl responses
- Identifies program listings and details
- Extracts admission requirements using pattern matching
- Structures raw data into domain objects

**4. Validator**
- Validates institution data (non-empty names, valid URLs)
- Validates program data (non-empty names, valid types)
- Validates admission requirements (GPA ranges, numeric values)
- Deduplicates institutions and programs
- Returns validation errors with context

**5. Database Layer**
- Manages Supabase client connection
- Implements CRUD operations for institutions, programs, and requirements
- Maintains referential integrity
- Implements retry logic for transient database errors
- Handles batch inserts for efficiency

**6. Logger**
- Logs scraping progress (start/completion per institution)
- Logs errors with full context
- Logs validation failures
- Generates summary statistics at completion

**7. Embedding Service**
- Generates vector embeddings from program descriptions
- Uses OpenAI or Gemini API for embedding generation
- Produces 1536-dimension vectors for semantic search
- Handles API rate limiting and errors
- Caches embeddings to reduce API costs

## Components and Interfaces

### Configuration Manager

```
interface ConfigurationManager {
  getInstitutionUrls(): string[]
  getFirecrawlApiKey(): string
  getSupabaseUrl(): string
  getSupabaseKey(): string
  getRequestDelay(): number
  getRequestTimeout(): number
  getMaxRetries(): number
}
```

**Configuration File Format (JSON):**
```json
{
  "institutions": [
    {
      "name": "University of Toronto",
      "url": "https://www.utoronto.ca",
      "programsPath": "/programs"
    },
    {
      "name": "University of Waterloo",
      "url": "https://uwaterloo.ca",
      "programsPath": "/programs"
    }
  ],
  "scraping": {
    "requestDelayMs": 1000,
    "requestTimeoutMs": 30000,
    "maxRetries": 3
  }
}
```

**Environment Variables:**
- `FIRECRAWL_API_KEY`: Firecrawl API authentication key (required)
- `SUPABASE_URL`: Supabase project URL (required)
- `SUPABASE_KEY`: Supabase API key - anon key for client operations (required)
- `OPENAI_API_KEY`: API key for generating embeddings (optional - leave empty to skip vector search)

### Scraper Service

```
interface ScraperService {
  scrapeAllInstitutions(): Promise<ScrapeResult>
  scrapeInstitution(url: string): Promise<InstitutionData>
}

interface ScrapeResult {
  institutionsProcessed: number
  programsExtracted: number
  recordsStored: number
  errors: Error[]
}

interface InstitutionData {
  name: string
  url: string
  programs: ProgramData[]
}
```

**Firecrawl Integration:**
- Uses `/scrape` endpoint for single-page scraping
- Uses `/crawl` endpoint for multi-page scraping (programs across multiple pages)
- Requests markdown format for easier parsing
- Includes metadata extraction for page titles and descriptions

### Data Extractor

```
interface DataExtractor {
  extractInstitution(content: string, url: string): Institution
  extractPrograms(content: string): Program[]
  extractAdmissionRequirements(content: string): AdmissionRequirements
}

interface Institution {
  name: string
  type: InstitutionType
  websiteUrl: string
  scrapedAt: Date
}

enum InstitutionType {
  UNIVERSITY = "university"
  COLLEGE = "college"
}

interface Program {
  name: string
  description: string | null
  type: ProgramType
  institutionName: string
}

enum ProgramType {
  UNDERGRADUATE = "undergraduate"
  GRADUATE = "graduate"
  DIPLOMA = "diploma"
  CERTIFICATE = "certificate"
}

interface AdmissionRequirements {
  programName: string
  minimumGpa: number | null
  gpaScale: string | null  // "4.0" or "100"
  essayRequired: boolean
  essayWordCount: number | null
  essayTopics: string[] | null
  extracurricularsRequired: boolean
  extracurricularTypes: string[] | null
  prerequisiteCourses: string[] | null
  standardizedTests: string[] | null
}
```

**Extraction Strategy:**
- Use regex patterns to identify GPA mentions (e.g., "minimum 3.0 GPA", "80% average")
- Look for keywords: "essay", "personal statement", "supplementary application"
- Look for keywords: "extracurricular", "volunteer", "leadership"
- Parse course codes for prerequisites (e.g., "MHF4U", "SCH4U")
- Handle variations in formatting across different institution websites

### Validator

```
interface Validator {
  validateInstitution(institution: Institution): ValidationResult
  validateProgram(program: Program): ValidationResult
  validateAdmissionRequirements(requirements: AdmissionRequirements): ValidationResult
  deduplicateInstitutions(institutions: Institution[]): Institution[]
  deduplicatePrograms(programs: Program[]): Program[]
}

interface ValidationResult {
  isValid: boolean
  errors: ValidationError[]
}

interface ValidationError {
  field: string
  message: string
  value: any
}
```

**Validation Rules:**
- Institution name: non-empty string, max 200 characters
- Program name: non-empty string, max 300 characters
- GPA (if present): numeric, 0-4.0 or 0-100 depending on scale
- URLs: valid HTTP/HTTPS format
- Deduplication: by (institution name) for institutions, (program name + institution) for programs

### Database Layer

```
interface DatabaseLayer {
  connect(): Promise<void>
  insertInstitution(institution: Institution): Promise<string>
  insertProgram(program: Program, institutionId: string): Promise<string>
  insertAdmissionRequirements(requirements: AdmissionRequirements, programId: string): Promise<void>
  institutionExists(name: string): Promise<boolean>
  programExists(name: string, institutionId: string): Promise<boolean>
  hybridSearch(query: string, filters: SearchFilters): Promise<Program[]>
  close(): Promise<void>
}

interface SearchFilters {
  minGpa?: number
  maxGpa?: number
  institutionType?: InstitutionType
  programType?: ProgramType
  limit?: number
}
```

**Retry Logic:**
- Retry database operations up to 3 times on transient errors
- Exponential backoff: 1s, 2s, 4s
- Log each retry attempt
- Fail permanently after max retries exceeded

### Embedding Service

```
interface EmbeddingService {
  isEnabled(): boolean
  generateEmbedding(text: string): Promise<number[] | null>
  batchGenerateEmbeddings(texts: string[]): Promise<(number[] | null)[]>
}
```

**Implementation Details:**
- Uses OpenAI `text-embedding-3-small` model (if API key is provided)
- Generates 1536-dimension vectors
- Returns `null` if OpenAI key is not configured (graceful degradation)
- Implements rate limiting (e.g., 3000 requests/min for OpenAI)
- Caches embeddings in memory to avoid redundant API calls
- Handles API errors with retry logic
- Batches requests when possible for efficiency

**Graceful Degradation:**
- If `OPENAI_API_KEY` is empty/missing, embedding service returns `null`
- Programs are stored without embeddings (description_embedding column is NULL)
- System works in "relational-only" mode with exact filtering
- Vector search features are disabled but basic scraping continues

## Data Models

### Database Schema

**institutions table:**
```sql
CREATE TABLE institutions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(200) NOT NULL UNIQUE,
  type VARCHAR(50) NOT NULL CHECK (type IN ('university', 'college')),
  website_url TEXT NOT NULL,
  scraped_at TIMESTAMP WITH TIME ZONE NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_institutions_name ON institutions(name);
CREATE INDEX idx_institutions_type ON institutions(type);
```

**programs table:**
```sql
CREATE TABLE programs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  institution_id UUID NOT NULL REFERENCES institutions(id) ON DELETE CASCADE,
  name VARCHAR(300) NOT NULL,
  description TEXT,
  type VARCHAR(50) NOT NULL CHECK (type IN ('undergraduate', 'graduate', 'diploma', 'certificate')),
  -- Vector embedding for semantic search (OPTIONAL - only if OpenAI key is provided)
  -- 1536 dimensions for OpenAI text-embedding-3-small model
  description_embedding vector(1536),
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  UNIQUE(institution_id, name)
);

CREATE INDEX idx_programs_institution ON programs(institution_id);
CREATE INDEX idx_programs_name ON programs(name);
CREATE INDEX idx_programs_type ON programs(type);
-- HNSW index for fast vector similarity search (only used if embeddings are generated)
CREATE INDEX idx_programs_embedding ON programs USING hnsw (description_embedding vector_cosine_ops);
```

**admission_requirements table:**
```sql
CREATE TABLE admission_requirements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  program_id UUID NOT NULL REFERENCES programs(id) ON DELETE CASCADE,
  minimum_gpa DECIMAL(4,2),
  gpa_scale VARCHAR(10),
  essay_required BOOLEAN DEFAULT FALSE,
  essay_word_count INTEGER,
  essay_topics TEXT[],
  extracurriculars_required BOOLEAN DEFAULT FALSE,
  extracurricular_types TEXT[],
  prerequisite_courses TEXT[],
  standardized_tests TEXT[],
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  UNIQUE(program_id)
);

CREATE INDEX idx_admission_requirements_program ON admission_requirements(program_id);
CREATE INDEX idx_admission_requirements_gpa ON admission_requirements(minimum_gpa);
```

### Data Flow

1. **Configuration Loading**: Load institution URLs and credentials
2. **Institution Scraping**: For each institution URL:
   - Call Firecrawl API to scrape institution homepage
   - Extract institution name and type
   - Validate institution data
   - Check if institution exists in database
   - Insert institution if new
3. **Program Discovery**: For each institution:
   - Call Firecrawl crawl endpoint to discover program pages
   - Extract program listings
   - For each program, scrape detailed program page
4. **Program Data Extraction**: For each program page:
   - Extract program name, description, type
   - Extract admission requirements
   - Generate vector embedding from program description using OpenAI/Gemini API
   - Validate program and requirements data
5. **Data Storage**: For each valid program:
   - Check if program exists (by name + institution)
   - Insert program with both relational data and vector embedding if new
   - Insert admission requirements if present
6. **Logging**: Log summary statistics and errors

### Hybrid Search Strategy

The system supports both exact filtering and semantic search:

**Exact Filtering (Relational)**:
- Filter by minimum GPA requirements
- Filter by institution type (university vs college)
- Filter by program type (undergraduate, graduate, etc.)
- Filter by specific prerequisite courses

**Semantic Search (Vector)**:
- Find programs similar to a student's interests ("I want to study AI and robotics")
- Match extracurricular activities to program values ("leadership experience" matches "community engagement")
- Discover programs based on essay themes and values

**Hybrid Query Example**:
```sql
-- Find programs matching GPA requirement AND semantically similar to query
SELECT p.name, p.description, i.name as institution,
       1 - (p.description_embedding <=> query_embedding) as similarity
FROM programs p
JOIN institutions i ON p.institution_id = i.id
JOIN admission_requirements ar ON ar.program_id = p.id
WHERE ar.minimum_gpa <= 85  -- Exact filter
ORDER BY p.description_embedding <=> query_embedding  -- Semantic ranking
LIMIT 10;
```



## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Configuration Loading Completeness
*For any* valid configuration file containing institution URLs, loading the configuration should result in all institutions being available to the scraper with no URLs missing.
**Validates: Requirements 1.1**

### Property 2: Institution Data Extraction Completeness
*For any* scraped institution page containing institution name and program listings, the extractor should successfully extract the institution name and identify all program links present in the content.
**Validates: Requirements 1.2, 1.3**

### Property 3: Scraper Resilience to Individual Failures
*For any* list of institutions where some scraping operations fail, the scraper should continue processing all remaining institutions and log each failure with institution details.
**Validates: Requirements 1.4**

### Property 4: Program Data Extraction Completeness
*For any* scraped program page, the extractor should extract all present fields (name, description, type, admission requirements) and mark absent fields as null without failing.
**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5**

### Property 5: Admission Requirements Extraction Completeness
*For any* program page containing admission requirements text, the extractor should identify and extract all requirement types present (GPA, essays, extracurriculars, prerequisites, standardized tests) regardless of formatting variations.
**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5**

### Property 6: Insertion Order Preservation
*For any* scraped data, institutions must be inserted into the database before their associated programs, and programs must be inserted before their associated admission requirements.
**Validates: Requirements 4.4, 4.5**

### Property 7: Referential Integrity Maintenance
*For any* data stored in the database, all program records should reference existing institution IDs, and all admission requirement records should reference existing program IDs.
**Validates: Requirements 4.6**

### Property 8: Validation Rejection of Invalid Data
*For any* data record with invalid fields (empty institution names, empty program names, or out-of-range GPA values), the validator should reject the record and return validation errors without storing it.
**Validates: Requirements 5.1, 5.2, 5.3**

### Property 9: Validation Error Logging
*For any* record that fails validation, the system should log the validation error with the specific field, error message, and the invalid value, then skip storing that record.
**Validates: Requirements 5.4**

### Property 10: Deduplication Correctness
*For any* set of institutions or programs containing duplicates (same name for institutions, same name+institution for programs), the deduplication process should result in only unique records being stored.
**Validates: Requirements 5.5**

### Property 11: Error Logging Completeness
*For any* error that occurs during scraping or database operations (API errors, connection errors, write failures), the system should log the error with full context (error details, affected data, timestamp) before continuing or retrying.
**Validates: Requirements 6.1, 6.3**

### Property 12: Retry Logic Correctness
*For any* transient database connection error, the system should retry the operation up to 3 times with exponential backoff before failing permanently, logging each retry attempt.
**Validates: Requirements 6.2**

### Property 13: Operation Logging Completeness
*For any* institution scraping operation, the system should log both the start and completion events with institution identifiers and timestamps.
**Validates: Requirements 6.4**

### Property 14: Summary Statistics Accuracy
*For any* completed scraping run, the summary statistics should accurately reflect the counts of institutions processed, programs extracted, records stored, and errors encountered.
**Validates: Requirements 6.5**

### Property 15: Configurable Delay Enforcement
*For any* configured request delay value, the scraper should wait at least that duration between consecutive requests to the same domain.
**Validates: Requirements 7.4**

### Property 16: Configurable Timeout Enforcement
*For any* configured timeout value, scraping operations should be terminated if they exceed the timeout duration, with appropriate error logging.
**Validates: Requirements 7.5**

## Error Handling

### Error Categories

**1. Network and API Errors**
- Firecrawl API rate limiting (429 status)
- Firecrawl API errors (4xx, 5xx status codes)
- Network timeouts
- DNS resolution failures

**Handling Strategy:**
- Log error with full API response
- Continue processing remaining institutions
- Include failed institutions in error summary
- Do not retry API errors (except rate limiting)
- For rate limiting: wait and retry with exponential backoff

**2. Data Extraction Errors**
- Malformed HTML/markdown content
- Missing expected data fields
- Unparseable GPA formats
- Ambiguous program types

**Handling Strategy:**
- Log extraction error with content sample
- Store partial data with null for missing fields
- Mark record with extraction_errors metadata field
- Continue processing

**3. Validation Errors**
- Empty required fields
- Out-of-range numeric values
- Invalid URL formats
- Duplicate records

**Handling Strategy:**
- Log validation error with field details
- Skip storing invalid record
- Continue processing remaining records
- Include validation failures in summary

**4. Database Errors**
- Connection failures
- Write failures
- Constraint violations
- Timeout errors

**Handling Strategy:**
- Retry transient errors (connection, timeout) up to 3 times
- Log each retry attempt
- For constraint violations: log and skip record
- For permanent failures: log and fail the operation
- Maintain transaction boundaries to prevent partial writes

### Error Logging Format

All errors should be logged with:
- Timestamp (ISO 8601 format)
- Error type/category
- Error message
- Context (institution name, program name, URL, etc.)
- Stack trace (for unexpected errors)
- Affected data (sanitized, no sensitive info)

Example log entry:
```json
{
  "timestamp": "2025-01-15T10:30:45Z",
  "level": "ERROR",
  "category": "extraction",
  "message": "Failed to extract GPA from admission requirements",
  "context": {
    "institution": "University of Toronto",
    "program": "Computer Science",
    "url": "https://example.com/programs/cs"
  },
  "details": "No GPA pattern matched in content",
  "contentSample": "Admission requirements: Strong academic..."
}
```

## Testing Strategy

### Dual Testing Approach

This system requires both unit tests and property-based tests for comprehensive coverage:

**Unit Tests** focus on:
- Specific examples of data extraction (known institution pages)
- Edge cases (empty content, malformed HTML, special characters)
- Error conditions (API failures, database errors)
- Configuration loading with specific config files
- Database schema verification

**Property-Based Tests** focus on:
- Universal properties across all inputs (extraction completeness, validation rules)
- Comprehensive input coverage through randomization
- Invariants that must hold (referential integrity, insertion order)
- Error handling behavior across random failure scenarios

Both approaches are complementary and necessary. Unit tests catch concrete bugs with specific examples, while property tests verify general correctness across a wide range of inputs.

### Property-Based Testing Configuration

**Testing Library:**
- Python: Use [Hypothesis](https://hypothesis.readthedocs.io/) for property-based testing
- TypeScript: Use [fast-check](https://fast-check.dev/) for property-based testing

**Test Configuration:**
- Minimum 100 iterations per property test (due to randomization)
- Each property test must reference its design document property
- Tag format: **Feature: ontario-education-scraper, Property {number}: {property_text}**

**Example Property Test Structure (Python with Hypothesis):**
```python
from hypothesis import given, strategies as st

# Feature: ontario-education-scraper, Property 1: Configuration Loading Completeness
@given(st.lists(st.text(min_size=1), min_size=1))
def test_configuration_loading_completeness(institution_urls):
    """For any valid configuration file containing institution URLs,
    loading the configuration should result in all institutions being
    available to the scraper with no URLs missing."""
    
    config = create_test_config(institution_urls)
    loaded_urls = config_manager.get_institution_urls()
    
    assert len(loaded_urls) == len(institution_urls)
    assert set(loaded_urls) == set(institution_urls)
```

### Unit Testing Focus Areas

**1. Data Extraction Examples**
- Test extraction from real University of Toronto program page
- Test extraction from real University of Waterloo program page
- Test extraction with missing optional fields
- Test extraction with various GPA formats ("3.5 GPA", "85%", "B+ average")

**2. Edge Cases**
- Empty content handling
- Content with no programs found
- Programs with no admission requirements
- Special characters in institution/program names
- Very long descriptions (truncation)

**3. Database Operations**
- Schema verification (tables exist with correct columns)
- Foreign key constraint enforcement
- Unique constraint enforcement
- Cascade delete behavior

**4. Error Scenarios**
- Firecrawl API returns 429 (rate limit)
- Firecrawl API returns 500 (server error)
- Database connection timeout
- Invalid configuration file format

### Integration Testing

**End-to-End Test:**
1. Set up test Supabase database
2. Create test configuration with 2-3 test institutions
3. Mock Firecrawl API responses with realistic data
4. Run complete scraping pipeline
5. Verify data in database matches expected structure
6. Verify summary statistics are accurate
7. Verify error handling for one failed institution

**Test Data:**
- Use real Ontario institution websites for integration tests
- Create mock responses based on actual page structures
- Include variety of program types and requirement formats

### Performance Considerations

While not explicitly tested in unit/property tests, the system should be designed with these performance characteristics:

- Handle 50+ institutions without memory issues
- Process 1000+ programs efficiently
- Batch database inserts where possible (10-50 records per batch)
- Respect rate limits (configurable delay between requests)
- Complete full scraping run in reasonable time (< 1 hour for all Ontario institutions)
