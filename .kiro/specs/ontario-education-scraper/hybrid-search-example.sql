-- Example Supabase RPC function for hybrid search
-- This combines exact filtering (GPA, program type) with semantic similarity search

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the hybrid search function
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

-- Example usage from Python:
-- 
-- # Generate embedding for user query
-- query_text = "I want to study artificial intelligence and machine learning"
-- query_embedding = embedding_service.generate_embedding(query_text)
-- 
-- # Call the RPC function
-- result = supabase.rpc(
--     'hybrid_search_programs',
--     {
--         'query_embedding': query_embedding,
--         'min_gpa_filter': 85.0,  # Student has 85% average
--         'program_type_filter': 'undergraduate',
--         'result_limit': 5
--     }
-- ).execute()
-- 
-- # Result contains programs that:
-- # 1. Require GPA <= 85% (exact filter)
-- # 2. Are undergraduate programs (exact filter)
-- # 3. Are semantically similar to "AI and machine learning" (vector search)
