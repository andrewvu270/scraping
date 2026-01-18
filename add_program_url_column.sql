-- Add program_url column to programs table
-- Run this in your Supabase SQL Editor

ALTER TABLE programs ADD COLUMN IF NOT EXISTS program_url TEXT;

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_programs_url ON programs(program_url);

-- Verify the column was added
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'programs' 
ORDER BY ordinal_position;
