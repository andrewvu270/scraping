-- Ontario Education Scraper - Database Setup Script
-- Run this in your Supabase SQL Editor

-- Enable pgvector extension for vector embeddings (optional but recommended)
CREATE EXTENSION IF NOT EXISTS vector;

-- Create institutions table
CREATE TABLE IF NOT EXISTS institutions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name VARCHAR(200) NOT NULL UNIQUE,
  type VARCHAR(50) NOT NULL CHECK (type IN ('university', 'college')),
  website_url TEXT NOT NULL,
  scraped_at TIMESTAMP WITH TIME ZONE NOT NULL,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for institutions
CREATE INDEX IF NOT EXISTS idx_institutions_name ON institutions(name);
CREATE INDEX IF NOT EXISTS idx_institutions_type ON institutions(type);

-- Create programs table
CREATE TABLE IF NOT EXISTS programs (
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

-- Create indexes for programs
CREATE INDEX IF NOT EXISTS idx_programs_institution ON programs(institution_id);
CREATE INDEX IF NOT EXISTS idx_programs_name ON programs(name);
CREATE INDEX IF NOT EXISTS idx_programs_type ON programs(type);
-- HNSW index for fast vector similarity search (only used if embeddings are generated)
CREATE INDEX IF NOT EXISTS idx_programs_embedding ON programs USING hnsw (description_embedding vector_cosine_ops);

-- Create admission_requirements table
CREATE TABLE IF NOT EXISTS admission_requirements (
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

-- Create indexes for admission_requirements
CREATE INDEX IF NOT EXISTS idx_admission_requirements_program ON admission_requirements(program_id);
CREATE INDEX IF NOT EXISTS idx_admission_requirements_gpa ON admission_requirements(minimum_gpa);

-- Create hybrid search RPC function (optional - for semantic search)
CREATE OR REPLACE FUNCTION hybrid_search_programs(
  query_embedding vector(1536),
  min_gpa_filter float DEFAULT NULL,
  max_gpa_filter float DEFAULT NULL,
  program_type_filter text DEFAULT NULL,
  institution_type_filter text DEFAULT NULL,
  result_limit int DEFAULT 10
)
RETURNS TABLE (
  program_id uuid,
  program_name text,
  program_description text,
  program_type text,
  institution_name text,
  institution_type text,
  min_gpa float,
  similarity_score float
) AS $$
BEGIN
  RETURN QUERY
  SELECT 
    p.id as program_id,
    p.name as program_name,
    p.description as program_description,
    p.type as program_type,
    i.name as institution_name,
    i.type as institution_type,
    ar.minimum_gpa as min_gpa,
    -- Calculate cosine similarity (1 - cosine distance)
    (1 - (p.description_embedding <=> query_embedding))::float as similarity_score
  FROM programs p
  JOIN institutions i ON p.institution_id = i.id
  LEFT JOIN admission_requirements ar ON ar.program_id = p.id
  WHERE 
    -- Apply filters only if provided
    (min_gpa_filter IS NULL OR ar.minimum_gpa IS NULL OR ar.minimum_gpa <= min_gpa_filter)
    AND (max_gpa_filter IS NULL OR ar.minimum_gpa IS NULL OR ar.minimum_gpa >= max_gpa_filter)
    AND (program_type_filter IS NULL OR p.type = program_type_filter)
    AND (institution_type_filter IS NULL OR i.type = institution_type_filter)
    AND p.description_embedding IS NOT NULL  -- Only include programs with embeddings
  ORDER BY p.description_embedding <=> query_embedding  -- Sort by similarity
  LIMIT result_limit;
END;
$$ LANGUAGE plpgsql;

-- Verify tables were created
SELECT 
  'institutions' as table_name, 
  COUNT(*) as row_count 
FROM institutions
UNION ALL
SELECT 
  'programs' as table_name, 
  COUNT(*) as row_count 
FROM programs
UNION ALL
SELECT 
  'admission_requirements' as table_name, 
  COUNT(*) as row_count 
FROM admission_requirements;
