# Ontario Education Scraper

A data pipeline system that automatically collects information about Ontario universities and colleges, including their programs and admission requirements.

## Features

- Scrapes Ontario university and college websites using Firecrawl
- Extracts structured data about institutions, programs, and admission requirements
- Stores data in Supabase (PostgreSQL) database
- Comprehensive error handling and logging
- Property-based testing for correctness validation

## Setup

### Prerequisites

- Python 3.8 or higher
- Firecrawl API key ([Get one here](https://firecrawl.dev))
- Supabase project with database access ([Create one here](https://supabase.com))

### Installation

#### Quick Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**macOS/Linux:**
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:
- Create a virtual environment
- Install all dependencies
- Provide next steps

#### Manual Setup

1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate the virtual environment:
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### Configuration

1. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Fill in your Firecrawl API key and Supabase credentials

2. Configure institutions to scrape:
   - Create `config/institutions.json` (example will be provided in later tasks)

### Configuration

Edit `config/institutions.json` to specify which Ontario institutions to scrape (configuration file will be created in a later task).

## Dependencies

The project uses the following key dependencies:

- **firecrawl-py** (0.0.16): Web scraping via Firecrawl API
- **supabase** (2.3.4): Database client for Supabase/PostgreSQL
- **python-dotenv** (1.0.0): Environment variable management
- **hypothesis** (6.92.1): Property-based testing framework
- **pytest** (7.4.3): Testing framework

See `requirements.txt` for the complete list.

## Usage

(Usage instructions will be added as the CLI is implemented)

## Testing

Run tests with pytest:
```bash
pytest tests/
```

Run property-based tests:
```bash
pytest tests/ -k property
```

## Project Structure

```
ontario-education-scraper/
├── src/                    # Source code
├── tests/                  # Test suite
├── config/                 # Configuration files
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variable template
└── README.md              # This file
```

## License

(License information to be added)
