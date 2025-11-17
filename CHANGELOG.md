# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-11-17

### Added
- Initial release
- Company data scraper for steueroasen.watch (`scrape_all.py`)
- Hebesatz data downloader with background job support (`download_hebesatz_with_jobs.py`)
- GeoJSON combiner (`combine_geojson.py`)
- Data analysis script (`query_examples.py`)
- Credential setup helper (`setup_pystatis_from_env.py`)
- Sample data downloader (`download_hebesatz_sample.py`)
- Comprehensive README with setup, usage, and troubleshooting
- Environment variable support via .env files
- Automatic decompression of ZIP files from GENESIS
- Proper parsing of GENESIS Flat-File-CSV format
- Rate limiting for respectful scraping
- Progress logging with timestamps
- Automatic retry handling

### Features
- Downloads company data from ~11,000+ German municipalities
- Downloads tax rates (Hebesätze) for ~27,000 municipalities
- Combines individual GeoJSON files into single file with metadata enrichment
- Analyzes letterbox companies and DAX subsidiaries
- Handles GENESIS background jobs (60-90s processing time)
- Credentials stored securely outside project directory

### Technical
- Python 3.13+ required
- Uses uv for dependency management
- Dependencies: pystatis, requests, beautifulsoup4, lxml, python-dotenv
- All data properly excluded from git via .gitignore

## [Unreleased]

### Planned
- Additional data analysis features
- Export to different formats (Excel, SQLite)
- Geographic visualization of tax rates
- Automated testing suite
- CI/CD pipeline
