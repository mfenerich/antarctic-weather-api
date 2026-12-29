# Meteo API

Meteo API is a FastAPI-based application designed to provide meteorological data for Antarctica. This project enables retrieval and processing of temperature, pressure, and wind speed data, offering features like time-based aggregation and timezone adjustments.

### Code Organization

The project was originally built in three parts, as a coding challenge. This is the final version, equivalent to part 3.

---

## Features

- Fetch real-time or historical weather data for specific stations in Antarctica.
- Aggregate data by hourly, daily, or monthly intervals.
- Adjust timestamps to desired timezones or offsets.
- Cache results using SQLite for faster subsequent queries.
- Routine to clean up old cached data, ensuring efficient use of resources.
- A UI for querying results directly.
- Comprehensive error handling and logging.

## Getting Started

### Prerequisites

- Python 3.12
- [Poetry](https://python-poetry.org/) 1.8
- GNU Make
- An AEMET OpenData API key, only to fetch live data (the tests do not need it)

### Running the Project

```bash
cp .env.example .env   # then set TOKEN in .env
make install
make seed              # optional: demo data for December 2020, no token needed
make api               # applies the migrations and starts the API
make ui                # in a second terminal
```

- API documentation: [http://localhost:8000/docs](http://localhost:8000/docs)
- UI: [http://localhost:8001/](http://localhost:8001/)

## API Endpoints

### Health Check

- **GET** `/health`
  - Check the health of the service.

### Weather Data

- **GET** `/v1/antartida/timeseries/`
  - Retrieve selected weather data for a specified station and time range.
  - Results are cached in SQLite for improved performance.

- **GET** `/v1/antartida/timeseries/full`
  - Retrieve complete weather data for a specified station and time range.
  - Cached data is used if available.

### Cache Management

The application includes a routine to delete old cached data to optimize storage usage. You can customize the retention period through environment variables.

## Development

### Running Tests

Tests are located in the `tests/` directory. Use the following command to run them:

```bash
make test
```

Or in an isolated container, with no network needed at test time:

```bash
docker build -f Dockerfile.test -t meteo-tests .
docker run --rm --network none meteo-tests
```

## Logging and Monitoring

To facilitate system monitoring and debugging, this project generates an **`app.log`** file where all system logs are stored. This log file includes details about API activity, system errors, and general performance metrics.

### Key Features of `app.log`:
- Provides a comprehensive history of system operations.
- Useful for troubleshooting errors and monitoring API performance.
- Designed to support future monitoring integrations like ELK (Elasticsearch, Logstash, Kibana) or Grafana.

The log file is stored in the root directory of the application and is automatically updated during runtime.

## CI/CD Pipelines

This project includes a robust CI/CD pipeline implemented using **GitHub Actions**. The pipeline ensures code quality and testing are maintained at every push, improving reliability and streamlining the development process.

### Pipeline Overview

The pipeline is defined in `.github/workflows/pipeline.yml` and consists of two main jobs:

1. **Code Quality Check**:
   - **Purpose**: Ensures that the code adheres to style guidelines and passes pre-commit hooks.
   - **Steps**:
     - Checks out the repository code.
     - Sets up a Python environment using a custom GitHub Action (`setup-environment`).
     - Installs dependencies using Poetry.
     - Runs `ruff` (a fast Python linter) through pre-commit hooks to validate code quality.
   - **Dependencies**:
     - Pre-commit hooks are configured to run automatically during this step.

2. **Run Tests**:
   - **Purpose**: Executes all unit tests to validate the codebase.
   - **Steps**:
     - Waits for the `code-quality` job to complete.
     - Checks out the repository code.
     - Sets up a Python environment using the same custom GitHub Action.
     - Installs dependencies using Poetry.
     - Runs the test suite with `pytest`.
   - **Environment Variables**:
     - Critical configuration values like `DATABASE_URL`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` are passed via environment variables for test execution. Secrets should ideally be stored securely using GitHub's environment variables and secrets management.

### Custom GitHub Action: `setup-environment`

A custom composite action (`action.yaml`) is used to standardize the Python environment setup. This action simplifies the pipeline by handling the installation of specific Python and Poetry versions and caching dependencies for faster builds.

#### `action.yaml`
- **Inputs**:
  - `python-version`: Specifies the Python version to be used (default: 3.11).
  - `poetry-version`: Specifies the Poetry version to be used (default: 1.8.3).
- **Steps**:
  - Installs the specified Poetry version using `pipx`.
  - Sets up the specified Python version using the `actions/setup-python` action, with Poetry package caching enabled.

### Trigger

The pipeline is triggered on every `push` event to the repository.

---

## Important Notes About the Challenge

- I skipped some tests, especially in Parts 2 and 3. This was a deliberate choice to save time, but the project still provides a good sense of how testing works overall.
- I noticed that at least the station `89064R` does not consistently return data within the requested time window. Because of this, caching might not work as expected, as it will often result in a "partial hit."
- In Part 3, the challenge requested a front-end built with **TypeScript**. Unfortunately, I realized this requirement a bit too late. The front-end delivered is quite rudimentary, but I’m happy with the outcome given the circumstances.
- The AEMET API token is read from the `TOKEN` environment variable. Keep it in `.env` and never commit the real value.
- The best approach would be use a in-memory Sqlite, but I had some problems using it.

---

## License

This project is licensed under the [MIT License](LICENSE).
