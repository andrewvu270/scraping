"""
Data Extractor - Task 9
Extracts structured data from scraped content
"""
import re
from typing import List, Optional
from src.models import Institution, Program, AdmissionRequirements, InstitutionType, ProgramType


class DataExtractor:
    """Extracts structured data from markdown/HTML content"""
    
    def extract_institution(self, content: str, url: str) -> Institution:
        """Extract institution information from scraped content
        
        Args:
            content: Scraped markdown content
            url: Institution URL
            
        Returns:
            Institution object
        """
        # Try to find institution name
        name = self._extract_institution_name(content, url)
        
        # Determine type
        inst_type = (InstitutionType.UNIVERSITY if 'university' in name.lower() or 'université' in name.lower()
                    else InstitutionType.COLLEGE)
        
        return Institution(name=name, type=inst_type, website_url=url)
    
    def _extract_institution_name(self, content: str, url: str) -> str:
        """Extract institution name from content or URL"""
        # Try to find official name in title or header
        title_patterns = [
            r'(?:Welcome to|About)\s+((?:University of|Université de)[\w\s]+)',
            r'((?:University of|Université de)[\w\s]+)(?:\s*\||$)',
            r'([\w\s]+University)(?:\s*\||$)',
            r'([\w\s]+College)(?:\s*\||$)',
        ]
        
        # Look in first 500 chars for title
        header = content[:500]
        for pattern in title_patterns:
            match = re.search(pattern, header, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up
                name = re.sub(r'\s+', ' ', name)
                # Remove common suffixes
                name = re.sub(r'\s*\|.*$', '', name)
                name = re.sub(r'\s*-.*$', '', name)
                if len(name) > 10 and len(name) < 100:  # Reasonable length
                    return name
        
        # Fallback: Use URL-based name mapping
        url_lower = url.lower()
        if 'utoronto' in url_lower or 'uoft' in url_lower:
            return 'University of Toronto'
        elif 'uwaterloo' in url_lower:
            return 'University of Waterloo'
        elif 'mcmaster' in url_lower:
            return 'McMaster University'
        elif 'uwo.ca' in url_lower or 'western' in url_lower:
            return 'Western University'
        elif 'queensu' in url_lower:
            return "Queen's University"
        elif 'yorku' in url_lower:
            return 'York University'
        elif 'torontomu' in url_lower or 'ryerson' in url_lower:
            return 'Toronto Metropolitan University'
        elif 'uottawa' in url_lower:
            return 'University of Ottawa'
        elif 'carleton' in url_lower:
            return 'Carleton University'
        elif 'uoguelph' in url_lower:
            return 'University of Guelph'
        
        # Last resort: extract from domain
        domain = url.split('//')[1].split('/')[0]
        name = domain.replace('www.', '').split('.')[0]
        return name.replace('-', ' ').title() + ' University'
    
    def extract_programs(self, content: str, institution_name: str, filter_keyword: str = None) -> List[Program]:
        """Extract programs from scraped content
        
        Args:
            content: Scraped markdown content
            institution_name: Name of institution
            filter_keyword: Optional keyword to filter programs (e.g., "engineering")
            
        Returns:
            List of Program objects
        """
        programs = []
        seen_names = set()
        
        # PRIORITY 1: Extract from markdown links (most reliable for listing pages)
        # Pattern: [Program Name](url)
        link_pattern = r'\[([^\]]+)\]\(([^\)]*(?:program|academic|study|degree|engineering)[^\)]*)\)'
        link_matches = re.findall(link_pattern, content, re.IGNORECASE)
        
        for program_name, url in link_matches:
            # Clean up name
            program_name = program_name.strip()
            program_name = re.sub(r'\s*→\s*$', '', program_name)  # Remove arrows
            program_name = re.sub(r'\s+', ' ', program_name)
            
            # Skip navigation links and generic text
            skip_keywords = ['learn more', 'discover', 'explore', 'find out', 'get tips', 
                           'take the', 'how to', 'about', 'home', 'contact', 'apply',
                           'browse', 'ranking', 'minor', 'certificate', 'view all',
                           'see all', 'read more', 'click here', 'find your']
            if any(kw in program_name.lower() for kw in skip_keywords):
                continue
            
            # Skip if starts with special characters (broken markdown)
            if program_name.startswith(('!', '[', ']', '#', '*')):
                continue
            
            # Skip if it's a question or sentence (contains multiple spaces or ends with ?)
            if '?' in program_name or program_name.count(' ') > 6:
                continue
            
            # Skip if it contains "QS" or "ranking" or "university" (likely not a program)
            if any(word in program_name.lower() for word in ['qs ', 'ranking', 'university', 'faculty of']):
                continue
            
            # Apply filter if specified
            if filter_keyword and filter_keyword.lower() not in program_name.lower():
                continue
            
            # Skip if too short or too long
            if len(program_name) < 3 or len(program_name) > 150:
                continue
            
            # Skip if already seen
            if program_name.lower() in seen_names:
                continue
            
            seen_names.add(program_name.lower())
            program_type = self._classify_program_type(program_name)
            
            programs.append(Program(
                name=program_name,
                type=program_type,
                institution_name=institution_name,
                description=None,
                program_url=url  # Save the actual URL!
            ))
        
        # PRIORITY 2: Full degree names with "of" or "in"
        degree_patterns = [
            r'Bachelor\s+of\s+(?:Engineering|Applied Science)\s+(?:in\s+)?[\w\s&,()-]+',
            r'Master\s+of\s+(?:Engineering|Applied Science)\s+(?:in\s+)?[\w\s&,()-]+',
            r'Honours\s+Bachelor\s+of\s+Engineering[\w\s&,()-]*',
            r'B\.?Eng\.?\s+(?:in\s+)?[\w\s&,()-]+',
            r'M\.?Eng\.?\s+(?:in\s+)?[\w\s&,()-]+',
        ]
        
        for pattern in degree_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                program_name = match.group(0).strip()
                program_name = re.sub(r'\s+', ' ', program_name)
                program_name = re.sub(r'\s*[,;]\s*$', '', program_name)
                
                if len(program_name) > 150 or program_name.lower() in seen_names:
                    continue
                
                seen_names.add(program_name.lower())
                program_type = self._classify_program_type(program_name)
                
                programs.append(Program(
                    name=program_name,
                    type=program_type,
                    institution_name=institution_name,
                    description=None
                ))
        
        return programs[:100]  # Limit to 100 most relevant
    
    def _extract_program_description(self, content: str, program_name: str) -> Optional[str]:
        """Extract description for a program from nearby text"""
        # Find the program name in content
        pattern = re.escape(program_name) + r'[\s\n]*([^\n]{50,300})'
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            desc = match.group(1).strip()
            # Clean up
            desc = re.sub(r'\s+', ' ', desc)
            return desc if len(desc) > 20 else None
        return None
    
    def _classify_program_type(self, program_name: str) -> ProgramType:
        """Classify program type based on name"""
        name_lower = program_name.lower()
        
        if any(word in name_lower for word in ['master', 'm.a', 'm.sc', 'm.eng', 'mba']):
            return ProgramType.GRADUATE
        elif any(word in name_lower for word in ['doctor', 'ph.d', 'phd']):
            return ProgramType.GRADUATE
        elif 'diploma' in name_lower:
            return ProgramType.DIPLOMA
        elif 'certificate' in name_lower:
            return ProgramType.CERTIFICATE
        else:
            return ProgramType.UNDERGRADUATE
    
    def extract_admission_requirements(self, content: str, program_name: str) -> Optional[AdmissionRequirements]:
        """Extract admission requirements from content
        
        Args:
            content: Scraped markdown content
            program_name: Name of program
            
        Returns:
            AdmissionRequirements object or None if no requirements found
        """
        requirements = AdmissionRequirements(program_name=program_name)
        found_any = False
        
        # Extract GPA
        gpa_info = self._extract_gpa(content)
        if gpa_info:
            requirements.minimum_gpa = gpa_info['gpa']
            requirements.gpa_scale = gpa_info['scale']
            found_any = True
        
        # Extract essay requirements
        if self._has_essay_requirement(content):
            requirements.essay_required = True
            requirements.essay_word_count = self._extract_essay_word_count(content)
            found_any = True
        
        # Extract extracurricular requirements
        if self._has_extracurricular_requirement(content):
            requirements.extracurriculars_required = True
            requirements.extracurricular_types = self._extract_extracurricular_types(content)
            found_any = True
        
        # Extract prerequisite courses
        prereqs = self._extract_prerequisites(content)
        if prereqs:
            requirements.prerequisite_courses = prereqs
            found_any = True
        
        # Extract standardized tests
        tests = self._extract_standardized_tests(content)
        if tests:
            requirements.standardized_tests = tests
            found_any = True
        
        return requirements if found_any else None
    
    def _extract_gpa(self, content: str) -> Optional[dict]:
        """Extract GPA requirement"""
        # Pattern for percentage (most common in Ontario)
        patterns = [
            r'(?:minimum|required|average|admission).*?(\d{2})%',
            r'(\d{2})%.*?(?:average|GPA|grade)',
            r'(?:GPA|average).*?(\d{2,3})(?:\s*%|\s+percent)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                gpa_val = float(match.group(1))
                if 50 <= gpa_val <= 100:  # Reasonable percentage range
                    return {'gpa': gpa_val, 'scale': '100'}
        
        # Pattern for 4.0 scale
        patterns_4_0 = [
            r'(?:GPA|average).*?(\d\.\d+).*?(?:4\.0|four)',
            r'(\d\.\d+).*?(?:GPA|average)',
        ]
        
        for pattern in patterns_4_0:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                gpa_val = float(match.group(1))
                if 0.0 <= gpa_val <= 4.0:
                    return {'gpa': gpa_val, 'scale': '4.0'}
        
        return None
    
    def _has_essay_requirement(self, content: str) -> bool:
        """Check if essay is required"""
        keywords = ['essay', 'personal statement', 'supplementary application', 'written submission']
        return any(re.search(rf'\b{kw}\b', content, re.IGNORECASE) for kw in keywords)
    
    def _extract_essay_word_count(self, content: str) -> Optional[int]:
        """Extract essay word count"""
        match = re.search(r'(\d+)\s*(?:word|words)', content, re.IGNORECASE)
        return int(match.group(1)) if match else None
    
    def _has_extracurricular_requirement(self, content: str) -> bool:
        """Check if extracurriculars are required"""
        keywords = ['extracurricular', 'volunteer', 'leadership', 'community service']
        return any(re.search(rf'\b{kw}\b', content, re.IGNORECASE) for kw in keywords)
    
    def _extract_extracurricular_types(self, content: str) -> List[str]:
        """Extract types of extracurriculars"""
        types = []
        keywords = {
            'volunteer': 'Volunteer Work',
            'leadership': 'Leadership',
            'sports': 'Sports',
            'community': 'Community Service'
        }
        
        for keyword, type_name in keywords.items():
            if re.search(rf'\b{keyword}\b', content, re.IGNORECASE):
                types.append(type_name)
        
        return types if types else None
    
    def _extract_prerequisites(self, content: str) -> Optional[List[str]]:
        """Extract prerequisite courses"""
        # Ontario course codes (e.g., MHF4U, SCH4U)
        matches = re.findall(r'\b[A-Z]{3}\d[A-Z]\d?\b', content)
        return list(set(matches)) if matches else None
    
    def _extract_standardized_tests(self, content: str) -> Optional[List[str]]:
        """Extract standardized test requirements"""
        tests = []
        test_keywords = ['SAT', 'ACT', 'GRE', 'GMAT', 'LSAT', 'MCAT']
        
        for test in test_keywords:
            if re.search(rf'\b{test}\b', content, re.IGNORECASE):
                tests.append(test)
        
        return tests if tests else None
