# Steueroasen.watch Scraper

Scripts to download all company data from steueroasen.watch.

**Website**: https://steueroasen.watch/

## Overview

This project contains two main data sources:

1. **Company data from steueroasen.watch** - Companies registered in German municipalities
2. **Hebesatz data from Regionaldatenbank** - Real tax rates (Gewerbesteuer, Grundsteuer) for all municipalities

### Steueroasen.watch Data

The website structure:
- **Main index**: `https://steueroasen.watch/data/gemeinden.geojson` - Contains all municipality IDs and metadata
- **Individual data**: `https://steueroasen.watch/data/gemeinden/{id}.geojson` - Company data for each municipality

## Requirements

- **Python 3.13+** (specified in `.python-version`)
- **uv** package manager ([install instructions](https://docs.astral.sh/uv/))
- **Internet connection** for downloading data
- **Free Regionaldatenbank account** (for Hebesatz data only)

## Setup

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
# Install dependencies
uv sync
```

### Security & Credentials

**Regionaldatenbank credentials** are managed by `pystatis` and stored in `~/.pystatis/config.ini` (outside this project). See [Download Hebesatz Data](#download-hebesatz-data-regionaldatenbank) for setup.

**Other secrets** (if needed): Copy `.env.example` to `.env` and add your values:
```bash
cp .env.example .env
```

Note: `.env`, `.ini`, and credential files are already in `.gitignore` and will never be committed.

## Usage

### Available Scripts

1. **`scrape_all.py`** - Download company data from steueroasen.watch
2. **`download_hebesatz_with_jobs.py`** - Download tax rates (Hebesätze) with background job support ⭐
3. **`query_examples.py`** - Analyze downloaded data
4. **`combine_geojson.py`** - Combine GeoJSON files

**Helper scripts:**
- **`setup_pystatis_from_env.py`** - Configure pystatis credentials from .env file
- **`download_hebesatz.py`** - Simple downloader (may fail for large tables)
- **`download_hebesatz_sample.py`** - Download filtered sample data

---

### 1. Download Company Data (steueroasen.watch)

```bash
uv run scrape_all.py
```

Features:
- Progress logging with timestamps
- Automatic retry handling
- Creates a summary JSON file
- Skips already downloaded files
- Polite rate limiting (0.5s delay between requests)

### 2. Download Hebesatz Data (Regionaldatenbank)

Download real tax rates (Hebesätze) for all German municipalities from GENESIS Regionaldatenbank.

**⚠️ Credentials Required:** This table requires a free registration at Regionaldatenbank. Anonymous access is not available.

**First-time setup:**

1. **Register** (free) at: https://www.regionalstatistik.de/genesis/online

2. **Configure credentials** (choose one method):

   **Option A: Using .env file (recommended)**
   ```bash
   # 1. Copy template
   cp .env.example .env

   # 2. Edit .env and add your credentials:
   #    REGIO_USERNAME=your_username
   #    REGIO_PASSWORD=your_password

   # 3. Run setup script
   uv run python setup_pystatis_from_env.py
   ```

   **Option B: Interactive setup**
   ```bash
   uv run python -c "import pystatis; pystatis.setup_credentials()"
   # Select database: regio
   # Enter your username and password
   ```

**🔐 Credential Storage:**

pystatis stores credentials securely in `~/.pystatis/config.ini` (in your home directory, outside this project). They are:
- **Never committed to git** (stored outside the project)
- **Safe to use on shared machines** (user-specific location)
- **Reusable across projects** (one-time setup)

Optionally, you can customize the config location using the `PYSTATIS_CONFIG_DIR` environment variable:
```bash
export PYSTATIS_CONFIG_DIR=/path/to/secure/location
```

**Download data:**

```bash
uv run python download_hebesatz_with_jobs.py
```

This downloads table **71231-03-01-5** (Hebesätze der Realsteuern) containing:
- **Gewerbesteuer** - Business tax rates
- **Grundsteuer A** - Agricultural property tax rates
- **Grundsteuer B** - Property tax rates
- **Grundsteuer C** - Property tax C (if applicable)

**Features:**
- ✅ Handles large tables via GENESIS background jobs
- ✅ Automatic decompression of ZIP files
- ✅ Proper parsing of Flat-File-CSV format
- ✅ ~27,000 municipalities, completed in ~60-90 seconds

**Output files:**
- `data/hebesatz_data.json` - Clean JSON format with proper column names
- `data/hebesatz_data.csv` - UTF-8 CSV with semicolon separator
- `data/hebesatz_raw.csv` - Original GENESIS format (for reference)

**Data columns:**
- `Stichtag` - Date (31.12.2023)
- `AGS` - Municipality ID (Amtlicher Gemeindeschlüssel)
- `Gemeinde` - Municipality name
- `Grundsteuer_A` - Agricultural property tax rate (%)
- `Grundsteuer_B` - Property tax rate (%)
- `Grundsteuer_C` - Property tax C rate (%)
- `Gewerbesteuer` - Business tax rate (%)

## Output

The scripts create a `data/` directory with:

1. **gemeinden_index.geojson** - Main index with all municipalities
2. **{id}.geojson** - Individual company data files (one per municipality)
3. **municipalities_summary.json** - Summary of all municipalities

## Data Structure

### Index File
Each municipality in the index contains:
- `id`: Unique identifier (e.g., "010535308061")
- `name`: Municipality name
- `company_count`: Number of companies
- `state`: German state
- `population_2023`: Population
- Geometry data (boundaries)

### Individual Files
Each municipality file contains a GeoJSON FeatureCollection with:
- Company locations (as Point geometries)
- Company names and addresses
- DAX affiliations
- Number of companies per address

### 3. Analyze Data (query_examples.py)

After downloading the data, analyze it with the query examples script:

```bash
uv run query_examples.py
```

**Analysis includes:**
- Top 10 addresses by company count
- Companies per municipality
- Letterbox companies (addresses with 20+ companies)
- Count of unique DAX subsidiaries

### 4. Combine GeoJSON Files (combine_geojson.py)

Combine all municipality GeoJSON files into a single file with enriched metadata:

```bash
uv run combine_geojson.py
```

**Features:**
- Merges all individual municipality files
- Enriches each feature with municipality metadata (name, state, population)
- Creates `data/combined_all_companies.geojson`
- Shows statistics (total features, file size)

## Notes

- The scripts include rate limiting to be respectful to the server
- Already downloaded files are skipped automatically
- Some municipalities may return 404 (no company data available)
- Total number of municipalities: ~11,000+ (from the index)

## Testing & Validation

After running the scripts, verify the output:

### Company Data (steueroasen.watch):
```bash
# Check if index was downloaded
ls -lh data/gemeinden_index.geojson

# Check number of municipalities downloaded
ls data/*.geojson | wc -l

# Verify combined file
ls -lh data/combined_all_companies.geojson
```

**Expected results:**
- Index file: ~1-2 MB
- Individual files: 37+ municipalities
- Combined file: ~5-10 MB with 7,000+ features

### Hebesatz Data (Regionaldatenbank):
```bash
# Check downloaded files
ls -lh data/hebesatz_data.*

# Verify data structure
head data/hebesatz_data.csv
```

**Expected results:**
- JSON/CSV files: ~1-2 MB each
- ~27,000 rows (one per municipality)
- 7 columns: Stichtag, AGS, Gemeinde, Grundsteuer A/B/C, Gewerbesteuer

## Troubleshooting

### Common Issues:

**1. pystatis credentials error:**
```
Missing credentials! To access this item you need to be a registered user
```
**Solution:** Run `uv run python setup_pystatis_from_env.py` with valid credentials in `.env`

**2. Network/DNS errors:**
```
Failed to resolve 'www.regionalstatistik.de'
```
**Solution:** Check internet connection, try again later

**3. Background job timeout:**
```
Job timeout reached after 3000s
```
**Solution:** This is rare. The job likely completed - check `data/hebesatz_raw.csv`

**4. Empty/missing data files:**
**Solution:** Some municipalities have no company data (404 errors are normal)

**5. Permission errors on .env:**
**Solution:** Ensure `.env` has restricted permissions: `chmod 600 .env`

## Performance & Data Sizes

| Operation | Time | Data Size |
|-----------|------|-----------|
| scrape_all.py (all ~37 municipalities) | ~20-30 seconds | ~5-10 MB |
| download_hebesatz_with_jobs.py | ~60-90 seconds | ~1-2 MB |
| combine_geojson.py | ~2-5 seconds | ~5-10 MB |
| query_examples.py | <1 second | N/A |

**Note:** Times vary based on internet speed and server load.

## Data Source

All data is publicly available from:
- **steueroasen.watch:** Company data from Handelsregister (German Commercial Register) and North Data
- **Regionaldatenbank:** Official tax rates from German statistical offices
- **Municipal sources:** Budget plans and public records

Data current as of May 2025 (steueroasen.watch) and December 2023 (Hebesatz data).

## License

This project is licensed under the MIT License - see the LICENSE file for details.

The downloaded data has its own licenses:
- steueroasen.watch data: Check https://steueroasen.watch for terms
- Regionaldatenbank data: [Datenlizenz Deutschland - Namensnennung - Version 2.0](https://www.govdata.de/dl-de/by-2-0)
